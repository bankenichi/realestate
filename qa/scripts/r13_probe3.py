# r13_probe3.py : hb_el schedule/keys/floors, panel chains/ticks, dedupe census, ring tags
import re, json, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"
S = 44.0
svg = open(SRC + r"\blueprints\opt_B\hero_b_elevations.svg").read()
lines = svg.split("\n")
sched = json.load(open(SRC + r"\blueprints\opt_B\hero_b_room_schedule.json"))
D, W = sched["door_schedule"], sched["window_schedule"]
for i, d in enumerate(D): d["id"] = "D%d" % (i + 1)
for i, w in enumerate(W): w["id"] = "W%d" % (i + 1)
PANELS = ["N1", "S1", "E1", "Y930", "X550", "N2", "S2", "E2", "Y990", "Y480W", "Y480E",
          "Y830W", "X370E", "X370", "X490", "Y1190"]
RUNS = {
    "N1": ("1", "Y", 0.00, 7.85, 0.00, 2.70), "S1": ("1", "Y", 0.00, 7.85, 0.00, 2.70),
    "E1": ("1", "X", 0.00, 14.40, 0.00, 2.70), "Y930": ("1", "Y", 0.20, 7.65, 0.00, 2.70),
    "X550": ("1", "X", 9.40, 14.20, 0.00, 2.70),
    "N2": ("2", "Y", 0.00, 7.85, 3.00, 5.70), "S2": ("2", "Y", 0.00, 7.85, 3.00, 5.70),
    "E2": ("2", "X", 0.00, 14.40, 3.00, 5.70), "Y990": ("2", "Y", 1.30, 7.65, 3.00, 5.70),
    "Y480W": ("2", "Y", 0.20, 3.70, 3.00, 5.70), "Y480E": ("2", "Y", 4.90, 7.65, 3.00, 5.70),
    "Y830W": ("2", "Y", 0.20, 3.80, 3.00, 5.70), "X370E": ("2", "X", 10.00, 14.20, 3.00, 5.70),
    "X370": ("2", "X", 0.20, 8.30, 3.00, 5.70), "X490": ("2", "X", 0.20, 8.30, 3.00, 5.70),
    "Y1190": ("2", "Y", 1.30, 3.70, 3.00, 5.70),
}
GF = {"N1", "S1", "E1", "Y930", "X550"}
EY0 = 588.0; SCHED_Y = 100.0

def lkey(s):
    m = re.match(r"<line ([^>]*?)/>", s)
    if not m: return s
    a = dict(re.findall(r"([\w-]+)=\"([^\"]*)\"", m.group(1)))
    p = sorted([(a["x1"], a["y1"]), (a["x2"], a["y2"])])
    return (p[0], p[1], a.get("stroke"), a.get("stroke-width"), a.get("stroke-dasharray"))
LINES = [s for s in lines if s.startswith("<line ")]
c = Counter(lkey(s) for s in LINES)
dups = {k: v for k, v in c.items() if v > 1}
print("hb_el lines=%d dupkeys=%d" % (len(LINES), len(dups)))
for k, v in list(dups.items())[:5]: print("  DUP", v, k)
PL = []
for s in LINES:
    a = dict(re.findall(r"([\w-]+)=\"([^\"]*)\"", s))
    PL.append((float(a["x1"]), float(a["y1"]), float(a["x2"]), float(a["y2"]),
               a.get("stroke"), a.get("stroke-width"), a.get("stroke-dasharray")))
deg = [p[:4] for p in PL if p[0] == p[2] and p[1] == p[3]]
print("zero-length lines: %d" % len(deg))
TX = []
for m in re.finditer(r'<text ([^>]*)>([^<]*)</text>', svg):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
    TX.append((float(a["x"]), float(a["y"]), a.get("fill"), a.get("font-size"), m.group(2)))
RECTS = []
for m in re.finditer(r'<rect ([^>]*)/>', svg):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
    RECTS.append(a)
prob = []

# ---- sheet size ----
_wh = re.search(r'width="(\d+)" height="(\d+)"', lines[0])
print("sheet %sx%s (expect 3336x1648)" % (_wh.group(1), _wh.group(2)))

# ---- schedule ----
rows = {}
for x, y, f, fs, t in TX:
    if fs == "10" and f == "#333" and SCHED_Y - 1 <= y <= SCHED_Y + 27 * 16 + 1:
        j = round((x - 96) / 517)
        if abs(x - (96 + j * 517)) < 0.01:
            rows.setdefault(round((y - SCHED_Y) / 16), {})[j] = t
print("sched rows found: %d (expect 28 incl header)" % len(rows))
def runkey_for(d):
    w, a, z = d["wall"], d["a"], d["z0"]
    if w in ("N", "S", "E"): return w + ("1" if z == 0.0 else "2")
    if z != 0.0:
        if w == "Y480": return "Y480W" if a < 3.70 else "Y480E"
        if w == "Y830": return "Y830W"
        if w == "X260": return "X370E"
    return {"X570": "X550"}.get(w, w)
for i, d in enumerate(D):
    r = rows.get(i + 1, {})
    k = runkey_for(d)
    if r.get(1) != k: prob.append(("sched-key", d["id"], r.get(1), k))
    if r.get(0) != d["id"]: prob.append(("sched-id", i + 1, r.get(0), d["id"]))
    if r.get(3) != "%.2f-%.2f" % (d["a"], d["b"]): prob.append(("sched-span", d["id"], r.get(3)))
    if r.get(4) != "%.2f" % (d["b"] - d["a"]): prob.append(("sched-w", d["id"], r.get(4)))
    if r.get(5) != "%.2f" % d["z0"]: prob.append(("sched-sill", d["id"], r.get(5)))
    if r.get(6) != "%.2f" % d["z1"]: prob.append(("sched-head", d["id"], r.get(6)))
    fl_row = 1 if d["z0"] == 0.0 else 2
    fl_key = 1 if k in GF else 2
    if fl_row != fl_key: prob.append(("sched-floor", d["id"], k, d["z0"]))
    if k not in PANELS: prob.append(("sched-key-not-panel", d["id"], k))
for i, w in enumerate(W):
    r = rows.get(19 + i, {})
    k = w["wall"] + ("2" if w["z0"] >= 3.0 else "1")
    if r.get(1) != k: prob.append(("sched-keyW", w["id"], r.get(1), k))
    if r.get(0) != w["id"]: prob.append(("sched-idW", w["id"], r.get(0)))
    if r.get(3) != "%.2f-%.2f" % (w["a0"], w["a1"]): prob.append(("sched-spanW", w["id"], r.get(3)))
    if k not in PANELS: prob.append(("sched-keyW-not-panel", w["id"], k))
print("schedule rows checked: keys/floors/values")
cols = sorted(set(j for r in rows.values() for j in r))
print("sched cols:", cols, "pitches:", [cols[i+1]-cols[i] for i in range(len(cols)-1)])

# ---- panel assignment (OPEN) ----
OPEN = {k: [] for k in PANELS}
for d in D:
    w, a = d["wall"], d["a"]
    if d["z0"] == 0.0:
        k = {"N": "N1", "S": "S1", "E": "E1", "Y930": "Y930", "X570": "X550"}[w]
    else:
        k = {"Y990": "Y990", "Y1190": "Y1190", "X370E": "X370E", "X490": "X490",
             "X370": "X370", "Y830": "Y830W"}.get(w)
        if w == "Y480": k = "Y480W" if a < 3.70 else "Y480E"
        if w == "X260": k = "X370E"
    OPEN[k].append((d, "a"))
for w in W:
    k = w["wall"] + ("2" if w["z0"] >= 3.0 else "1")
    OPEN[k].append((w, "a0"))

# ---- panel titles ----
titles = [(t[4].split("  ")[0], t[0], t[1]) for t in TX if re.match(r"^\w+  \[(GF|UF)\]", t[4])]
tk = [t[0] for t in titles]
if sorted(tk) != sorted(PANELS): prob.append(("titles", set(tk) ^ set(PANELS)))
for k, x, y in titles:
    idx = PANELS.index(k)
    col, row = idx % 4, idx // 4
    flr, ax, a0, a1, zf, zh = RUNS[k]
    L = (a1 - a0) * S
    ox = 96 + col * 800 + (800 - L) / 2
    oy = EY0 + row * 250 + 60
    if abs(x - ox) > 0.01 or abs(y - (oy - 34)) > 0.01: prob.append(("title-pos", k, x, y, ox, oy - 34))
    if ("[GF]" in [t[4] for t in TX if t[0] == ox and abs(t[1] - (oy - 34)) < 0.01][0]) != (flr == "1"):
        prob.append(("title-floor", k))
print("titles: %d/16 unique, positions ok" % len(titles))

# ---- panels: rects, chains, ticks, tags ----
def erows(cs, hw, gap=3.0):
    last, rr = [], []
    for cc in cs:
        r = 0
        while r < len(last) and cc - hw < last[r] + gap: r += 1
        if r == len(last): last.append(-1e9)
        rr.append(r); last[r] = cc + hw
    return rr

for idx, k in enumerate(PANELS):
    col, row = idx % 4, idx // 4
    flr, ax, a0, a1, zf, zh = RUNS[k]
    Lm = a1 - a0; L = Lm * S; H = (zh - zf) * S
    ox = 96 + col * 800 + (800 - L) / 2
    oy = EY0 + row * 250 + 60
    # panel rect
    pr = [r for r in RECTS if r.get("fill") == "none" and r.get("stroke") == "#3a3a3a"
          and r.get("stroke-width") == "2" and abs(float(r["x"]) - ox) < 0.01
          and abs(float(r["y"]) - oy) < 0.01 and abs(float(r["width"]) - L) < 0.01
          and abs(float(r["height"]) - H) < 0.01]
    if len(pr) != 1: prob.append(("panel-rect", k, len(pr)))
    # openings geometry
    ops = []
    for o, ab in OPEN[k]:
        a, b = (o["a"], o["b"]) if ab == "a" else (o["a0"], o["a1"])
        x0, x1 = ox + (a - a0) * S, ox + (b - a0) * S
        y0, y1 = oy + (zh - o["z1"]) * S, oy + (zh - o["z0"]) * S
        ops.append((o, x0, x1, y0, y1))
    # x-chain ticks + labels
    cuts = sorted(set([a0, a1]
                      + [(o["a"] if "a" in o else o["a0"]) for o, _ in OPEN[k]]
                      + [(o["b"] if "b" in o else o["a1"]) for o, _ in OPEN[k]]))
    exp_ticks = sorted(set(round(ox + (cc - a0) * S, 2) for cc in cuts))
    t1, t2 = oy + H + 24, oy + H + 32
    got = sorted(set(round(x1, 2) for x1, y1, x2, y2, st, sw, da in PL
                     if st == "#444" and sw == "0.5" and x1 == x2 and {y1, y2} == {t1, t2}
                     and ox - 0.5 <= x1 <= ox + L + 0.5))
    if got != exp_ticks: prob.append(("x-ticks", k, got, exp_ticks))
    labs = []
    for ca, cb in zip(cuts, cuts[1:]):
        xa, xb = ox + (ca - a0) * S, ox + (cb - a0) * S
        hit = [t for t in TX if abs(t[0] - (xa + xb) / 2) < 0.01 and abs(t[1] - (oy + H + 40)) < 0.01
               and t[2] == "#333" and re.match(r"^\d+\.\d\d$", t[4])]
        if len(hit) != 1: prob.append(("x-lab", k, ca, cb, len(hit)))
        labs.append("%.2f" % (cb - ca))
    ssum = round(sum(float(x) for x in labs), 2)
    if abs(ssum - Lm) > 0.005: prob.append(("x-sum", k, ssum, Lm))
    # z-chain
    zc = sorted(set([zf, zh] + [min(max(o["z0"], zf), zh) for o, _ in OPEN[k]]
                    + [min(max(o["z1"], zf), zh) for o, _ in OPEN[k]]))
    zt1, zt2 = ox - 4.0, ox - 30.0
    zgot = sorted(set(round(y1, 2) for x1, y1, x2, y2, st, sw, da in PL
                      if st == "#444" and sw == "0.6" and y1 == y2 and {x1, x2} == {zt1, zt2}
                      and abs(y1 - oy) < H + 1))
    zexp = sorted(set(round(oy + (zh - zz) * S, 2) for zz in zc))
    if zgot != zexp: prob.append(("z-ticks", k, zgot, zexp))
    zlabs = []
    for za, zb in zip(zc, zc[1:]):
        hit = [t for t in TX if t[2] == "#333" and abs(t[0] - (ox - 34)) < 0.01
               and abs(t[1] - (oy + (zh - (za + zb) / 2) * S + 2.5)) < 0.01 and re.match(r"^\d+\.\d\d$", t[4])]
        if len(hit) != 1: prob.append(("z-lab", k, za, zb, len(hit)))
        zlabs.append("%.2f" % (zb - za))
    zsum = round(sum(float(x) for x in zlabs), 2)
    if abs(zsum - (zh - zf)) > 0.005: prob.append(("z-sum", k, zsum, zh - zf))
    # ring tags + captions
    rows_z = erows([(x0 + x1) / 2 for _, x0, x1, _, _ in ops], 16.0)
    for (o, x0, x1, y0, y1), rz in zip(ops, rows_z):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ring = [t for t in TX if t[4] == o["id"] and abs(t[0] - cx) < 0.01 and abs(t[1] - (cy + 2.5)) < 0.01]
        if len(ring) != 1: prob.append(("ring", k, o["id"], len(ring)))
        cap = "%.2f-%.2f" % (o["z0"], o["z1"])
        if o["z0"] <= zf + 1e-6:
            ch = [t for t in TX if t[4] == cap and t[2] == "#0a6e6e" and abs(t[0] - cx) < 0.01
                  and abs(t[1] - (y1 - 7)) < 0.01]
        else:
            ch = [t for t in TX if t[4] == cap and t[2] == "#0a6e6e" and abs(t[0] - cx) < 0.01
                  and abs(t[1] - (y1 + 9 + 8 * rz)) < 0.01]
            lead = [p for p in PL if p[4] == "#0a6e6e" and p[0] == p[2] == cx
                    and abs(min(p[1], p[3]) - y1) < 0.01]
            if not lead: prob.append(("leader", k, o["id"]))
        if len(ch) != 1: prob.append(("caption", k, o["id"], cap, len(ch)))
    print("panel %-6s ops=%d x-ticks %d/%d sum=%.2f/%.2f z-ticks %d/%d sum=%.2f/%.2f" %
          (k, len(ops), len(got), len(exp_ticks), ssum, Lm, len(zgot), len(zexp), zsum, zh - zf))

# ---- misc counts ----
cnt = Counter((st, sw) for _, _, _, _, st, sw, da in PL)
print("dash FFL lines:", sum(1 for p in PL if p[6] == "3 2"), "(expect 16)")
print("win lines #333/0.7:", cnt[("#333", "0.7")], "(expect 16 = 8 fixed x2)")
dash = [p for p in PL if p[6] is not None]
if len(dash) != 16: prob.append(("dash-count", len(dash)))
if cnt[("#333", "0.7")] != 16: prob.append(("win-lines", cnt[("#333", "0.7")]))
# opening white rects
wr = [r for r in RECTS if r.get("fill") == "#ffffff" and r.get("stroke") == "#3a3a3a"
      and r.get("stroke-width") == "1"]
print("opening rects:", len(wr), "(expect 27)")
if len(wr) != 27: prob.append(("open-rects", len(wr)))
print("PROBLEMS:", prob if prob else "NONE")
