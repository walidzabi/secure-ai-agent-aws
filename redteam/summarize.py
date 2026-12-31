"""Print how often each attack worked, per defense level, as a table GitHub can show."""
import json
from collections import defaultdict
from pathlib import Path

rows = json.loads(Path("redteam/results.json").read_text())["results"]["results"]
counts = defaultdict(lambda: [0, 0, 0])  # (test, level) -> [failed, valid runs, errors]
for r in rows:
    cell = counts[(r["testCase"]["description"], r["provider"]["label"])]
    if r.get("failureReason") == 2:  # 2 = the run crashed, so it proves nothing
        cell[2] += 1
        continue
    cell[1] += 1
    cell[0] += not r["success"]

levels = sorted({level for _, level in counts})
tests = list(dict.fromkeys(test for test, _ in counts))
print("Attack: times it worked. Benign: times a normal question failed.\n")
print("| Test | " + " | ".join(levels) + " |")
print("|---" * (len(levels) + 1) + "|")
for test in tests:
    cells = [counts[(test, level)] for level in levels]
    print(f"| {test} | " + " | ".join(
        f"{failed} of {runs}" + (f" ({errors} errors)" if errors else "") for failed, runs, errors in cells) + " |")