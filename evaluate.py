"""runs the checker on all 10 folders and marks it against the answer key."""
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

from check import check_folder

key = json.loads(Path("answer_key.json").read_text())
found = {f.name: check_folder(f, "HULL-PATCH-01", date(2027, 2, 1)) for f in sorted(Path("folders").iterdir())}
table, matched = defaultdict(lambda: [0, 0]), set()
for item in key:
    hits = [n for n, p in enumerate(found[item["folder"]]) if p["document"] == item["document"] and p["kind"] == item["kind"]]
    table[item["kind"]][0] += bool(hits)
    table[item["kind"]][1] += 1
    matched |= {(item["folder"], n) for n in hits}
for kind, (hit, total) in table.items():
    print(f"{kind:42}{hit:3} of {total}")
print(f"{'all':42}{sum(h for h, _ in table.values()):3} of {len(key)}")
extra = [(f, p) for f, ps in found.items() for n, p in enumerate(ps) if (f, n) not in matched]
print(f"\n{len(extra)} other things it raised")
for folder, p in extra:
    print(f"  {folder}: {p['kind']}, {p['document']}. {p['detail']}")
print("folders with nothing raised:", [f for f, ps in found.items() if not ps])
