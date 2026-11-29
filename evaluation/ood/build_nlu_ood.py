from __future__ import annotations

import argparse
import difflib
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.ood.paraphrases import OOD 
from evaluation.rag.common import DATA, SFT_FILES, read_jsonl, sha256_file, write_jsonl


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", s.lower()).split())


def training_messages() -> list[str]:
    """The customer's last message of every SFT example (train + val)."""
    out = []
    for f in SFT_FILES:
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            user = json.loads(line)["messages"][1]["content"]
            m = re.search(r"Message:\s*(.*)$", user, re.S | re.I)
            out.append(_norm(m.group(1) if m else user.splitlines()[-1]))
    return sorted(set(out))


def closest(msg: str, pool: list[str]) -> tuple[float, str]:
    n = _norm(msg)
    best = max(pool, key=lambda m: difflib.SequenceMatcher(None, n, m).ratio() if abs(len(m) - len(n)) < 40 else 0)
    return round(difflib.SequenceMatcher(None, n, best).ratio(), 3), best


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=DATA / "nlu_ood.jsonl")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if args.out.exists() and not args.force:
        sys.exit(f"{args.out} exists (frozen test set). --force only if you mean to change it.")

    cases = {c["id"]: c for c in read_jsonl(DATA / "nlu_test.jsonl")}
    missing = sorted(set(OOD) - set(cases))
    if missing:
        sys.exit(f"ids not in nlu_test.jsonl: {missing[:5]}")
    pool = training_messages()
    rows, sims = [], []
    for cid, msg in OOD.items():
        c = dict(cases[cid])
        sim, near = closest(msg, pool) if pool else (None, None)
        sims.append(sim)
        rows.append({**c, "message": msg, "source": "ood_rewrite", "template_message": cases[cid]["message"],
                     "closest_train_message": near, "closest_train_ratio": sim})
    n = write_jsonl(args.out, rows)
    print(f"wrote {n} cases -> {args.out}")
    if pool:
        print(f"closest training message (difflib ratio): median {statistics.median(sims):.2f}, max {max(sims):.2f} "
              f"({len(pool)} training messages)")
    manifest = args.out.parent / "MANIFEST.json"
    if manifest.exists():
        m = json.loads(manifest.read_text(encoding="utf-8"))
        m.setdefault("extra_files", {})[args.out.name] = {
            "sha256": sha256_file(args.out), "rows": n, "builder": "evaluation/ood/build_nlu_ood.py",
            "note": "hand-written rewrites of 150 nlu_test cases, same gold", "closest_train_ratio_median":
            statistics.median(sims) if pool else None}
        manifest.write_text(json.dumps(m, indent=2), encoding="utf-8")
        print(f"listed in {manifest}")


if __name__ == "__main__":
    main()
