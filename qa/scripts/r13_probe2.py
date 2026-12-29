# r13_probe2.py : hb_bp rails/ticks/labels vs CH/CHR, dedupe census, band offset, tags, rooms
import re, json, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"
S = 44.0
svg = open(SRC + r"\blueprints\opt_B\hero_b_blueprint.svg").read()
lines = svg.split("\n")
sched = json.load(open(SRC + r"\blueprints\opt_B\hero_b_room_schedule.json"))
rooms, D, W = sched["rooms"], sched["door_schedule"], sched["window_schedule"]
p1doors = [d for d in D if d["name"] != "HUB_GARAGE_DOOR"]

CH = {
    ("1", "N"): [0.00, 0.20, 0.85, 6.60, 7.65, 7.85],
    ("1", "S"): [0.00, 0.20, 0.30, 0.90, 2.00, 3.80, 5.50, 5.60, 5.90, 6.80, 7.65, 7.85],
    ("1", "W"): [0.00, 0.20, 9.30, 9.40, 14.20, 14.40],
    ("1", "E"): [0.00, 0.20, 9.30, 9.40, 9.50, 10.10, 11.00, 11.10, 11.40, 12.30, 12.50, 12.60, 14.20, 14.40],
    ("2", "N"): [0.00, 0.20, 1.20, 2.80, 3.70, 3.80, 4.90, 5.00, 5.20, 6.80, 7.65, 7.85],
    ("2", "S"): [0.00, 0.20, 1.20, 1.30, 1.60, 2.80, 3.70, 3.80, 4.40, 6.40, 7.65, 7.85],
    ("2", "W"): [0.00, 0.20, 4.80, 4.90, 8.30, 8.40, 9.40, 12.90, 14.20, 14.40],
    ("2", "E"): [0.00, 0.20, 5.40, 7.00, 8.30, 8.40, 9.90, 10.00, 10.90, 12.50, 14.20, 14.40],
}
CHR = [
    ("1", "Y", 9.35, 0.20, 7.65, [0.20, 4.50, 5.40, 7.65], -1, "Y930"),
    ("1", "X", 5.55, 9.40, 14.20, [9.40, 9.50, 10.30, 11.00, 11.30, 12.10, 12.50, 12.90, 13.70, 14.20], -1, "X550"),
    ("2", "X", 1.25, 9.90, 14.20, [9.90, 14.20], +1, "X125"),
    ("2", "Y", 6.15, 0.20, 3.70, [0.20, 3.70], -1, "Y615"),
    ("2", "Y", 2.25, 4.90, 7.65, [4.90, 7.65], -1, "Y225"),
    ("2", "Y", 9.95, 1.30, 7.65, [1.30, 5.40, 6.20, 7.65], -1, "Y990"),
    ("2", "X", 4.95, 0.20, 8.30, [0.20, 0.60, 1.40, 3.00, 3.80, 5.90, 6.70, 8.30], +1, "X490"),
    ("2", "X", 3.75, 0.20, 8.30, [0.20, 3.60, 4.40, 8.30], -1, "X370"),
    ("2", "Y", 4.85, 4.90, 7.65, [4.90, 5.60, 6.40, 7.65], +1, "Y480E"),
    ("2", "Y", 4.15, 5.00, 7.65, [5.00, 7.65], -1, "Y415"),
    ("2", "Y", 4.85, 0.20, 3.70, [0.20, 1.80, 2.60, 3.70], -1, "Y480W"),
    ("2", "X", 3.75, 10.00, 14.20, [10.00, 10.30, 11.10, 12.70, 13.50, 14.20], +1, "X370E"),
    ("2", "Y", 11.95, 1.30, 3.70, [1.30, 1.60, 2.40, 3.70], -1, "Y1190"),
    ("2", "Y", 8.35, 0.20, 3.80, [0.20, 1.80, 2.60, 3.80], -1, "Y830W"),
    ("2", "Y", 8.35, 4.90, 7.65, [4.90, 7.65], -1, "Y830E"),
]
WALL_T = {"N": ("Y", 0.00, 0.20), "S": ("Y", 14.20, 0.20), "E": ("X", 7.65, 0.20),
          "Y930": ("Y", 9.30, 0.10), "Y1250": ("Y", 12.50, 0.10), "Y990": ("Y", 9.90, 0.10),
          "Y1190": ("Y", 11.90, 0.10), "Y480": ("Y", 4.80, 0.10), "Y830": ("Y", 8.30, 0.10),
          "X570": ("X", 5.50, 0.10), "X260": ("X", 3.70, 0.10), "X490": ("X", 4.90, 0.10),
          "X370": ("X", 3.70, 0.10)}
OX = {"1": 96.0, "2": 590.8}
OY = 90.0

def lkey(s):
    m = re.match(r"<line ([^>]*?)/>", s)
    if not m: return s
    a = dict(re.findall(r"([\w-]+)=\"([^\"]*)\"", m.group(1)))
    p = sorted([(a["x1"], a["y1"]), (a["x2"], a["y2"])])
    return (p[0], p[1], a.get("stroke"), a.get("stroke-width"), a.get("stroke-dasharray"))

LINES = [s for s in lines if s.startswith("<line ")]
c = Counter(lkey(s) for s in LINES)
dups = {k: v for k, v in c.items() if v > 1}
print("hb_bp lines=%d dupkeys=%d (dup inst %d)" % (len(LINES), len(dups), sum(dups.values())))
for k, v in list(dups.items())[:5]: print("  DUP", v, k)

def parse_lines():
    out = []
    for s in LINES:
        a = dict(re.findall(r"([\w-]+)=\"([^\"]*)\"", s))
        out.append((float(a["x1"]), float(a["y1"]), float(a["x2"]), float(a["y2"]),
                    a.get("stroke"), a.get("stroke-width"), a.get("stroke-dasharray")))
    return out
PL = parse_lines()

def texts():
    out = []
    for m in re.finditer(r'<text ([^>]*)>([^<]*)</text>', svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        out.append((float(a["x"]), float(a["y"]), a.get("fill"), a.get("font-size"), m.group(2), a.get("transform")))
    return out
TX = texts()

def greedy_rows(cs, hw, gap=2):
    last, rows = [], []
    for cc, w in zip(cs, hw):
        r = 0
        while r < len(last) and cc - w / 2 < last[r] + gap: r += 1
        if r == len(last): last.append(-1e9)
        rows.append(r); last[r] = cc + w / 2
    return rows

# ---- perimeter rails ----
prob = []
for fl in ("1", "2"):
    ox = OX[fl]
    for side in ("N", "S", "W", "E"):
        cuts = CH[(fl, side)]
        horiz = side in ("N", "S")
        if horiz:
            ybase = OY if side == "N" else OY + 14.40 * S
            sg = -1 if side == "N" else 1
            off = 40 if side == "S" else 26
            ly = ybase + sg * off
            t1, t2 = ybase + sg * 14, ly
            ticks = [(x1, y1) for x1, y1, x2, y2, st, sw, da in PL
                     if st == "#444" and sw == "0.7" and {y1, y2} == {t1, t2}
                     and ox - 0.5 <= x1 <= ox + 7.85 * S + 0.5 and x1 == x2]
            tset = sorted(set(round((x1 - ox) / S, 2) for x1, _ in ticks))
            exp = sorted(set(cuts))
            segs = list(zip(cuts, cuts[1:]))
            hw = [len("%.2f" % (b - a)) * 2.2 + 2 for a, b in segs]
            cs = [ox + ((a + b) / 2) * S for a, b in segs]
            rows = greedy_rows(cs, hw)
            labs = []
            for i, (a, b) in enumerate(segs):
                x0, x1 = ox + a * S, ox + b * S
                lx = (x0 + x1) / 2
                ly2 = ybase + sg * (off + 10 + rows[i] * 9)
                hit = [t for t in TX if abs(t[0] - lx) < 0.01 and abs(t[1] - ly2) < 0.01
                       and t[2] == "#333" and re.match(r"^\d+\.\d\d$", t[4])]
                if len(hit) != 1: prob.append(("perim-lab", fl, side, i, "%.2f" % (b - a), lx, ly2, len(hit)))
                labs.append("%.2f" % (b - a))
            # extra #333 floats in rail band?
            band = [(t[4]) for t in TX if t[2] == "#333" and re.match(r"^\d+\.\d\d$", t[4])
                    and ox - 1 <= t[0] <= ox + 7.85 * S + 1 and min(ly, ly2 - 60) - 12 <= t[1] <= max(ly, ly2 + 60) + 12]
        else:
            xbase = ox if side == "W" else ox + 7.85 * S
            sg = -1 if side == "W" else 1
            t1, t2 = xbase + sg * 14, xbase + sg * 26
            ticks = [(y1, x1) for x1, y1, x2, y2, st, sw, da in PL
                     if st == "#444" and sw == "0.7" and {x1, x2} == {t1, t2}
                     and OY - 0.5 <= y1 <= OY + 14.40 * S + 0.5 and y1 == y2]
            tset = sorted(set(round((y1 - OY) / S, 2) for y1, _ in ticks))
            exp = sorted(set(cuts))
            segs = list(zip(cuts, cuts[1:]))
            hw = [len("%.2f" % (b - a)) * 2.2 + 2 for a, b in segs]
            cs = [OY + ((a + b) / 2) * S for a, b in segs]
            rows = greedy_rows(cs, hw)
            labs = []
            for i, (a, b) in enumerate(segs):
                y0, y1 = OY + a * S, OY + b * S
                lx = xbase + sg * (36 + rows[i] * 9)
                ly = (y0 + y1) / 2
                hit = [t for t in TX if abs(t[0] - lx) < 0.01 and abs(t[1] - ly) < 0.01
                       and t[2] == "#333" and re.match(r"^\d+\.\d\d$", t[4])]
                if len(hit) != 1: prob.append(("perim-lab", fl, side, i, "%.2f" % (b - a), lx, ly, len(hit)))
                labs.append("%.2f" % (b - a))
        if tset != exp: prob.append(("ticks", fl, side, "got", tset, "exp", exp))
        ssum = round(sum(float(x) for x in labs), 2)
        if abs(ssum - (cuts[-1] - cuts[0])) > 0.005: prob.append(("sum", fl, side, ssum, cuts[-1] - cuts[0]))
        print("rail %s%s: ticks %d/%d %s | labels %s sum=%.2f" %
              (fl, side, len(tset), len(exp), "OK" if tset == exp else "BAD", "|".join(labs), ssum))

# ---- rchains ----
for fl, axis, fixed, a0, a1, cuts, sgn, key in CHR:
    ox = OX[fl]
    d = sgn * (52 if (axis == "X" and abs(fixed - 5.55) < 0.01 and fl == "1") else 14)
    if axis == "Y":
        yd = OY + fixed * S + d
        t1, t2 = yd - 3.0, yd + 3.0
        ticks = [(x1, y1) for x1, y1, x2, y2, st, sw, da in PL
                 if st == "#9aa" and sw == "0.4" and x1 == x2 and {y1, y2} == {t1, t2}
                 and ox + a0 * S - 4 <= x1 <= ox + a1 * S + 4]
        tset = sorted(set(round((x1 - ox) / S, 2) for x1, _ in ticks))
        lx_of = lambda c: ox + c * S + (43 if key == "Y615" else 0)
        ly_of = lambda: yd + sgn * 10
    else:
        xl = ox + fixed * S + d
        t1, t2 = xl - 3.0, xl + 3.0
        ticks = [(y1, x1) for x1, y1, x2, y2, st, sw, da in PL
                 if st == "#9aa" and sw == "0.4" and y1 == y2 and {x1, x2} == {t1, t2}
                 and OY + a0 * S - 4 <= y1 <= OY + a1 * S + 4]
        tset = sorted(set(round((y1 - OY) / S, 2) for y1, _ in ticks))
        lx_of = lambda c: xl + sgn * 10
        ly_of = lambda c: None
    exp = sorted(set(cuts))
    if tset != exp: prob.append(("rch-ticks", key, "got", tset, "exp", exp))
    labs = []
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if axis == "Y":
            mx, my = lx_of((a + b) / 2), ly_of()
        else:
            mx, my = lx_of(0), OY + ((a + b) / 2) * S
        hit = [t for t in TX if t[2] == "#667" and abs(t[0] - mx) < 0.01 and abs(t[1] - my) < 0.01
               and re.match(r"^\d+\.\d\d$", t[4])]
        if len(hit) != 1: prob.append(("rch-lab", key, i, "%.2f" % (b - a), mx, my, len(hit)))
        labs.append("%.2f" % (b - a))
    ssum = round(sum(float(x) for x in labs), 2)
    if abs(ssum - (a1 - a0)) > 0.005: prob.append(("rch-sum", key, ssum, a1 - a0))
    print("rchain %-6s ticks %d/%d %s | sum=%.2f/%.2f %s" %
          (key, len(tset), len(exp), "OK" if tset == exp else "BAD", ssum, a1 - a0,
           "OK" if abs(ssum - (a1 - a0)) < 0.005 else "BAD"))

# ---- band / segment schedule ----
titles = [(t[1], t[0]) for t in TX if t[4].startswith("segment schedule")]
tU = min(t[0] for t in titles); tG = max(t[0] for t in titles)   # UF block smaller y, GF below
print("sched titles y:", sorted(titles), "delta=%.1f (expect 49.5)" % (tG - tU))
gy, uy = tG, tU
UF_ONLY = {"X125", "Y615", "Y225", "Y990", "X490", "X370", "Y480E", "Y415", "Y480W",
           "X370E", "Y1190", "Y830W", "Y830E"}
GF_ONLY = {"Y930", "X550"}
rowsG, rowsU = [], []
for t in TX:
    if t[2] != "#333" or ":" not in t[4] or t[4].startswith("segment schedule"): continue
    if not (tU - 5 < t[1] < tU + 175): continue
    k = t[4].split(":", 1)[0].strip()
    if k in UF_ONLY: rowsU.append((t[1], t[4]))
    elif k in GF_ONLY: rowsG.append((t[1], t[4]))
    else: (rowsU if t[1] < tU + 50 else rowsG).append((t[1], t[4]))
rowsG.sort(); rowsU.sort()
print("GF block rows=%d UF block rows=%d (expect 6/17)" % (len(rowsG), len(rowsU)))
for y, r in rowsG: print("  G|", r[:80])
for y, r in rowsU: print("  U|", r[:80])
# legend values vs CH/CHR diffs
expG = {}
for side in "NSEW":
    cc = CH[("1", side)]
    expG[side] = " | ".join("%.2f" % (cc[k + 1] - cc[k]) for k in range(len(cc) - 1))
for r in CHR:
    if r[0] == "1": expG[r[7]] = " | ".join("%.2f" % (r[5][k + 1] - r[5][k]) for k in range(len(r[5]) - 1))
expU = {}
for side in "NSEW":
    cc = CH[("2", side)]
    expU[side] = " | ".join("%.2f" % (cc[k + 1] - cc[k]) for k in range(len(cc) - 1))
for r in CHR:
    if r[0] == "2": expU[r[7]] = " | ".join("%.2f" % (r[5][k + 1] - r[5][k]) for k in range(len(r[5]) - 1))
for blk, exp in ((rowsG, expG), (rowsU, expU)):
    order = ["N", "S", "W", "E"] + [r[7] for r in CHR if r[0] == ("1" if exp is expG else "2")]
    got = [r.split(":", 1)[0].strip() for _, r in blk]
    if got != order: prob.append(("legend-order", blk is rowsU, got, order))
    for y, r in blk:
        k, v = r.split(":", 1)
        k, v = k.strip(), v.strip()
        if k not in exp: prob.append(("legend-key", k))
        elif exp[k] != v: prob.append(("legend-val", k, v, exp[k]))
print("legend keys/values/order checked vs CH/CHR")
# footer clearance
foot = [t[1] for t in TX if "wall thickness" in t[4]]
lastU = max(y for y, _ in rowsU)
print("UF last row y=%.1f footer y=%s clear=%s" % (lastU, foot, lastU < foot[0] - 4 if foot else "?"))

# ---- overall rails ----
ov = [(t[4], round(t[0], 1), round(t[1], 1)) for t in TX if re.match(r"^\d+\.\d\d (built|plot)$", t[4])]
print("overall labels:", sorted(ov))
vert = [(t[4], t[5]) for t in TX if "18.40 plot" in t[4]]
print("vert plot labels:", len(vert), vert[0][1] if vert else None)
# end ticks: built rule yb+60..68 at ox & ox+345.4; plot yb+78..86 at ox & ox+404.8; vert rule
yb = OY + 18.40 * S
et = 0
for fl in ("1", "2"):
    ox = OX[fl]
    for (xx, yy1, yy2) in [(ox, yb + 60, yb + 68), (ox + 7.85 * S, yb + 60, yb + 68),
                           (ox, yb + 78, yb + 86), (ox + 9.20 * S, yb + 78, yb + 86),
                           (ox - 62, OY, yb)]:
        if any(abs(x1 - xx) < 0.01 and {y1, y2} == {yy1, yy2} and st == "#111" for x1, y1, x2, y2, st, sw, da in PL):
            et += 1
print("overall end ticks found %d/10 (5 per panel: 2 built + 2 plot + 1 vert... vert has 2)" % et)
# vert rule end ticks at oy/yb
for fl in ("1", "2"):
    ox = OX[fl]
    for yy in (OY, yb):
        ok = any({x1, x2} == {ox - 66, ox - 58} and y1 == y2 == yy and st == "#111" for x1, y1, x2, y2, st, sw, da in PL)
        if not ok: prob.append(("vert-endtick", fl, yy))

# ---- dashed survival ----
dash = [(s) for s in LINES if 'stroke-dasharray' in s]
print("dashed lines: %d %s" % (len(dash), dash[:2]))

# ---- category counts vs expected ----
gdoors = [d for d in p1doors if d["z0"] == 0.0]
udoors = [d for d in p1doors if d["z0"] != 0.0]
gwins = [w for w in W if w["z0"] < 3.0]
uwins = [w for w in W if w["z0"] >= 3.0]
exp_jamb = 2 * (len(gdoors) + len(gwins) + 1 + len(udoors) + len(uwins))
exp_win = 2 * sum(1 for w in W if w["kind"] != "slider" and w["kind"] != "sec")
exp_sec = sum(1 for w in W if w["kind"] in ("slider", "sec"))
exp_track = 2 * sum(1 for d in p1doors if d["kind"] == "slide")
exp_hinge = 1 * sum(1 for d in p1doors if d["kind"] != "slide")
cnt = Counter((st, sw) for _, _, _, _, st, sw, da in PL)
print("jamb #3a3a3a/2: %d exp %d" % (cnt[("#3a3a3a", "2")], exp_jamb))
print("win #3a3a3a/0.7: %d exp %d" % (cnt[("#3a3a3a", "0.7")], exp_win))
print("sec dash /track/swing-hinge:", cnt[("#3a3a3a", "0.9")], cnt[("#c62828", "0.7")], cnt[("#c62828", "2")],
      "exp", exp_sec, exp_track, exp_hinge)
print("tread #8d6e63:", cnt[("#8d6e63", "1")], "exp 14")
if cnt[("#3a3a3a", "2")] != exp_jamb: prob.append(("jamb-count", cnt[("#3a3a3a", "2")], exp_jamb))
if cnt[("#8d6e63", "1")] != 14: prob.append(("tread-count", cnt[("#8d6e63", "1")]))
# degenerate (zero-length) lines census
deg = [(x1, y1, st, sw) for x1, y1, x2, y2, st, sw, da in PL if x1 == x2 and y1 == y2]
print("zero-length lines: %d %s" % (len(deg), deg[:6]))
if deg: prob.append(("degenerate-lines", len(deg), deg[:6]))

# ---- door/window tags ----
tags = [(t[4], t[0], t[1]) for t in TX if re.match(r"^[DW]\d+$", t[4])]
tids = sorted(t[0] for t in tags)
exp_ids = ["D%d" % i for i in range(1, 19)] + ["W%d" % i for i in range(1, 10)]
if tids != sorted(exp_ids): prob.append(("tag-ids", set(exp_ids) ^ set(tids)))
print("tags: %d (D %d / W %d) ids-match=%s" % (len(tags), sum(1 for t in tids if t[0] == "D"),
      sum(1 for t in tids if t[0] == "W"), tids == sorted(exp_ids)))
def near(tid, ex, ey):
    return [t for t in tags if t[0] == tid and abs(t[1] - ex) < 0.5 and abs(t[2] - (ey + 2)) < 0.5]
tp = []
# D1 hardcoded
if not near("D1", OX["1"] + 3.725 * S, OY + 0.10 * S): tp.append("D1")
# p1 doors: match by geometry
used = set()
for i, d in enumerate(p1doors):
    fl = "1" if d["z0"] == 0.0 else "2"
    ax, fx, t = WALL_T[d["wall"]]
    c = fx + t / 2
    m = (d["a"] + d["b"]) / 2 if d["kind"] != "slide" else d["b"] + 0.25
    ex, ey = (OX[fl] + m * S, OY + c * S) if ax == "Y" else (OX[fl] + c * S, OY + m * S)
    did = "D%d" % (i + 2)
    if not near(did, ex, ey): tp.append((did, d["name"], round(ex, 1), round(ey, 1)))
for i, w in enumerate(W):
    fl = "2" if w["z0"] >= 3.0 else "1"
    c = {"N": 0.10, "S": 14.30, "E": 7.75}[w["wall"]]
    m = (w["a0"] + w["a1"]) / 2
    ex, ey = (OX[fl] + m * S, OY + c * S) if w["wall"] in ("N", "S") else (OX[fl] + c * S, OY + m * S)
    if not near("W%d" % (i + 1), ex, ey): tp.append(("W%d" % (i + 1), w["name"], round(ex, 1), round(ey, 1)))
print("tag position misses:", tp if tp else "none (27/27)")
if tp: prob.append(("tag-pos", tp))

# ---- rooms ----
rl = {}
for t in TX:
    m = re.match(r"^(\d+\.\d\d) x (\d+\.\d\d) m usable$", t[4])
    if m and t[2] == "#0a6e6e":
        fl = "1" if t[0] < 550 else "2"
        rl.setdefault(fl, []).append((round(t[0], 1), float(m.group(1)), float(m.group(2))))
for fl in ("1", "2"):
    exp = sorted(sorted(["%.2f" % (r["rect_m"][2] - r["rect_m"][0]), "%.2f" % (r["rect_m"][3] - r["rect_m"][1])])
                 for r in rooms if r["floor"] == fl)
    got = sorted(sorted(["%.2f" % a, "%.2f" % b]) for _, a, b in rl.get(fl, []))
    print("rooms %s: %d labels, dims match=%s" % (fl, len(got), got == exp))
    if got != exp: prob.append(("rooms", fl, got, exp))
names = sorted(t[4] for t in TX if t[4] in set(r["name"] for r in rooms))
print("room name texts: %d (expect 42 = 21x2 halo pairs)" % len(names))

print("PROBLEMS:", prob if prob else "NONE")
