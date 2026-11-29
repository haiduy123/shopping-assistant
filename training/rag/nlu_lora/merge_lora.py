from __future__ import annotations

import argparse
import json
import random
import shutil
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _ids(x) -> list[int]:
    """apply_chat_template(tokenize=True) returns a list (transformers 4.x) or an encoding (newer)."""
    return list(x["input_ids"] if hasattr(x, "keys") else x)


def load_tokenizer(base: str, adapter: Path):
    """The adapter's tokenizer copy if this `tokenizers` version can read it, else the base model's tokenizer with
    the adapter's chat template / pad token (tokenizer.json written by a newer `tokenizers` cannot be parsed by an
    older one: "data did not match any variant of untagged enum ModelWrapper"). LoRA does not change the vocabulary,
    so the base tokenizer is the same tokenizer."""
    from transformers import AutoTokenizer
    cfg_file = adapter / "tokenizer_config.json"
    if cfg_file.exists():
        try:
            return AutoTokenizer.from_pretrained(adapter), "adapter"
        except Exception as e:  # noqa: BLE001
            print(f"adapter tokenizer unreadable here ({str(e)[:80]}...): using the base tokenizer + adapter config")
    tok = AutoTokenizer.from_pretrained(base)
    if cfg_file.exists():
        cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
        tmpl = cfg.get("chat_template")
        if not tmpl and (adapter / "chat_template.jinja").exists():
            tmpl = (adapter / "chat_template.jinja").read_text(encoding="utf-8")
        if tmpl:
            tok.chat_template = tmpl
        if isinstance(cfg.get("pad_token"), str):
            tok.pad_token = cfg["pad_token"]
        added = cfg.get("added_tokens_decoder") or {}
        base_vocab = len(tok)
        if added and max(int(i) for i in added) >= base_vocab:
            raise SystemExit(f"the adapter's tokenizer has tokens beyond the base vocabulary ({base_vocab}): "
                             "merge in an environment with a newer `tokenizers` (pip install -U tokenizers)")
        return tok, "base + adapter chat template"
    return tok, "base"


def merge(base: str, adapter: Path, out: Path) -> dict:
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM

    cfg = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8"))
    t0 = time.time()
    model = AutoModelForCausalLM.from_pretrained(base, torch_dtype=torch.float32)       # fp32: exact merge
    model = PeftModel.from_pretrained(model, str(adapter))
    model = model.merge_and_unload()                                                   # plain model, no LoRA layers
    model = model.to(torch.float16)
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out, safe_serialization=True)
    tok, tok_source = load_tokenizer(base, adapter)
    tok.save_pretrained(out)                                                           # keeps the chat template
    for leftover in ("adapter_config.json", "adapter_model.safetensors"):              # vLLM must see a full model
        (out / leftover).unlink(missing_ok=True)
    return {"base": base, "adapter": str(adapter), "out": str(out), "rank": cfg.get("r"),
            "alpha": cfg.get("lora_alpha"), "target_modules": cfg.get("target_modules"),
            "tokenizer": tok_source, "merge_dtype": "float32", "saved_dtype": "float16", "merge_seconds": round(time.time() - t0, 1),
            "size_gb": round(sum(p.stat().st_size for p in out.glob("*.safetensors")) / 1e9, 2)}


def check(base: str, adapter: Path, merged: Path, n: int, device: str, max_new: int) -> dict:
    """Merged model vs base + adapter (the way vLLM served it) on n validation prompts."""
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    dtype = torch.float16 if device == "cuda" else torch.float32     # fp16 matmuls on CPU are slow / unsupported
    tok = AutoTokenizer.from_pretrained(merged)
    rows = read_jsonl(HERE / "data" / "val.jsonl")
    random.Random(0).shuffle(rows)
    rows = rows[:n]

    def load_ref():
        m = AutoModelForCausalLM.from_pretrained(base, torch_dtype=dtype).to(device)
        return PeftModel.from_pretrained(m, str(adapter)).eval()

    def load_merged():
        return AutoModelForCausalLM.from_pretrained(merged, torch_dtype=dtype).to(device).eval()

    def run(model) -> tuple[list[str], list]:
        texts, first_logits = [], []
        with torch.no_grad():
            for r in rows:
                ids = torch.tensor([_ids(tok.apply_chat_template(r["messages"][:-1], tokenize=True,
                                                                 add_generation_prompt=True))], device=device)
                first_logits.append(model(ids).logits[0, -1].float().cpu())
                gen = model.generate(ids, max_new_tokens=max_new, do_sample=False,
                                     pad_token_id=tok.pad_token_id or tok.eos_token_id)
                texts.append(tok.decode(gen[0, ids.shape[1]:], skip_special_tokens=True).strip())
        return texts, first_logits

    ref = load_ref()                                      # one model on the device at a time (8 GB)
    ref_txt, ref_logits = run(ref)
    del ref
    if device == "cuda":
        torch.cuda.empty_cache()
    mer = load_merged()
    mer_txt, mer_logits = run(mer)
    diffs = [float((a - b).abs().max()) for a, b in zip(ref_logits, mer_logits)]
    same = [a == b for a, b in zip(ref_txt, mer_txt)]
    gold_ok = 0
    for r, t in zip(rows, mer_txt):
        try:
            gold_ok += json.loads(t).get("intents") == json.loads(r["messages"][-1]["content"]).get("intents")
        except (json.JSONDecodeError, AttributeError):
            pass
    examples = [{"ref": a, "merged": b} for a, b, s in zip(ref_txt, mer_txt, same) if not s][:5]
    return {"n": len(rows), "device": device, "dtype": str(dtype).replace("torch.", ""),
            "max_abs_first_logit_diff": max(diffs) if diffs else None,
            "identical_answers": sum(same), "identical_share": sum(same) / len(same) if same else None,
            "merged_intents_match_gold": gold_ok, "different_examples": examples}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="Qwen/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--adapter", type=Path, default=Path("models/nlu-lora-v1"))
    ap.add_argument("--out", type=Path, default=Path("models/nlu-merged-v1"))
    ap.add_argument("--check", type=int, default=20, help="validation prompts for the equivalence check (0 = skip)")
    ap.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    ap.add_argument("--max-new-tokens", type=int, default=200, help="same cap as the NLU call")
    args = ap.parse_args()
    if not (args.adapter / "adapter_config.json").exists():
        raise SystemExit(f"{args.adapter} has no adapter_config.json: train first (train_lora.py)")
    if args.out.exists() and any(args.out.iterdir()):
        shutil.rmtree(args.out)

    report = {"merge": merge(args.base, args.adapter, args.out)}
    print(f"merged -> {args.out} ({report['merge']['size_gb']} GB, {report['merge']['merge_seconds']} s)")
    if args.check:
        report["check"] = check(args.base, args.adapter, args.out, args.check, args.device, args.max_new_tokens)
        c = report["check"]
        print(f"check on {c['n']} validation prompts ({c['device']}): identical answers {c['identical_answers']}/"
              f"{c['n']}, max |first-step logit diff| {c['max_abs_first_logit_diff']:.4f}, "
              f"intents equal to gold {c['merged_intents_match_gold']}/{c['n']}")
        if c["identical_share"] is not None and c["identical_share"] < 0.9:
            print("WARNING: many answers differ from base + adapter: check the merge before serving it")
    (args.out / "merge_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"saved {args.out / 'merge_report.json'}")


if __name__ == "__main__":
    main()
