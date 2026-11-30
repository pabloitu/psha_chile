"""Write Pablo's picks into figures/out/AUDIT.md. Stdin lines: <topic> <letter> | <Pablo> | <use>."""
import re
import sys
from pathlib import Path

MD = Path(__file__).resolve().parent / "out/AUDIT.md"
lines = MD.read_text().splitlines()
for pick in sys.stdin:
    if "|" not in pick:
        continue
    key, pablo, use = [s.strip() for s in pick.split("|", 2)]
    topic, letter = key.split()
    pat = re.compile(rf"^\| {topic} [^|]*\| {letter} \|")
    hit = [i for i, l in enumerate(lines) if pat.match(l)]
    if len(hit) != 1:
        sys.exit(f"no single row for {key}")
    cells = lines[hit[0]].split("|")
    cells[6], cells[7] = f" {pablo} ", f" {use} "
    lines[hit[0]] = "|".join(cells)
    print(lines[hit[0]][:160])
MD.write_text("\n".join(lines) + "\n")
