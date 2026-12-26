#!/usr/bin/env python3
"""Report per-topic enrichment status: labs, bookex card, number of book examples."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
plan = json.loads((ROOT / "_工具" / "plan.json").read_text(encoding="utf-8"))
tot_labs = tot_bex = 0
missing = []
for t in plan["topics"]:
    fp = ROOT / t["file"]
    s = fp.read_text(encoding="utf-8") if fp.exists() else ""
    labs = len(re.findall(r'<section class="lab"', s))
    bex = len(re.findall(r'class="bex"', s))
    has = 'id="bookex"' in s
    tot_labs += labs; tot_bex += bex
    if labs < 4 or not has:
        missing.append(t["id"])
    print(f"{t['id']:4} labs={labs} bookex={'Y' if has else 'N'} examples={bex}")
print(f"TOTAL labs={tot_labs} book-examples={tot_bex} missing_enrichment={','.join(missing) or 'none'}")
