"""R12 probe 4: hb_bp lines grouped (rails), + all numeric texts per rail region."""
import json, os
from collections import defaultdict
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))
els = d["sheets"]["hb_bp"]["els"]

hlines = defaultdict(list)  # y -> list of (x1,x2)
vlines = defaultdict(list)  # x -> list of (y1,y2)
others = []
for e in els:
    if e["tag"] == "line":
        a = e["a"]
        x1, y1, x2, y2 = float(a["x1"]), float(a["y1"]), float(a["x2"]), float(a["y2"])
        if abs(y1 - y2) < 0.01:
            hlines[round(y1, 1)].append((round(min(x1, x2), 1), round(max(x1, x2), 1), a.get("stroke", "-"), a.get("stroke-width", "-")))
        elif abs(x1 - x2) < 0.01:
            vlines[round(x1, 1)].append((round(min(y1, y2), 1), round(max(y1, y2), 1), a.get("stroke", "-"), a.get("stroke-width", "-")))
        else:
            others.append((x1, y1, x2, y2, a.get("stroke", "-"), e.get("t", "")))

print("== horizontal lines by y ==")
for y in sorted(hlines):
    segs = hlines[y]
    print(f"y={y}: {len(segs)} segs: {segs[:14]}")
print("\n== vertical lines by x ==")
for x in sorted(vlines):
    segs = vlines[x]
    print(f"x={x}: {len(segs)} segs: {segs[:14]}")
print(f"\n== diagonal/other lines: {len(others)} ==")
for o in others[:30]:
    print(o)
