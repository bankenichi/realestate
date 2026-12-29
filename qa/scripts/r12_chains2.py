"""R12 chains v2: no length filter on rail segs; band parse by column (all y)."""
import json, os, re
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))
els = d["sheets"]["hb_bp"]["els"]
PX = 44.0

def f(a, k, dflt=0.0):
    try: return float(a.get(k, dflt))
    except: return dflt

hsegs, vsegs = {}, {}
for e in els:
    if e["tag"] != "line": continue
    a = e["a"]
    x1, y1, x2, y2 = f(a,"x1"), f(a,"y1"), f(a,"x2"), f(a,"y2")
    if abs(y1-y2) < 0.01:
        hsegs.setdefault(round(y1,1), []).append((min(x1,x2), max(x1,x2)))
    if abs(x1-x2) < 0.01:
        vsegs.setdefault(round(x1,1), []).append((min(y1,y2), max(y1,y2)))

texts = [e for e in els if e["tag"] == "text"]
def num(t):
    t = t.strip()
    return float(t) if re.fullmatch(r"\d+\.\d{2}", t) else None

def labels_in(x0, x1, y0, y1):
    out = []
    for e in texts:
        a = e["a"]
        x, y = f(a,"x"), f(a,"y")
        if x0 <= x <= x1 and y0 <= y <= y1:
            v = num(e["t"])
            if v is not None:
                out.append((x, y, v, e["t"], "rotate" in a.get("transform","")))
    return out

def analyze(name, bounds, axis, lab):
    segs = [(bounds[i], bounds[i+1]) for i in range(len(bounds)-1)]
    used = set()
    print(f"\n== {name}: {len(segs)} segs span={(bounds[-1]-bounds[0])/PX:.2f}")
    tot = 0.0; miss = []
    for (b0, b1) in segs:
        c = (b0+b1)/2; span = (b1-b0)/PX
        best, bi, bd = None, -1, 99
        for i, (x, y, v, t, r) in enumerate(lab):
            dd = abs((x if axis=="x" else y) - c)
            if dd < bd: bd, best, bi = dd, (x,y,v,t,r), i
        if best and bd <= 3.0:
            x,y,v,t,r = best; used.add(bi); tot += v
            flag = "" if abs(v-span) < 0.005 else f"  <<< LABEL {v} != SPAN {span:.2f}"
            print(f"  [{(b0-bounds[0])/PX:6.2f},{(b1-bounds[0])/PX:6.2f}] span={span:5.2f} lab={v:5.2f} @({x:.1f},{y:.1f}){'R' if r else ''}{flag}")
        else:
            miss.append(round(span,2))
            print(f"  [{(b0-bounds[0])/PX:6.2f},{(b1-bounds[0])/PX:6.2f}] span={span:5.2f} lab=MISSING (nearest {bd:.1f}px)")
    orph = [(x,y,v,t) for i,(x,y,v,t,r) in enumerate(lab) if i not in used]
    print(f"  SPAN={ (bounds[-1]-bounds[0])/PX:.2f} LABELSUM={tot:.2f} MISSING={miss} ORPHANS={orph}")

nb = sorted({p for s in hsegs[64.0] for p in s})
sb = sorted({p for s in hsegs[763.6] for p in s})
labN = labels_in(90, 945, 46, 62)
labS = labels_in(90, 945, 766, 792)
analyze("N GF", [p for p in nb if p <= 500], "x", [l for l in labN if l[0] <= 500])
analyze("N UF", [p for p in nb if p >= 545], "x", [l for l in labN if l[0] >= 545])
analyze("S GF", [p for p in sb if p <= 500], "x", [l for l in labS if l[0] <= 500])
analyze("S UF", [p for p in sb if p >= 545], "x", [l for l in labS if l[0] >= 545])
for nm, xk in (("W GF", 70.0), ("W UF", 564.8)):
    vb = sorted({p for s in vsegs[xk] for p in s})
    analyze(nm, vb, "y", labels_in(xk-22, xk+32, 88, 726))
for nm, xk in (("E GF", 467.4), ("E UF", 962.2)):
    vb = sorted({p for s in vsegs[xk] for p in s})
    analyze(nm, vb, "y", labels_in(xk+2, xk+32, 88, 726))

print("\n== band rows (by column) ==")
band = {}
for e in texts:
    a = e["a"]
    x, y = f(a,"x"), f(a,"y")
    if y < 990: continue
    m = re.fullmatch(r"([A-Z0-9_]+):\s*(.+)", e["t"].strip())
    if not m: continue
    vals = [float(v) for v in m.group(2).split("|")]
    blk = "GF" if x < 300 else "UF"
    band.setdefault(blk, []).append((y, m.group(1), vals, round(sum(vals),2)))
for blk in ("GF", "UF"):
    for (y, k, vals, s) in sorted(band.get(blk, [])):
        print(f"  {blk} y={y:7.1f} {k:8s} n={len(vals):2d} sum={s:6.2f}  {vals}")
