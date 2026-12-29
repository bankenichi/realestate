# r13_probe1.py : ha_el grid regression + chain sums + sheet structure (LIVE svg)
import re, json, sys
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"

svg = open(SRC + r"\blueprints\opt_A\hero_a_elevations.svg").read()
lines = svg.split("\n")
W = int(re.search(r'width="(\d+)"', lines[0]).group(1))
H = int(re.search(r'height="(\d+)"', lines[0]).group(1))
print("ha_el sheet %dx%d (expect 1100x2044)" % (W, H))

rects = re.findall(r'<rect x="([\d.\-]+)" y="([\d.\-]+)" width="([\d.\-]+)" height="([\d.\-]+)"', svg)
texts = []
for _m in re.finditer(r'<text ([^>]*)>([^<]*)</text>', svg):
    _a = dict(re.findall(r'([\w-]+)="([^"]*)"', _m.group(1)))
    texts.append((_a.get("x"), _a.get("y"), _a.get("text-anchor", "middle"), _m.group(2)))
lns = re.findall(r'<line x1="([\d.\-]+)" y1="([\d.\-]+)" x2="([\d.\-]+)" y2="([\d.\-]+)"', svg)

# panel wall rects: fill #f6f4ef
panels = [r for r in rects if r[2] not in ("0",) ]
# identify panel rects by width matching run lengths*60
S = 60.0
WALLS = [
    ("EXT N", "x", -0.2, 12.4, 2.82), ("EXT S", "x", -0.2, 12.4, 2.82),
    ("EXT W", "y", -0.2, 8.8, 2.82), ("EXT E", "y", -0.2, 8.8, 2.82),
    ("BAND_S", "x", 0.0, 12.2, 2.70),
    ("K_N3", "y", 4.3, 8.6, 2.70), ("N3_H", "y", 4.3, 8.6, 2.70),
    ("H_B2", "y", 4.3, 8.6, 2.70), ("B2_C1", "y", 4.3, 8.6, 2.70),
    ("C1_C2", "y", 4.3, 8.6, 2.70), ("C1_SUB", "x", 8.5, 10.3, 2.70),
    ("C2_SUB", "x", 10.4, 12.2, 2.70), ("LIV_MS", "y", 0.0, 4.2, 2.70),
    ("MB_NOOK", "y", 0.0, 4.2, 2.70),
]
# grid placement per generator
GRID0 = 1306.8; ROWG = 226.0
pidx = 0
panel_pos = {}
oy_full = 188.0
for lab, ax, a0, a1, zt in WALLS:
    L = a1 - a0
    prun = lab not in ("EXT N", "EXT S", "EXT W", "EXT E", "BAND_S")
    if prun:
        pidx += 1
        ox = 70 + ((pidx - 1) % 3) * 343.3333 + (343.3333 - L * S) / 2.0
        oy0 = GRID0 + ((pidx - 1) // 3) * ROWG
    else:
        ox = (1100 - L * S) / 2.0
        oy0 = oy_full
        oy_full = oy0 + zt * S + 56
    panel_pos[lab] = (ox, oy0)

# check every panel rect present at expected pos, x>=0, x+width<=1100, y+height<=H
bad = []
for lab, (ox, oy0) in panel_pos.items():
    L = None
    for l2, ax, a0, a1, zt in WALLS:
        if l2 == lab: L = (a1 - a0) * S; Hh = zt * S
    found = any(abs(float(rx) - ox) < 0.01 and abs(float(ry) - oy0) < 0.01
                and abs(float(rw) - L) < 0.01 and abs(float(rh) - Hh) < 0.01
                for rx, ry, rw, rh in rects)
    if not found: bad.append(("missing", lab, ox, oy0))
    if ox < 0 or ox + L > 1100: bad.append(("x-out", lab, ox, ox + L))
    if oy0 + Hh > H: bad.append(("y-out", lab, oy0 + Hh))
print("panel rects: %d/14 placed, issues=%s" % (14 - len([b for b in bad if b[0]=='missing']), bad))

# rows: grid panels oy0 values
grid_oy = sorted(set(round(panel_pos[l][1], 1) for l in panel_pos if l not in ("EXT N","EXT S","EXT W","EXT E","BAND_S")))
print("grid rows oy0:", grid_oy, "(expect 3 rows 1306.8/1532.8/1758.8)")
grid_cols = sorted(set(round(panel_pos[l][0], 1) for l in panel_pos if l not in ("EXT N","EXT S","EXT W","EXT E","BAND_S")))
print("grid col ox set:", grid_cols)

# z-axis labels: anchor end at ox-34 -> min x over all such texts
zlab = [(float(x), t) for x, y, anch, t in texts if anch == "end"]
print("anchor=end texts: n=%d min_x=%.3f" % (len(zlab), min(x for x, _ in zlab)))
neg = [(x, t) for x, t in zlab if x < 0]
print("negative-x end-anchored:", neg)
# any element with x < 0 at all?
allx = [float(m) for m in re.findall(r'<(?:rect|text|line|circle) [^>]*?\bx="([\d.\-]+)"', svg)]
allx += [float(m) for m in re.findall(r'<line x1="([\d.\-]+)"', svg)]
allx += [float(m) for m in re.findall(r'<circle cx="([\d.\-]+)"', svg)]
print("min x over all elements: %.3f" % min(allx))

# per-panel chain sums: parse texts grouped by panel y-band
def panel_texts(ox, oy0, L, Hh):
    out = []
    for x, y, anch, t in texts:
        x, y = float(x), float(y)
        if ox - 40 <= x <= ox + L + 5 and oy0 - 20 <= y <= oy0 + Hh + 30:
            out.append((x, y, anch, t))
    return out

# z-chain labels: anchor end, x == ox-34; x-chain labels: y == oy0+H+24
for lab, (ox, oy0) in panel_pos.items():
    for l2, ax, a0, a1, zt in WALLS:
        if l2 == lab: L = (a1 - a0) * S; Hh = zt * S; Lm = a1 - a0
    zvals = [float(t) for x, y, anch, t in panel_texts(ox, oy0, L, Hh)
             if anch == "end" and abs(x - (ox - 34)) < 0.01 and re.match(r'^\d+\.\d\d$', t)]
    zsum = round(sum(zvals), 2)
    xvals = [float(t) for x, y, anch, t in panel_texts(ox, oy0, L, Hh)
             if abs(y - (oy0 + Hh + 24)) < 0.01]
    xsum = round(sum(xvals), 2)
    ok = abs(zsum - zt) < 0.005 and abs(xsum - Lm) < 0.005
    print("%-8s z-chain %s sum=%.2f (top %.2f) | x-chain n=%d sum=%.2f (run %.2f) %s"
          % (lab, zvals, zsum, zt, len(xvals), xsum, Lm, "OK" if ok else "MISMATCH"))

# schedule rows pitch 412
sched = [(float(x), float(y), t) for x, y, anch, t in texts if "|" in t]
xs = sorted(set(round(x) for x, _, _ in sched))
print("sched rows=%d col x=%s pitch=%s" % (len(sched), xs, [xs[i+1]-xs[i] for i in range(len(xs)-1)]))

# dedupe census (ha_el had 0 dups in R12; confirm still 0 post-regen)
def lkey(s):
    m = re.match(r"<line ([^>]*?)/>", s)
    if not m: return s
    a = dict(re.findall(r"([\w-]+)=\"([^\"]*)\"", m.group(1)))
    p = sorted([(a["x1"], a["y1"]), (a["x2"], a["y2"])])
    return (p[0], p[1], a.get("stroke"), a.get("stroke-width"), a.get("stroke-dasharray"))
from collections import Counter
c = Counter(lkey(s) for s in lines if s.startswith("<line "))
dups = {k: v for k, v in c.items() if v > 1}
print("ha_el dup line keys: %d (inst %d)" % (len(dups), sum(dups.values())))
