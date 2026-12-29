"""R12 final pass 1: structural dump of everything still unverified.
Sections: A NUF-label region scan | B dup-line census | C hb tick/rail detail
| D hb band geometry | E ha_bp rails+labels+band | F ha_el panels | G hb_el rects/lines
| H room labels raw | I brief+metrics+JSONs | J GLB case | K viewer sched consistency
"""
import json, os, re
from collections import Counter, defaultdict
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))
S = d["sheets"]; J = d["jsons"]

def f(a, k, dflt=0.0):
    try: return float(a.get(k, dflt))
    except: return dflt

def lines(sheet):
    return [e for e in S[sheet]["els"] if e["tag"] == "line"]
def texts(sheet):
    return [e for e in S[sheet]["els"] if e["tag"] == "text"]
def rects(sheet):
    return [e for e in S[sheet]["els"] if e["tag"] == "rect"]

P = open(os.path.join(OUT, "final1.txt"), "w", encoding="utf-8")
def w(s=""): P.write(s + "\n")

# ---------- A: N UF missing-label region scan (hb_bp) ----------
w("== A: hb_bp texts x[795,865] y[40,70] (raw, any format) ==")
for e in texts("hb_bp"):
    a = e["a"]; x, y = f(a,"x"), f(a,"y")
    if 795 <= x <= 865 and 40 <= y <= 70:
        w(f"  x={x} y={y} fs={a.get('font-size')} rot={'Y' if 'rotate' in a.get('transform','') else '-'} t={e['t']!r}")

# ---------- B: dup-line census all sheets ----------
w("\n== B: duplicate line elements (exact geom+style) ==")
for sh in ("ha_bp","ha_el","hb_bp","hb_el"):
    c = Counter()
    for e in lines(sh):
        a = e["a"]
        c[(a.get("x1"),a.get("y1"),a.get("x2"),a.get("y2"),a.get("stroke"),a.get("stroke-width"))] += 1
    dups = {k:v for k,v in c.items() if v>1}
    w(f"  {sh}: lines={sum(c.values())} dupkeys={len(dups)} dupinstances={sum(v for v in dups.values())}")
    for k,v in sorted(dups.items())[:40]:
        w(f"    x{v}: ({k[0]},{k[1]})->({k[2]},{k[3]}) stroke={k[4]} sw={k[5]}")

# ---------- C: hb_bp tick detail + plot rails ----------
w("\n== C: hb_bp lines at tick ys (90,98.8,714.8,723.6,899.6) and plot-rail xs (34,528.8) ==")
for e in lines("hb_bp"):
    a = e["a"]
    x1,y1,x2,y2 = f(a,"x1"),f(a,"y1"),f(a,"x2"),f(a,"y2")
    hit = (round(y1,1) in (90.0,98.8,714.8,723.6,899.6) and round(y2,1)==round(y1,1)) or \
          (round(x1,1) in (34.0,528.8) and round(x2,1)==round(x1,1))
    if hit:
        w(f"  ({x1},{y1})->({x2},{y2}) stroke={a.get('stroke')} sw={a.get('stroke-width')}")
w("  -- rotated texts near x34 / x528.8 (plot rail labels) --")
for e in texts("hb_bp"):
    a = e["a"]
    if "rotate" not in a.get("transform",""): continue
    x, y = f(a,"x"), f(a,"y")
    if (abs(x-34)<14 or abs(x-528.8)<14) and 85 <= y <= 905:
        w(f"  x={x} y={y} t={e['t']!r}")

# ---------- D: hb_bp band geometry ----------
w("\n== D: hb_bp band: rects y>950, row-texts y>=990 by block, footer texts ==")
for e in rects("hb_bp"):
    a = e["a"]; y = f(a,"y")
    if y > 950 or (y + f(a,"height",0) > 950):
        w(f"  rect x={a.get('x')} y={y} w={a.get('width')} h={a.get('height')} fill={a.get('fill')} stroke={a.get('stroke')}")
band = defaultdict(list)
for e in texts("hb_bp"):
    a = e["a"]; x, y = f(a,"x"), f(a,"y")
    if y < 990: continue
    m = re.fullmatch(r"([A-Z0-9_]+):\s*(.+)", e["t"].strip())
    if m:
        vals = [float(v) for v in m.group(2).split("|")]
        blk = "GF" if x < 300 else "UF"
        band[blk].append((y, m.group(1), vals, round(sum(vals),2)))
    else:
        band["OTHER"].append((y, x, e["t"][:70]))
for blk in ("GF","UF"):
    ys = [r[0] for r in band.get(blk,[])]
    w(f"  {blk}: {len(band.get(blk,[]))} rows y[{min(ys):.1f},{max(ys):.1f}]")
    for (y,k,vals,s) in sorted(band.get(blk,[])):
        w(f"    y={y:7.1f} {k:8s} n={len(vals):2d} sum={s:6.2f} {vals}")
w("  -- band OTHER texts (y>=990) --")
for (y,*rest) in sorted(band.get("OTHER",[])):
    w(f"    y={y} {rest}")

# ---------- E: ha_bp structure ----------
w("\n== E: ha_bp lines grouped (span>150px) ==")
hsegs, vsegs = defaultdict(list), defaultdict(list)
for e in lines("ha_bp"):
    a = e["a"]
    x1,y1,x2,y2 = f(a,"x1"),f(a,"y1"),f(a,"x2"),f(a,"y2")
    if abs(y1-y2)<0.01 and abs(x2-x1)>150: hsegs[round(y1,1)].append((round(min(x1,x2),1),round(max(x1,x2),1),a.get("stroke"),a.get("stroke-width")))
    if abs(x1-x2)<0.01 and abs(y2-y1)>150: vsegs[round(x1,1)].append((round(min(y1,y2),1),round(max(y1,y2),1),a.get("stroke"),a.get("stroke-width")))
for y in sorted(hsegs): w(f"  y={y}: {hsegs[y]}")
for x in sorted(vsegs): w(f"  x={x}: {vsegs[x]}")
w("  -- ha_bp texts y>1350 (band zone) --")
for e in sorted(texts("ha_bp"), key=lambda e:(round(f(e['a'],'y'),1), f(e['a'],'x'))):
    a = e["a"]; y = f(a,"y")
    if y > 1350:
        w(f"  x={a.get('x'):>9} y={y:>9} fs={a.get('font-size','?'):>4} rot={'Y' if 'rotate' in a.get('transform','') else '-'} {e['t'][:70]!r}")
w("  -- ha_bp numeric texts y<1350 (chain labels), sorted --")
for e in sorted(texts("ha_bp"), key=lambda e:(round(f(e['a'],'y'),1), f(e['a'],'x'))):
    a = e["a"]; y = f(a,"y"); t = e["t"].strip()
    if y <= 1350 and re.fullmatch(r"\d+\.\d{1,2}", t):
        rot = "Y" if "rotate" in a.get("transform","") else "-"
        w(f"  x={a.get('x'):>9} y={y:>9} fs={a.get('font-size','?'):>4} {rot} {t!r}")

# ---------- F: ha_el panels ----------
w("\n== F: ha_el rects (all) ==")
for e in rects("ha_el"):
    a = e["a"]
    w(f"  x={f(a,'x'):>9} y={f(a,'y'):>9} w={f(a,'width'):>9} h={f(a,'height'):>9} fill={str(a.get('fill','?')):>9} stroke={str(a.get('stroke','-')):>9} raw_x={a.get('x')}")
w("  -- ha_el texts y>320 sorted by (y,x) --")
for e in sorted(texts("ha_el"), key=lambda e:(round(f(e['a'],'y'),1), f(e['a'],'x'))):
    a = e["a"]; y = f(a,"y")
    if y > 320:
        rot = "Y" if "rotate" in a.get("transform","") else "-"
        w(f"  x={a.get('x'):>9} y={y:>9} fs={a.get('font-size','?'):>4} {rot} {e['t'][:60]!r}")

# ---------- G: hb_el rects + lines grouped ----------
w("\n== G: hb_el rects ==")
for e in rects("hb_el"):
    a = e["a"]
    w(f"  x={f(a,'x'):>9} y={f(a,'y'):>9} w={f(a,'width'):>9} h={f(a,'height'):>9} fill={str(a.get('fill','?')):>9} stroke={str(a.get('stroke','-')):>9}")
w("  -- hb_el long lines (span>100) grouped --")
h2, v2 = defaultdict(list), defaultdict(list)
for e in lines("hb_el"):
    a = e["a"]
    x1,y1,x2,y2 = f(a,"x1"),f(a,"y1"),f(a,"x2"),f(a,"y2")
    if abs(y1-y2)<0.01 and abs(x2-x1)>100: h2[round(y1,1)].append((round(min(x1,x2),1),round(max(x1,x2),1),a.get("stroke"),a.get("stroke-width")))
    if abs(x1-x2)<0.01 and abs(y2-y1)>100: v2[round(x1,1)].append((round(min(y1,y2),1),round(max(y1,y2),1),a.get("stroke"),a.get("stroke-width")))
for y in sorted(h2): w(f"  y={y}: {h2[y][:12]}")
for x in sorted(v2): w(f"  x={x}: {v2[x][:12]}")

# ---------- H: room labels raw ----------
w("\n== H: hb_bp 'usable' texts + room-name texts ==")
for e in texts("hb_bp"):
    t = e["t"].strip()
    if "usable" in t or "x" in t and re.search(r"\d\.\d\d x \d\.\d\d", t):
        a = e["a"]
        w(f"  x={f(a,'x'):>9} y={f(a,'y'):>9} fs={a.get('font-size','?'):>4} {t!r}")
w("  -- JSON rooms (b_sched) full --")
for it in J["b_sched"]["rooms"]:
    w(f"  F{it['floor']} {it['name']!r} rect={it['rect_m']} cat={it.get('category')} net={it.get('net_m2')} counts={it.get('counts_net')}")
w("  -- a_sched full --")
w(json.dumps(J["a_sched"], indent=1)[:3000])

# ---------- I: brief + metrics ----------
w("\n== I: brief lines w/ numbers of interest ==")
for i, ln in enumerate(d["brief"].splitlines(), 1):
    if re.search(r"(936|22\.1|48\.0|1679|37\.7|27\.4|\b36\b|12\.60|bay|Bay|§|## )", ln):
        w(f"  L{i}: {ln[:150]}")
w("  -- site_a_metrics.json --")
w(json.dumps(J["a_site"], indent=1))
w("  -- site_b_metrics.json --")
w(json.dumps(J["b_site"], indent=1))

# ---------- J: GLB case ----------
w("\n== J: models dir listing ==")
md = os.path.join(r"C:\Users\kenic\Documents\realestate", "web_viewer", "public", "models")
for n in sorted(os.listdir(md)):
    w(f"  {n}  {os.path.getsize(os.path.join(md,n))}")

# ---------- K: viewer sched consistency ----------
w("\n== K: viewer schedule JSONs vs source ==")
va, vb = J["v_a_sched"], J["v_b_sched"]
w(f"  v_a keys={list(va.keys()) if isinstance(va,dict) else type(va)}")
w(f"  v_b keys={list(vb.keys()) if isinstance(vb,dict) else type(vb)}")
def briefdump(o, depth=0):
    if isinstance(o, dict):
        for k,v in o.items():
            if isinstance(v,(dict,list)): w("  "*depth+f"  {k}: {type(v).__name__} len={len(v)}")
            else: w("  "*depth+f"  {k}={v}")
briefdump(va); briefdump(vb)

P.close()
print("report written:", os.path.getsize(os.path.join(OUT,"final1.txt")), "bytes")