"""R12 pass 2: ha_bp rooms/band/ticks, hb_bp formal rails, ha_el titles+schedule,
overlaps, a_sched openings."""
import json, os, re
from collections import defaultdict
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))
S = d["sheets"]; J = d["jsons"]
P = open(os.path.join(OUT, "final2.txt"), "w", encoding="utf-8")
def w(s=""): P.write(s + "\n")
def f(a, k, dflt=0.0):
    try: return float(a.get(k, dflt))
    except: return dflt
def lines(sh): return [e for e in S[sh]["els"] if e["tag"] == "line"]
def texts(sh): return [e for e in S[sh]["els"] if e["tag"] == "text"]

# ---------- A: ha_bp room labels + terrace ----------
w("== A: ha_bp texts inside plan box x[133,1519] y[284.5,1274.5] (fs>=7, non-numeric) ==")
for e in sorted(texts("ha_bp"), key=lambda e: (round(f(e["a"],"y"),1), f(e["a"],"x"))):
    a = e["a"]; x, y = f(a,"x"), f(a,"y"); t = e["t"].strip()
    if 133 <= x <= 1519 and 284.5 <= y <= 1274.5 and not re.fullmatch(r"\d+\.\d{1,2}", t):
        rot = "Y" if "rotate" in a.get("transform","") else "-"
        w(f"  x={x:>9.1f} y={y:>9.1f} fs={a.get('font-size','?'):>4} {rot} {t[:60]!r}")
w("  -- a_sched rooms mapped (walls-outside, y0@306.5, x0@155): center px --")
for r in J["a_sched"]["rooms"]:
    cx = 133 + (r["x"] + 0.2 + r["w"]/2) * 110
    cy = 306.5 + (r["y"] + r["d"]/2) * 110
    w(f"  {r['name']:20s} rect x{r['x']}-{r['x']+r['w']} y{r['y']}-{r['y']+r['d']} -> center ({cx:.1f},{cy:.1f})")
w("  -- a_sched non-room keys --")
for k, v in J["a_sched"].items():
    if k != "rooms":
        w(f"  {k} = {json.dumps(v)[:400]}")

# ---------- B: ha_bp band geometry ----------
w("\n== B: ha_bp #9aa lines + band-adjacent geometry (y 740-860) ==")
for e in lines("ha_bp"):
    a = e["a"]
    x1,y1,x2,y2 = f(a,"x1"),f(a,"y1"),f(a,"x2"),f(a,"y2")
    if 740 <= min(y1,y2) <= 860 and 740 <= max(y1,y2) <= 860:
        w(f"  ({x1},{y1})->({x2},{y2}) stroke={a.get('stroke')} sw={a.get('stroke-width')}")
w("  -- band schedule full lines (y 1700-1730) --")
for e in texts("ha_bp"):
    a = e["a"]; y = f(a,"y")
    if 1700 <= y <= 1730:
        w(f"  x={f(a,'x'):.0f} y={y} {e['t']}")

# ---------- C: ha_bp rail end ticks + boundary witnesses ----------
w("\n== C: ha_bp short lines near rails ==")
for e in lines("ha_bp"):
    a = e["a"]
    x1,y1,x2,y2 = f(a,"x1"),f(a,"y1"),f(a,"x2"),f(a,"y2")
    h = abs(y1-y2)<0.01 and abs(x2-x1)<=40
    v = abs(x1-x2)<0.01 and abs(y2-y1)<=40
    if h and (abs(y1-258.5)<2 or abs(y1-1300.5)<2 or abs(y1-284.5)<2 or abs(y1-1274.5)<2):
        w(f"  H-tick ({x1},{y1})->({x2},{y2}) stroke={a.get('stroke')} sw={a.get('stroke-width')}")
    if v and (abs(x1-133)<2 or abs(x1-1519)<2 or abs(x1-107)<2 or abs(x1-1545)<2):
        w(f"  V-tick ({x1},{y1})->({x2},{y2}) stroke={a.get('stroke')} sw={a.get('stroke-width')}")
    if v and 250 <= y1 <= 266 and abs(y2-y1) <= 16:
        w(f"  Nrail-bound ({x1},{y1})->({x2},{y2}) stroke={a.get('stroke')}")
    if v and 1294 <= y1 <= 1308 and abs(y2-y1) <= 16:
        w(f"  Srail-bound ({x1},{y1})->({x2},{y2}) stroke={a.get('stroke')}")

# ---------- D: hb_bp formal rails vs band rows ----------
w("\n== D: hb_bp 8 rails vs band rows (element-wise) ==")
PX = 44.0
hsegs, vsegs = defaultdict(list), defaultdict(list)
for e in lines("hb_bp"):
    a = e["a"]
    x1,y1,x2,y2 = f(a,"x1"),f(a,"y1"),f(a,"x2"),f(a,"y2")
    if abs(y1-y2)<0.01: hsegs[round(y1,1)].append((min(x1,x2),max(x1,x2)))
    if abs(x1-x2)<0.01: vsegs[round(x1,1)].append((min(y1,y2),max(y1,y2)))
def num(t):
    t = t.strip()
    return float(t) if re.fullmatch(r"\d+\.\d{2}", t) else None
def labels_in(x0,x1,y0,y1):
    out = []
    for e in texts("hb_bp"):
        a = e["a"]; x,y = f(a,"x"),f(a,"y")
        if x0<=x<=x1 and y0<=y<=y1:
            v = num(e["t"])
            if v is not None: out.append((x,y,v))
    return out
def rail(name, bounds, axis, lab):
    segs = [(bounds[i],bounds[i+1]) for i in range(len(bounds)-1)]
    spans = [round((b1-b0)/PX, 2) for b0,b1 in segs]
    used = set(); lvals = []
    for (b0,b1) in segs:
        c = (b0+b1)/2; best,bi,bd = None,-1,99
        for i,(x,y,v) in enumerate(lab):
            dd = abs((x if axis=="x" else y)-c)
            if dd<bd: bd,best,bi = dd,(x,y,v),i
        if best and bd<=3.0: lvals.append(best[2]); used.add(bi)
        else: lvals.append(None)
    orph = [lab[i][2] for i in range(len(lab)) if i not in used]
    ok = all(l is not None and abs(l-s)<0.005 for l,s in zip(lvals,spans))
    w(f"  {name}: segs={len(segs)} span_sum={round(sum(spans),2)} labels={lvals} sum={round(sum(x for x in lvals if x),2)} ORPH={orph} ELEMWISE={'OK' if ok and not orph else 'CHECK'}")
nb = sorted({p for s in hsegs[64.0] for p in s})
sb = sorted({p for s in hsegs[763.6] for p in s})
labN = labels_in(90,945,40,62); labS = labels_in(90,945,766,792)
rail("N GF", [p for p in nb if p<=500], "x", [l for l in labN if l[0]<=500])
rail("N UF", [p for p in nb if p>=545], "x", [l for l in labN if l[0]>=545])
rail("S GF", [p for p in sb if p<=500], "x", [l for l in labS if l[0]<=500])
rail("S UF", [p for p in sb if p>=545], "x", [l for l in labS if l[0]>=545])
for nm,xk in (("W GF",70.0),("W UF",564.8)):
    vb = sorted({p for s in vsegs[xk] for p in s})
    rail(nm, vb, "y", labels_in(xk-24,xk+34,88,726))
for nm,xk in (("E GF",467.4),("E UF",962.2)):
    vb = sorted({p for s in vsegs[xk] for p in s})
    rail(nm, vb, "y", labels_in(xk+2,xk+34,88,726))
w("  -- hb_bp N/S rail end ticks (verticals at rail ends) --")
for xk in (96.0,441.4,590.8,936.2):
    for e in lines("hb_bp"):
        a = e["a"]
        x1,y1,x2,y2 = f(a,"x1"),f(a,"y1"),f(a,"x2"),f(a,"y2")
        if abs(x1-x2)<0.01 and abs(x1-xk)<0.5 and abs(y2-y1)<=16:
            w(f"  x={xk}: ({x1},{y1})->({x2},{y2}) stroke={a.get('stroke')}")

# ---------- E: ha_el fs9 titles ----------
w("\n== E: ha_el fs>=8.5 texts (titles) ==")
for e in sorted(texts("ha_el"), key=lambda e:(round(f(e["a"],"y"),1), f(e["a"],"x"))):
    a = e["a"]
    fs = f(a,"font-size",0)
    if fs >= 8.5:
        w(f"  x={f(a,'x'):>9.1f} y={f(a,'y'):>9.1f} fs={fs} {e['t'][:60]!r}")

# ---------- F: ha_el schedule rows vs ha_bp openings ----------
w("\n== F: ha_el schedule (21 rows) vs ha_bp openings list ==")
el_rows = []
for e in texts("ha_el"):
    t = e["t"].strip()
    if "|" in t and re.match(r"^[DWS]\d", t):
        parts = [p.strip() for p in t.split("|")]
        el_rows.append((f(e["a"],"y"), parts))
el_rows.sort()
w(f"  ha_el rows: {len(el_rows)}")
bp_open = {}
for e in texts("ha_bp"):
    t = e["t"].strip()
    m = re.match(r"^([DWS]\d+) (.+)$", t)
    if m and 1750 <= f(e["a"],"y") <= 1820:
        bp_open[m.group(1)] = m.group(2)
w(f"  ha_bp openings: {len(bp_open)}")
for (y, parts) in el_rows:
    oid, wall, kind, wid, sill, head = parts
    b = bp_open.get(oid, "MISSING")
    w(f"  {oid:4s} {wall:6s} {kind:5s} w={wid:5s} sill={sill:5s} head={head:5s} | bp: {b[:60]}")

# ---------- G: text-text overlaps ----------
w("\n== G: text-text overlaps (bbox est 0.60*fs*len; excl same-pos halo twins) ==")
def bbox(e):
    a = e["a"]; fs = f(a,"font-size",8); t = e["t"]
    wd = fs*0.60*len(t); ht = fs
    x, y = f(a,"x"), f(a,"y")
    anchor = a.get("text-anchor","start")
    if "rotate" in a.get("transform",""):
        x0,y0,x1,y1 = x-ht/2, y-wd/2, x+ht/2, y+wd/2
    else:
        if anchor == "middle": x0 = x-wd/2; x1 = x+wd/2
        elif anchor == "end": x0 = x-wd; x1 = x
        else: x0, x1 = x, x+wd
        y0, y1 = y-ht, y
    return (x0,y0,x1,y1)
for sh in ("ha_bp","ha_el","hb_bp","hb_el"):
    ts = texts(sh)
    boxes = [(bbox(e), e) for e in ts]
    hits = []
    for i in range(len(boxes)):
        (ax0,ay0,ax1,ay1), ea = boxes[i]
        for j in range(i+1, len(boxes)):
            (bx0,by0,bx1,by1), eb = boxes[j]
            if (ea["a"].get("x"),ea["a"].get("y")) == (eb["a"].get("x"),eb["a"].get("y")): continue
            ox = min(ax1,bx1)-max(ax0,bx0); oy = min(ay1,by1)-max(ay0,by0)
            if ox > 2 and oy > 2:
                hits.append((ea,eb,round(ox,1),round(oy,1)))
    w(f"  {sh}: {len(hits)} overlap pairs")
    for (ea,eb,ox,oy) in hits[:60]:
        aa,ab = ea["a"],eb["a"]
        w(f"    ({f(aa,'x'):.0f},{f(aa,'y'):.0f}){ea['t'][:22]!r} <> ({f(ab,'x'):.0f},{f(ab,'y'):.0f}){eb['t'][:22]!r} ov={ox}x{oy}")
P.close()
print("done", os.path.getsize(os.path.join(OUT,"final2.txt")))