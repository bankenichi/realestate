# r13_probe8.py : GLB HUB_DEC_* casing survey + ha_bp W/E overall-rule end ticks spot-check
import re, struct, json, sys, os
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"
def glb_nodes(p):
    b = open(p, "rb").read()
    off = 12
    while off < len(b):
        ln, ty = struct.unpack("<II", b[off:off + 8])
        if ty == 0x4E4F534A:
            return [n.get("name", "?") for n in json.loads(b[off + 8:off + 8 + ln]).get("nodes", [])]
        off += 8 + ln
ns = glb_nodes(os.path.join(SRC, r"web_viewer\public\models\opt_B.glb"))
dec = [n for n in ns if "DEC" in n.upper() or "shelf" in n.lower()]
print("opt_B DEC/shelf nodes (%d):" % len(dec))
for n in sorted(dec): print("  ", n)
na = glb_nodes(os.path.join(SRC, r"web_viewer\public\models\opt_A.glb"))
dea = [n for n in na if "DEC" in n.upper() or "shelf" in n.lower()]
print("opt_A DEC/shelf nodes (%d): %s" % (len(dea), sorted(dea)[:10]))
# any name with mixed case inside an ALLCAPS token (anomaly detector)
def anomaly(names):
    out = []
    for n in names:
        for tok in re.split(r"[_\-.]", n):
            if re.search(r"[A-Z]", tok) and re.search(r"[a-z]", tok) and not tok[0].isupper():
                out.append((n, tok))
            elif re.search(r"[a-z]", tok) and re.fullmatch(r"[A-Z][a-z]+[A-Z]+", tok):
                out.append((n, tok))
    return out
print("opt_B anomalies:", anomaly(ns)[:10])
print("opt_A anomalies:", anomaly(na)[:10])

# ha_bp W/E overall-rule end ticks (pre-declared accepted: W/E ticks 107-119/1533-1545 @ y284.5/1274.5)
svg = open(SRC + r"\blueprints\opt_A\hero_a_blueprint.svg", encoding="utf-8").read()
hits = {"W": 0, "E": 0}
for m in re.finditer(r'<line x1="([\d.\-]+)" y1="([\d.\-]+)" x2="([\d.\-]+)" y2="([\d.\-]+)"', svg):
    x1, y1, x2, y2 = map(float, m.groups())
    for side, xr in (("W", (105, 121)), ("E", (1531, 1547))):
        if xr[0] <= min(x1, x2) and max(x1, x2) <= xr[1] and any(abs(y - yy) < 0.6 for yy in (284.5, 1274.5) for y in (y1, y2)):
            hits[side] += 1
print("ha_bp W/E end-tick hits @y284.5/1274.5:", hits)
