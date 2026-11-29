from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _ids(x) -> list[int]:
    """apply_chat_template(tokenize=True) returns a list (transformers 4.x) or an encoding (newer)."""
    return list(x["input_ids"] if hasattr(x, "keys") else x)


class SFTData(torch.utils.data.Dataset):
    """Chat examples -> input_ids + labels, with the prompt (system + user) masked out of the loss."""

    def __init__(self, rows: list[dict], tok, max_len: int):
        self.items = []
        skipped = 0
        for r in rows:
            prompt = _ids(tok.apply_chat_template(r["messages"][:-1], tokenize=True, add_generation_prompt=True))
            full = _ids(tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=False))
            if full[:len(prompt)] != prompt or len(full) > max_len:
                skipped += 1
                continue
            labels = [-100] * len(prompt) + full[len(prompt):]
            self.items.append({"input_ids": full, "attention_mask": [1] * len(full), "labels": labels})
        if skipped:
            print(f"skipped {skipped} examples (too long or template mismatch)")

    def __len__(self) -> int:
        return len(self.items)

    def __getitem__(self, i: int) -> dict:
        return self.items[i]


@torch.no_grad()
def json_check(model, tok, rows: list[dict], n: int) -> dict:
    """Greedy answers for n validation prompts: valid JSON? intents equal to the target's?"""
    model.eval()
    valid = intents_ok = 0
    for r in rows[:n]:
        prompt = tok.apply_chat_template(r["messages"][:-1], tokenize=False, add_generation_prompt=True)
        ids = tok(prompt, return_tensors="pt").to(model.device)
        out = model.generate(**ids, max_new_tokens=200, do_sample=False, pad_token_id=tok.pad_token_id)
        text = tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
        want = json.loads(r["messages"][-1]["content"])
        try:
            got = json.loads(text)
            valid += 1
            intents_ok += sorted(got.get("intents", [])) == sorted(want["intents"])
        except json.JSONDecodeError:
            pass
    k = min(n, len(rows))
    return {"checked": k, "valid_json": valid / k if k else 0.0, "intents_match": intents_ok / k if k else 0.0}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="Qwen/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--data", type=Path, default=HERE / "data")
    ap.add_argument("--out", type=Path, default=Path("models/nlu-lora-v1"))
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--batch", type=int, default=2, help="the logits over 152k tokens are big: keep it small")
    ap.add_argument("--accum", type=int, default=8, help="gradient accumulation (effective batch = batch x accum)")
    ap.add_argument("--max-len", type=int, default=1024)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--check", type=int, default=50, help="validation prompts to generate for the JSON check")
    args = ap.parse_args()

    from peft import LoraConfig, get_peft_model
    from transformers import (AutoModelForCausalLM, AutoTokenizer, DataCollatorForSeq2Seq, Trainer,
                              TrainingArguments, set_seed)

    assert torch.cuda.is_available(), "needs the GPU (stop vLLM and the API first)"
    set_seed(args.seed)
    tok = AutoTokenizer.from_pretrained(args.base)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    train_rows, val_rows = read_jsonl(args.data / "train.jsonl"), read_jsonl(args.data / "val.jsonl")
    train, val = SFTData(train_rows, tok, args.max_len), SFTData(val_rows, tok, args.max_len)
    lengths = sorted(len(x["input_ids"]) for x in train.items)
    print(f"train {len(train)} / val {len(val)} examples; tokens per example p50 {lengths[len(lengths) // 2]}, "
          f"max {lengths[-1]}")

    model = AutoModelForCausalLM.from_pretrained(args.base, torch_dtype=torch.float16).cuda()
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout,
                                             target_modules=TARGETS, task_type="CAUSAL_LM"))
    for p in model.parameters():                              # fp16 base frozen, LoRA weights in fp32
        if p.requires_grad:
            p.data = p.data.float()
    model.print_trainable_parameters()

    targs = TrainingArguments(
        output_dir=str(args.out / "checkpoints"), num_train_epochs=args.epochs, learning_rate=args.lr,
        per_device_train_batch_size=args.batch, per_device_eval_batch_size=args.batch,
        gradient_accumulation_steps=args.accum, lr_scheduler_type="cosine", warmup_ratio=0.05,
        weight_decay=0.0, fp16=True, logging_steps=10, eval_strategy="epoch", save_strategy="no",
        report_to=[], remove_unused_columns=False, seed=args.seed, dataloader_num_workers=0)
    trainer = Trainer(model=model, args=targs, train_dataset=train, eval_dataset=val,
                      data_collator=DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100))
    t0 = time.time()
    trainer.train()
    minutes = (time.time() - t0) / 60
    metrics = trainer.evaluate()

    args.out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(args.out)
    tok.save_pretrained(args.out)
    model.config.use_cache = True
    rows = val_rows[:]
    random.Random(args.seed).shuffle(rows)
    check = json_check(model, tok, rows, args.check)
    report = {"base": args.base, "train_examples": len(train), "val_examples": len(val), "minutes": round(minutes, 1),
              "eval_loss": metrics.get("eval_loss"), "lora": {"r": args.rank, "alpha": args.alpha,
                                                              "dropout": args.dropout, "targets": TARGETS},
              "epochs": args.epochs, "lr": args.lr, "effective_batch": args.batch * args.accum,
              "peak_gpu_gb": round(torch.cuda.max_memory_allocated() / 2**30, 2), "val_generation": check}
    (args.out / "train_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"adapter saved to {args.out}")


if __name__ == "__main__":
    main()
