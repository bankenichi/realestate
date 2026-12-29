# r13_probe7.py : ha_bp halo pairing (both styles) + overlap band check
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"
svg = open(SRC + r"\blueprints\opt_A\hero_a_blueprint.svg", encoding="utf-8").read()
TX = []
for m in re.finditer(r'<text ([^>]*)>([^<]*)</text>', svg):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
    TX.append(dict(x=float(a["x"]), y=float(a["y"]), fs=float(a.get("font-size", 8)),
                   fill=a.get("fill", "#000000"), stroke=a.get("stroke"), sw=a.get("stroke-width"),
                   t=m.group(2)))
fn = [t for t in TX if t["fill"] == "none"]
ws = [t for t in TX if t["stroke"] == "#ffffff"]
print("fill=none: %d | white-stroke: %d" % (len(fn), len(ws)))
un = []
for t in fn:
    twin = [u for u in TX if u is not t and u["fill"] != "none" and abs(u["x"] - t["x"]) < 0.01
            and abs(u["y"] - t["y"]) < 0.01 and u["t"] == t["t"]]
    if not twin: un.append((t["t"], t["x"], t["y"]))
print("fill=none unpaired: %d %s" % (len(un), un[:5]))
# white-stroke (outline style): do they have same-content siblings anywhere? (style, not halo pair)
import collections
c = collections.Counter(t["t"] for t in ws)
print("white-stroke contents sample:", list(c.items())[:6])
# overlap band check
def bbox(t):
    w = len(t["t"]) * t["fs"] * 0.6
    return t["x"] - w / 2, t["y"] - t["fs"] * 0.8, t["x"] + w / 2, t["y"] + t["fs"] * 0.25
def inter(b1, b2):
    return not (b1[2] <= b2[0] or b2[2] <= b1[0] or b1[3] <= b2[1] or b2[3] <= b1[1])
ov = []
for i in range(len(TX)):
    for j in range(i + 1, len(TX)):
        ti, tj = TX[i], TX[j]
        if abs(ti["x"] - tj["x"]) < 0.01 and abs(ti["y"] - tj["y"]) < 0.01: continue
        if inter(bbox(ti), bbox(tj)):
            ov.append((round(ti["y"]), round(tj["y"]), ti["t"][:18], tj["t"][:18]))
ys = sorted(set(y for o in ov for y in (o[0], o[1])))
print("ha_bp overlaps: %d | y values involved: %s" % (len(ov), ys))
outside = [o for o in ov if not (1690 <= o[0] <= 1790 and 1690 <= o[1] <= 1790)]
print("outside legend band 1690-1790:", outside if outside else "none")
