"""R12 pass 3: hb_bp overlap-candidate transforms, #111 census, y940-1000 dump, S-rail ticks."""
import json, os, re
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))
S = d["sheets"]
P = open(os.path.join(OUT, "final3.txt"), "w", encoding="utf-8")
def w(s=""): P.write(s + "\n")
def f(a, k, dflt=0.0):
    try: return float(a.get(k, dflt))
    except: return dflt

# 1: exact attrs of overlap candidates (hb_bp)
w("== 1: hb_bp overlap-candidate texts (exact transform/anchor) ==")
cands = [(131.2,603.2),(131.2,613.2),(471.1,401.0),(471.1,410.8),(787.7,486.6),(787.7,496.6),
         (782.2,271.0),(782.2,281.0),(676.6,326.0),(676.6,336.0),(278.2,604.8),(477.4,501.0),(486.4,506.0),
         (833.0,240.0),(833.0,134.0),(869.1,234.8),(869.1,146.8),(228.0,603.2),(228.0,613.2)]
for e in S["hb_bp"]["els"]:
    if e["tag"] != "text": continue
    a = e["a"]
    for (cx,cy) in cands:
        if abs(f(a,"x")-cx)<1.5 and abs(f(a,"y")-cy)<1.5:
            w(f"  ({a.get('x')},{a.get('y')}) fs={a.get('font-size')} anchor={a.get('text-anchor','-')} tf={a.get('transform','-')} t={e['t'][:40]!r}")

# 2: all #111 elements hb_bp
w("\n== 2: hb_bp all #111 elements ==")
for e in S["hb_bp"]["els"]:
    a = e["a"]
    if a.get("stroke") == "#111" or a.get("fill") == "#111":
        w(f"  {e['tag']} {dict(a)} t={e.get('t','')[:30]!r}")

# 3: all hb_bp elements y in [940,1000]
w("\n== 3: hb_bp elements with y in [940,1000] ==")
for e in S["hb_bp"]["els"]:
    a = e["a"]
    ys = []
    if e["tag"] == "text": ys = [f(a,"y")]
    elif e["tag"] == "line": ys = [f(a,"y1"), f(a,"y2")]
    elif e["tag"] == "rect": ys = [f(a,"y"), f(a,"y")+f(a,"height")]
    for y in ys:
        if 940 <= y <= 1000:
            w(f"  {e['tag']} {dict(a)} t={e.get('t','')[:40]!r}")
            break

# 4: hb_bp verticals at plan-corner xs, ALL y (S-rail tick check)
w("\n== 4: hb_bp vertical lines at x in {96,441.4,590.8,936.2} (all y) ==")
for e in S["hb_bp"]["els"]:
    if e["tag"] != "line": continue
    a = e["a"]
    x1,y1,x2,y2 = f(a,"x1"),f(a,"y1"),f(a,"x2"),f(a,"y2")
    if abs(x1-x2)<0.01 and any(abs(x1-xk)<0.5 for xk in (96.0,441.4,590.8,936.2)):
        w(f"  ({x1},{y1})->({x2},{y2}) stroke={a.get('stroke')} sw={a.get('stroke-width')}")

# 5: ha_el EXT S exact y (settle misread)
w("\n== 5: ha_el 'EXT S' / 'EXT N' exact ==")
for e in S["ha_el"]["els"]:
    if e["tag"] == "text" and e["t"].strip() in ("EXT S","EXT N"):
        w(f"  {e['t']!r} x={e['a'].get('x')} y={e['a'].get('y')}")

# 6: overlap rescan factor 0.50 horizontal / rotated keep
w("\n== 6: hb_bp overlaps rescan (0.50 factor) ==")
def bbox(e, fac=0.50):
    a = e["a"]; fs = f(a,"font-size",8); t = e["t"]
    wd = fs*fac*len(t); ht = fs
    x, y = f(a,"x"), f(a,"y")
    anchor = a.get("text-anchor","start")
    if "rotate" in a.get("transform",""):
        return (x-ht/2, y-wd/2, x+ht/2, y+wd/2)
    if anchor == "middle": x0 = x-wd/2; x1 = x+wd/2
    elif anchor == "end": x0 = x-wd; x1 = x
    else: x0, x1 = x, x+wd
    return (x0, y-ht, x1, y)
ts = [e for e in S["hb_bp"]["els"] if e["tag"]=="text"]
boxes = [(bbox(e), e) for e in ts]
seen = set()
for i in range(len(boxes)):
    (ax0,ay0,ax1,ay1), ea = boxes[i]
    for j in range(i+1, len(boxes)):
        (bx0,by0,bx1,by1), eb = boxes[j]
        if (ea["a"].get("x"),ea["a"].get("y")) == (eb["a"].get("x"),eb["a"].get("y")): continue
        ox = min(ax1,bx1)-max(ax0,bx0); oy = min(ay1,by1)-max(ay0,by0)
        if ox > 1.5 and oy > 1.5:
            key = (ea["t"][:20], eb["t"][:20], round(ox), round(oy))
            if key in seen: continue
            seen.add(key)
            w(f"  {ea['t'][:26]!r}@({f(ea['a'],'x'):.0f},{f(ea['a'],'y'):.0f}) <> {eb['t'][:26]!r}@({f(eb['a'],'x'):.0f},{f(eb['a'],'y'):.0f}) ov={ox:.1f}x{oy:.1f}")
P.close()
print("done")