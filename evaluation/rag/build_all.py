"""
Build ALL evaluation datasets of one version at once and freeze them with a MANIFEST.json.

    python evaluation/rag/build_all.py                 # -> evaluation/rag/data/v2/ (refuses to overwrite)
    EVAL_VERSION=v3 python evaluation/rag/build_all.py # a later, separate version

Run it ON THE SERVER that runs the API: expected totals / stock come from YOUR tools.py and ERP files.

What is new in v2 (compared with the v1 files in evaluation/rag/data/):
  * new seeds: v1 test cases were read during the error analysis, so they are no longer a blind test
  * no product the LoRA adapter saw in training (training/rag/nlu_lora/data/*.jsonl) is in any test case
  * a product counts as a type only if the type words are in its NAME (v1 had a puzzle kit as a "desk")
  * conversations: 15 per script (60, ~315 turns), 3 phrasings per scripted turn, a "the second one" pick
    after a list (gold = the list the API really showed) and a check that listed products have the asked type
Once built, do not rebuild: every run of this version must use exactly these files (the manifest fingerprint
is copied into every result file, report.py shows it).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.build_nlu_set import TYPES  # noqa: E402
from evaluation.rag.common import (DATA, EVAL_VERSION, ROOT, SFT_FILES, code_fingerprint, products,  # noqa: E402
                                   sha256_file, trained_asins)

HERE = Path(__file__).resolve().parent
SEEDS = {"nlu": 2911, "conversations": 2912, "retrieval": 2913}
FILES = ["nlu_dev.jsonl", "nlu_test.jsonl", "conversations_dev.jsonl", "conversations_test.jsonl", "retrieval.jsonl"]


def run(script: str, *args: str) -> None:
    cmd = [sys.executable, str(HERE / script), *args]
    print("$", " ".join(cmd[1:]), flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true", help="overwrite an existing version (only before any run!)")
    ap.add_argument("--conversations-per-script", type=int, default=15)
    args = ap.parse_args()
    if EVAL_VERSION == "v1":
        raise SystemExit("v1 is the old frozen set; build a new version (EVAL_VERSION=v2 or later).")
    if (DATA / "MANIFEST.json").exists() and not args.force:
        raise SystemExit(f"{DATA} is already built and frozen. Use it as is, or build another EVAL_VERSION.")
    DATA.mkdir(parents=True, exist_ok=True)

    run("build_nlu_set.py", "--seed", str(SEEDS["nlu"]), "--out", str(DATA))
    run("build_conversations.py", "--seed", str(SEEDS["conversations"]),
        "--test-per-script", str(args.conversations_per_script), "--out", str(DATA))
    run("build_retrieval_set.py", "--seed", str(SEEDS["retrieval"]), "--out", str(DATA / "retrieval.jsonl"))

    files = {}
    for name in FILES:
        path = DATA / name
        rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
        files[name] = {"sha256": sha256_file(path), "rows": len(rows),
                       **({"turns": sum(len(c["turns"]) for c in rows)} if name.startswith("conversations") else {})}
    fingerprint = hashlib.sha256("".join(files[n]["sha256"] for n in FILES).encode()).hexdigest()[:12]
    manifest = {
        "version": EVAL_VERSION, "fingerprint": fingerprint,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "seeds": SEEDS, "conversations_per_script": args.conversations_per_script,
        "files": files,
        "excluded_trained_products": len(trained_asins(products(), TYPES)),
        "sft_files": {p.name: sha256_file(p) for p in SFT_FILES if p.exists()},
        "code_at_build": code_fingerprint(),
        "rules": ["test cases contain no product seen in LoRA training",
                  "type words must be in the product name",
                  "do not rebuild; do not read test errors while changing code"],
    }
    (DATA / "MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\n{EVAL_VERSION} built and frozen: fingerprint {fingerprint} -> {DATA / 'MANIFEST.json'}")
    for name, f in files.items():
        print(f"  {name:26} {f['rows']:4} rows" + (f", {f['turns']} turns" if "turns" in f else ""))
    # need-based retrieval set (hand-written queries, graded labels): listed in MANIFEST.extra_files
    run("build_retrieval_needs.py", "--out", str(DATA / "retrieval_needs.jsonl"), *(["--force"] if args.force else []))


if __name__ == "__main__":
    main()
