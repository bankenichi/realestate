"""R12 chains: hb_bp per-rail segment boundaries vs drawn labels vs band legend rows.
Derives everything from SVG bytes. Audit-only."""
import json, os, re
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))
els = d["sheets"]["hb_bp"]["els"]
PX = 44.0  # px per meter

def f(a, k, dflt=0.0):
    try: return float(a.get(k, dflt))
    except: return dflt

# ---- collect rails ----
hsegs, vsegs = {}, {}
for e in els:
    if e["tag"] != "line": continue
    a = e["a"]
    x1, y1, x2, y2 = f(a,"x1"), f(a,"y1"), f(a,"x2"), f(a,"y2")
    if abs(y1-y2) < 0.01 and abs(x2-x1) > 20:
        hsegs.setdefault(round(y1,1), []).append((min(x1,x2), max(x1,x2)))
    if abs(x1-x2) < 0.01 and abs(y2-y1) > 20:
        vsegs.setdefault(round(x1,1), []).append((min(y1,y2), max(y1,y2)))

def seg_bounds(segs):
    pts = sorted({p for s in segs for p in s})
    return pts

# ---- texts ----
texts = [e for e in els if e["tag"] == "text"]
def num(t):
    t = t.strip()
    return float(t) if re.fullmatch(r"\d+\.\d{2}", t) else None

def labels_in(x0, x1, y0, y1, rot=None):
    out = []
    for e in texts:
        a = e["a"]
        x, y = f(a,"x"), f(a,"y")
        if not (x0 <= x <= x1 and y0 <= y <= y1): continue
        v = num(e["t"])
        if v is None: continue
        isr = "rotate" in a.get("transform","")
        if rot is not None and isr != rot: continue
        out.append((x, y, v, e["t"]))
    return out

def analyze_rail(name, bounds, axis, lab, m0):
    """bounds: list of px coords; axis 'x' or 'y'; lab: (x0,x1,y0,y1) label bbox; m0: origin offset m."""
    segs = [(bounds[i], bounds[i+1]) for i in range(len(bounds)-1)]
    print(f"\n== {name}: {len(segs)} segs, span {(bounds[-1]-bounds[0])/PX:.2f} m")
    total_label = 0.0
    missing = []
    for (b0, b1) in segs:
        c = (b0+b1)/2
        span = (b1-b0)/PX
        # find label whose coord along axis is nearest c (tol 3px)
        best, bd = None, 99
        for (x, y, v, t) in lab:
            d = abs((x if axis=="x" else y) - c)
            if d < bd: bd, best = d, (x,y,v,t)
        if best and bd <= 3.0:
            x,y,v,t = best
            tag = "" if abs(v-span) < 0.005 else f"  <<< LABEL {v} != SPAN {span:.2f}"
            total_label += v
            print(f"  [{m0+(b0-bounds[0])/PX:6.2f},{m0+(b1-bounds[0])/PX:6.2f}] span={span:5.2f} label={v:5.2f} @({x:.1f},{y:.1f}){tag}")
        else:
            missing.append(((b0-bounds[0])/PX + m0, (b1-bounds[0])/PX + m0, span))
            print(f"  [{m0+(b0-bounds[0])/PX:6.2f},{m0+(b1-bounds[0])/PX:6.2f}] span={span:5.2f} label=MISSING (nearest {bd:.1f}px){tag if False else ''}")
    print(f"  RAIL SPAN SUM = {(bounds[-1]-bounds[0])/PX:.2f} | LABEL SUM = {total_label:.2f} | missing segs: {missing}")
    return total_label

# N rail y64
nb = seg_bounds(hsegs[64.0])
gf_nb = [p for p in nb if p <= 500]; uf_nb = [p for p in nb if p >= 545]
labN = labels_in(90, 945, 46, 62)
analyze_rail("N GF", gf_nb, "x", [l for l in labN if l[0] <= 500], 0.0)
analyze_rail("N UF", uf_nb, "x", [l for l in labN if l[0] >= 545], 0.0)

# S rail y763.6
sb = seg_bounds(hsegs[763.6])
gf_sb = [p for p in sb if p <= 500]; uf_sb = [p for p in sb if p >= 545]
labS = labels_in(90, 945, 766, 792)
analyze_rail("S GF", gf_sb, "x", [l for l in labS if l[0] <= 500], 0.0)
analyze_rail("S UF", uf_sb, "x", [l for l in labS if l[0] >= 545], 0.0)

# W rails: GF x70 (y90..723.6), UF x564.8
for nm, xk in (("W GF", 70.0), ("W UF", 564.8)):
    vb = seg_bounds(vsegs[xk])
    lab = labels_in(xk-20, xk+30, 88, 726, rot=True)
    analyze_rail(nm, vb, "y", lab, 0.0)

# E rails: GF x467.4, UF x962.2
for nm, xk in (("E GF", 467.4), ("E UF", 962.2)):
    vb = seg_bounds(vsegs[xk])
    lab = labels_in(xk+2, xk+30, 88, 726, rot=True)
    analyze_rail(nm, vb, "y", lab, 0.0)

# ---- band legend rows ----
print("\n== band rows ==")
band = {}
for e in texts:
    a = e["a"]
    x, y = f(a,"x"), f(a,"y")
    if y < 1040: continue
    m = re.fullmatch(r"([A-Z0-9_]+):\s*(.+)", e["t"].strip())
    if not m: continue
    vals = [float(v) for v in m.group(2).split("|")]
    blk = "GF" if x < 300 else "UF"
    band.setdefault(blk, []).append((y, m.group(1), vals, sum(vals)))
for blk in ("GF", "UF"):
    for (y, k, vals, s) in sorted(band.get(blk, [])):
        print(f"  {blk} y={y:7.1f} {k:8s} n={len(vals):2d} sum={s:6.2f}  {vals}")
