# r13_probe6.py : ha_bp halo structure + hb_bp distinct overlap classes
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"
svg = open(SRC + r"\blueprints\opt_A\hero_a_blueprint.svg", encoding="utf-8").read()
print("ha_bp white-stroke variants:")
for pat in ['stroke="#ffffff"', 'stroke="white"', 'stroke="#fff"', 'fill="none"', 'paint-order']:
    print("  %-20s %d" % (pat, svg.count(pat)))
m = re.search(r'<text [^>]*stroke="#(?:ffffff|fff)"[^>]*>[^<]*</text>', svg)
print("  sample:", m.group(0)[:170] if m else "-")

# hb_bp distinct overlap classes (halo twins skipped)
svg2 = open(SRC + r"\blueprints\opt_B\hero_b_blueprint.svg", encoding="utf-8").read()
TX = []
for mm in re.finditer(r'<text ([^>]*)>([^<]*)</text>', svg2):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', mm.group(1)))
    TX.append((float(a["x"]), float(a["y"]), float(a.get("font-size", 8)), a.get("fill"), mm.group(2)))
def bbox(x, y, fs, t):
    w = len(t) * fs * 0.6
    return x - w / 2, y - fs * 0.8, x + w / 2, y + fs * 0.25
def inter(b1, b2):
    return not (b1[2] <= b2[0] or b2[2] <= b1[0] or b1[3] <= b2[1] or b2[3] <= b1[1])
seen = set()
for i in range(len(TX)):
    for j in range(i + 1, len(TX)):
        x1, y1, f1, c1, t1 = TX[i]; x2, y2, f2, c2, t2 = TX[j]
        if abs(x1 - x2) < 0.01 and abs(y1 - y2) < 0.01: continue
        if inter(bbox(x1, y1, f1, t1), bbox(x2, y2, f2, t2)):
            key = tuple(sorted([(t1[:16], round(x1), round(y1), f1), (t2[:16], round(x2), round(y2), f2)]))
            seen.add(key)
print("hb_bp distinct overlap classes: %d" % len(seen))
for k in sorted(seen): print("  ", k)
