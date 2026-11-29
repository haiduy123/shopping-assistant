from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def main(products_dir: Path, erp_dir: Path) -> None:
    titles = {}
    for f in products_dir.glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("asin") and d.get("title"):
            titles[d["asin"]] = " ".join(str(d["title"]).split())
    path = erp_dir / "inventory.json"
    backup = erp_dir / "inventory.before_titles.json"
    if not backup.exists():
        shutil.copy(path, backup)
    inventory = json.loads(path.read_text(encoding="utf-8"))
    added = missing = 0
    for asin, rec in inventory.items():
        if asin in titles:
            rec["title"] = titles[asin]
            added += 1
        else:
            missing += 1
    path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"titles added: {added}, not in the catalog: {missing}  -> {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--products", type=Path, default=Path("/home/2800/.ssh/Amazon Reviews/data/rag/local_amazon_data"))
    ap.add_argument("--erp", type=Path, default=Path("/home/2800/.ssh/Amazon Reviews/data/rag/erp"))
    a = ap.parse_args()
    main(a.products, a.erp)
