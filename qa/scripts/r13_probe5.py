# r13_probe5.py : halo pairing (4 sheets) + text-bbox overlap scan (regression focus: ha_el new grid)
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"
SHEETS = {"ha_bp": r"blueprints\opt_A\hero_a_blueprint.svg",
          "ha_el": r"blueprints\opt_A\hero_a_elevations.svg",
          "hb_bp": r"blueprints\opt_B\hero_b_blueprint.svg",
          "hb_el": r"blueprints\opt_B\hero_b_elevations.svg"}

def parse(p):
    svg = open(p, encoding="utf-8").read()
    TX = []
    for m in re.finditer(r'<text ([^>]*)>([^<]*)</text>', svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        rot = None
        if "transform" in a:
            rm = re.search(r'rotate\(([-\d.]+) ([\d.\-]+) ([\d.\-]+)\)', a["transform"])
            if rm: rot = float(rm.group(1))
        TX.append(dict(x=float(a["x"]), y=float(a["y"]), fs=float(a.get("font-size", 8)),
                       anchor=a.get("text-anchor", "middle"), fill=a.get("fill"),
                       stroke=a.get("stroke"), sw=a.get("stroke-width"), t=m.group(2), rot=rot))
    return TX

def bbox(t):
    w = len(t["t"]) * t["fs"] * 0.6
    h = t["fs"]
    if t["rot"]:  # rotate about (x,y): swap extents
        w, h = h, w
    if t["anchor"] == "middle": x0, x1 = t["x"] - w / 2, t["x"] + w / 2
    elif t["anchor"] == "end": x0, x1 = t["x"] - w, t["x"]
    else: x0, x1 = t["x"], t["x"] + w
    y0, y1 = t["y"] - h * 0.8, t["y"] + h * 0.25
    return x0, y0, x1, y1

def inter(b1, b2, tol=0.0):
    return not (b1[2] <= b2[0] + tol or b2[2] <= b1[0] + tol or
                b1[3] <= b2[1] + tol or b2[3] <= b1[1] + tol)

for name, rel in SHEETS.items():
    TX = parse(SRC + "\\" + rel)
    # halo pairing: white-stroke text must have a same-pos same-content filled twin
    halo = [t for t in TX if t["fill"] == "none" and t["stroke"] == "#ffffff"]
    unpaired = []
    for t in halo:
        twin = [u for u in TX if u is not t and u["fill"] != "none" and abs(u["x"] - t["x"]) < 0.01
                and abs(u["y"] - t["y"]) < 0.01 and u["t"] == t["t"]]
        if not twin: unpaired.append((t["t"], t["x"], t["y"]))
    # overlap scan: skip identical-position pairs (halo twins / same text stacked)
    bs = [(i, bbox(t), t) for i, t in enumerate(TX)]
    ov = []
    for i in range(len(bs)):
        for j in range(i + 1, len(bs)):
            (ii, bi, ti), (ij, bj, tj) = bs[i], bs[j]
            if abs(ti["x"] - tj["x"]) < 0.01 and abs(ti["y"] - tj["y"]) < 0.01: continue
            if inter(bi, bj):
                ov.append((ti["t"][:22], round(ti["x"]), round(ti["y"]), tj["t"][:22], round(tj["x"]), round(tj["y"])))
    print("%s: texts=%d halo=%d unpaired=%d overlaps=%d" % (name, len(TX), len(halo), len(unpaired), len(ov)))
    if unpaired: print("   unpaired:", unpaired[:6])
    for o in ov[:10]: print("   OV:", o)
