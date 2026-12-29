# Hero B opening sheet: plan with D#/W# tags + schedule + simplified frontal
# elevation per wall run with openings (position dims along wall, sill/head
# heights). Pure python, no bpy. Reads DOORS/WINDOWS from hu_b_p1.py.
import re

SRC = r"C:\Users\kenic\Documents\realestate"
S = 44.0

raw = open(SRC + r"\blender\work\hu_b_p1.py", "rb").read().decode("latin-1")
DOORS = [dict(name=m.group(1), kind=m.group(2), wall=m.group(3), a=float(m.group(4)),
              b=float(m.group(5)), z0=float(m.group(6)), z1=float(m.group(7)))
         for m in re.finditer(r'dict\(name="([^"]+)",\s*kind="([^"]+)",\s*wall="([^"]+)",\s*a=([0-9.]+),\s*b=([0-9.]+),\s*z0=([0-9.]+),\s*z1=([0-9.]+)', raw)]
WINS = [dict(name=m.group(1), wall=m.group(2), a0=float(m.group(3)), a1=float(m.group(4)),
             z0=float(m.group(5)), z1=float(m.group(6)), kind=m.group(7))
        for m in re.finditer(r'dict\(name="([^"]+)",\s*wall="([^"]+)",\s*a0=([0-9.]+),\s*a1=([0-9.]+),\s*z0=([0-9.]+),\s*z1=([0-9.]+),\s*kind="([^"]+)"', raw)]
# garage sectional door: p2a N-wall opening (locked D21), not in p1 DOORS
DOORS.insert(0, dict(name="HUB_GARAGE_DOOR", kind="sec", wall="N",
                     a=0.85, b=6.60, z0=0.00, z1=2.30))
for i, d in enumerate(DOORS):
    d["id"] = "D%d" % (i + 1)
for i, w in enumerate(WINS):
    w["id"] = "W%d" % (i + 1)

# wall run key -> (floor, axis, along0, along1, z_ffl, z_head, view label)
RUNS = {
    "N1": ("1", "Y", 0.00, 7.85, 0.00, 2.70, "N street face - view from street (+Y)"),
    "S1": ("1", "Y", 0.00, 7.85, 0.00, 2.70, "S yard face - view from yard (-Y)"),
    "E1": ("1", "X", 0.00, 14.40, 0.00, 2.70, "E face - view from corridor (+X)"),
    "Y930": ("1", "Y", 0.20, 7.65, 0.00, 2.70, "GF garage/house partition - view from garage (-Y)"),
    "X550": ("1", "X", 9.40, 14.20, 0.00, 2.70, "GF service partition - view from great room (-X)"),
    "N2": ("2", "Y", 0.00, 7.85, 3.00, 5.70, "N street face - view from street (+Y)"),
    "S2": ("2", "Y", 0.00, 7.85, 3.00, 5.70, "S yard face - view from yard (-Y)"),
    "E2": ("2", "X", 0.00, 14.40, 3.00, 5.70, "E face - view from corridor (+X)"),
    "Y990": ("2", "Y", 1.30, 7.65, 3.00, 5.70, "UF hall/master partition - view from hall (-Y)"),
    "Y480W": ("2", "Y", 0.20, 3.70, 3.00, 5.70, "UF closet/office partition W - view from bed3/closet (-Y)"),
    "Y480E": ("2", "Y", 4.90, 7.65, 3.00, 5.70, "UF hall/east column partition - view from hall (-Y)"),
    "Y830W": ("2", "Y", 0.20, 3.80, 3.00, 5.70, "UF hall/west column partition - view from hall (+Y)"),
    "X370E": ("2", "X", 10.00, 14.20, 3.00, 5.70, "UF wic/mbath partition - view from wic (-X)"),
    "X370": ("2", "X", 0.20, 8.30, 3.00, 5.70, "UF bed3/office partition - view from bed3 (-X)"),
    "X490": ("2", "X", 0.20, 8.30, 3.00, 5.70, "UF east column/hall_ns partition - view from hall_ns (+X)"),
    "Y1190": ("2", "Y", 1.30, 3.70, 3.00, 5.70, "UF wic/mbath partition - view from wic (+Y)"),
}

def run_key(wall, a):
    if wall == "N":
        return "N1" if a >= 0 and DOORS and False else None
    return None

# assign openings to runs
OPEN = {k: [] for k in RUNS}
for d in DOORS:
    w, a = d["wall"], d["a"]
    if d["z0"] == 0.0:
        k = {"N": "N1", "S": "S1", "E": "E1", "Y930": "Y930", "X570": "X550"}[w]
    else:
        k = {"Y990": "Y990", "Y1190": "Y1190", "X370E": "X370E", "X490": "X490",
             "X370": "X370", "Y830": "Y830W"}.get(w)
        if w == "Y480":
            k = "Y480W" if a < 3.70 else "Y480E"
        if w == "X260":
            k = "X370E"
    OPEN[k].append(d)
for w in WINS:
    k = {"N": "N1", "S": "S1", "E": "E1"}[w["wall"]]
    k = k[:-1] + "2" if w["z0"] >= 3.0 else k
    OPEN[k].append(w)

out = []
def add(s):
    out.append(s)

def txt(x, y, s_, size=8, fill="#333", anchor="middle", rot=None):
    t = ' transform="rotate(%s %s %s)"' % (rot, x, y) if rot else ""
    add('<text x="%s" y="%s" font-size="%s" text-anchor="%s" fill="%s"%s>%s</text>' % (x, y, size, anchor, fill, t, s_))

def _erows(spans, hw, gap=3.0):
    """greedy row assignment so labels never overlap."""
    last, rows = [], []
    for c in spans:
        r = 0
        while r < len(last) and c - hw < last[r] + gap:
            r += 1
        if r == len(last):
            last.append(-1e9)
        rows.append(r)
        last[r] = c + hw
    return rows

COLW = 800.0
PANELS = ["N1", "S1", "E1", "Y930", "X550",
          "N2", "S2", "E2", "Y990", "Y480W", "Y480E",
          "Y830W", "X370E", "X370", "X490", "Y1190"]
NCOL = 4
ROWH = 250.0
PLX, PLY = 96.0, 40.0             # sheet origin (plan tag block dropped: tags live on the blueprint)
PLAN_W = 7.85 * S + 150.0
SCHED_Y = PLY + 60.0
NROWS = (len(PANELS) + NCOL - 1) // NCOL
EY0 = SCHED_Y + (len(DOORS) + len(WINS) + 1) * 16 + 40

add('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica,Arial,sans-serif">'
    % (int(PLX + NCOL * COLW + 40), int(EY0 + NROWS * ROWH + 60)))
add('<rect width="100%" height="100%" fill="#ffffff"/>')
txt(PLX, 38, "HERO B - OPENING SHEET: plan tags + schedule + frontal elevations per wall run - dims 2 dp, heights absolute z (m)", 13, "#111", "start")

# ---------------- plan tags ----------------
def plan(fl, ox, oy):
    txt(ox, oy - 28, "GROUND FLOOR" if fl == "1" else "UPPER FLOOR", 11, "#222", "start")
    # wall centre lines (thin)
    segs = {"1": [(0.00, 0.10, 0.00, 7.85), (14.30, 14.30, 0.00, 7.85), (0.10, 0.10, 0.00, 14.40), (7.75, 7.75, 0.00, 14.40),
                  (9.35, 9.35, 0.20, 7.65), (5.55, 5.55, 9.40, 14.20), (11.05, 11.05, 5.60, 7.65), (12.55, 12.55, 5.60, 7.65)],
            "2": [(0.00, 0.10, 0.00, 7.85), (14.30, 14.30, 0.00, 7.85), (0.10, 0.10, 0.00, 14.40), (7.75, 7.75, 0.00, 14.40),
                  (9.95, 9.95, 1.30, 7.65), (11.95, 11.95, 1.30, 3.70), (3.75, 3.75, 10.00, 14.20), (1.25, 1.25, 9.40, 14.20),
                  (8.35, 8.35, 0.20, 3.80), (8.35, 8.35, 4.90, 7.65), (4.85, 4.85, 0.20, 3.70), (1.45, 1.45, 4.90, 8.30),
                  (4.85, 4.85, 4.90, 7.65), (3.75, 3.75, 0.20, 8.30), (4.95, 4.95, 0.20, 8.30), (2.25, 2.25, 4.90, 7.65)]}[fl]
    for f0, f1, s0, s1 in segs:
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#999" stroke-width="1"/>'
            % (ox + s0 * S, oy + f0 * S, ox + s1 * S, oy + f1 * S))
    TAGOFF = {"N1": (0, -16), "N2": (0, -16), "S1": (0, 16), "S2": (0, 16),
              "E1": (16, 0), "E2": (16, 0), "Y930": (0, -16), "Y990": (0, -16),
              "Y1190": (0, 16), "Y480W": (0, 16), "Y480E": (0, -16), "Y830W": (0, 16),
              "X550": (-16, 0), "X370E": (-16, 0), "X370": (-16, 0), "X490": (-16, 0)}
    for k in RUNS:
        if RUNS[k][0] != fl:
            continue
        flr, ax, a0, a1, zf, zh, lab = RUNS[k]
        for o in OPEN[k]:
            a, b = (o["a"], o["b"]) if "a" in o else (o["a0"], o["a1"])
            mid = (a + b) / 2.0
            if ax == "Y":
                fx = {"N1": 0.10, "S1": 14.30, "Y930": 9.35, "Y990": 9.95, "Y480W": 4.85,
                      "Y480E": 4.85, "Y830W": 8.35, "Y1190": 11.95, "N2": 0.10, "S2": 14.30}[k]
                px_, py_ = ox + mid * S, oy + fx * S
            else:
                fx = {"E1": 7.75, "X550": 5.55, "E2": 7.75, "X370E": 3.75, "X370": 3.75, "X490": 4.95}[k]
                px_, py_ = ox + fx * S, oy + mid * S
            dx, dy = TAGOFF[k]
            px_, py_ = px_ + dx, py_ + dy
            add('<circle cx="%s" cy="%s" r="9" fill="#ffffff" stroke="#c62828" stroke-width="1.2"/>' % (px_, py_))
            txt(px_, py_ + 3, o["id"], 7, "#c62828")

# ---------------- schedule ----------------
rows = [("ID", "wall run", "kind", "opening (m along wall)", "width", "sill z", "head z")]
def runkey_for(d):
    w, a, z = d["wall"], d["a"], d["z0"]
    if w in ("N", "S", "E"):
        return w + ("1" if z == 0.0 else "2")
    if z != 0.0:
        if w == "Y480":
            return "Y480W" if a < 3.70 else "Y480E"
        if w == "Y830":
            return "Y830W"
        if w == "X260":
            return "X370E"
    return {"X570": "X550"}.get(w, w)
for d in DOORS:
    rows.append((d["id"], runkey_for(d), d["kind"], "%.2f-%.2f" % (d["a"], d["b"]), "%.2f" % (d["b"] - d["a"]), "%.2f" % d["z0"], "%.2f" % d["z1"]))
for w in WINS:
    rows.append((w["id"], w["wall"] + ("2" if w["z0"] >= 3.0 else "1"), w["kind"], "%.2f-%.2f" % (w["a0"], w["a1"]), "%.2f" % (w["a1"] - w["a0"]), "%.2f" % w["z0"], "%.2f" % w["z1"]))
txt(PLX, SCHED_Y - 18, "SCHEDULE (absolute z; GF FFL 0.00 head 2.70 / UF FFL 3.00 head 5.70)", 10, "#111", "start")
for i, r in enumerate(rows):
    y = SCHED_Y + i * 16
    for j, c in enumerate(r):
        txt(PLX + j * 517, y, c, 10, "#333", "start")

# ---------------- elevations ----------------
for idx, k in enumerate(PANELS):
    col, row = idx % NCOL, idx // NCOL
    oy = EY0 + row * ROWH + 60
    flr, ax, a0, a1, zf, zh, lab = RUNS[k]
    L = (a1 - a0) * S
    ox = PLX + col * COLW + (COLW - L) / 2   # centre panel in slot: equal gutters (R9 #9)
    txt(ox, oy - 34, "%s  [%s]  %s" % (k, "GF" if flr == "1" else "UF", lab), 9, "#111", "start")
    H = (zh - zf) * S
    add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#3a3a3a" stroke-width="2"/>' % (ox, oy, L, H))
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#666" stroke-width="0.6" stroke-dasharray="3 2"/>' % (ox - 20, oy + H, ox + L + 20, oy + H))
    zcuts = sorted(set([zf, zh] + [min(max(o["z0"], zf), zh) for o in OPEN[k]]
                       + [min(max(o["z1"], zf), zh) for o in OPEN[k]]))
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.6"/>'
        % (ox - 30, oy + H, ox - 30, oy))
    for zc in zcuts:
        zy = oy + (zh - zc) * S
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.6"/>' % (ox - 4, zy, ox - 30, zy))
    for za, zb in zip(zcuts, zcuts[1:]):
        txt(ox - 34, oy + (zh - (za + zb) / 2) * S + 2.5, "%.2f" % (zb - za), 7, "#333", "end")
    cuts = [a0, a1]
    ops = []
    for o in OPEN[k]:
        a, b = (o["a"], o["b"]) if "a" in o else (o["a0"], o["a1"])
        x0 = ox + (a - a0) * S; x1 = ox + (b - a0) * S
        y0 = oy + (zh - o["z1"]) * S; y1 = oy + (zh - o["z0"]) * S
        ops.append((o, x0, x1, y0, y1, "a" in o))
        cuts += [a, b]
    rows_id = _erows([(x0 + x1) / 2 for _, x0, x1, _, _, _ in ops], 9.0)
    rows_z = _erows([(x0 + x1) / 2 for _, x0, x1, _, _, _ in ops], 16.0)
    for (o, x0, x1, y0, y1, isdoor), ri, rz in zip(ops, rows_id, rows_z):
        # hero A openings convention: outline box + ring tag (set language parity)
        add('<rect x="%s" y="%s" width="%s" height="%s" fill="#ffffff" stroke="#3a3a3a" stroke-width="1"/>'
            % (x0, y0, x1 - x0, y1 - y0))
        cx = (x0 + x1) / 2
        if not isdoor and o["kind"] not in ("slide", "slider"):
            ym = (y0 + y1) / 2   # window: double sill/head lines
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#333" stroke-width="0.7"/>' % (x0, ym - 2, x1, ym - 2))
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#333" stroke-width="0.7"/>' % (x0, ym + 2, x1, ym + 2))
        elif o["kind"] in ("slide", "slider"):   # two offset leaves, no diagonal
            mid = (x0 + x1) / 2
            add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#333" stroke-width="0.8"/>'
                % (x0 + 2, y0 + 4, mid - x0 - 4, y1 - y0 - 8))
            add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#333" stroke-width="0.8"/>'
                % (mid, y0 + 8, x1 - mid - 2, y1 - y0 - 8))
        add('<circle cx="%s" cy="%s" r="7.5" fill="#ffffff" stroke="#c62828" stroke-width="1"/>' % (cx, (y0 + y1) / 2))
        txt(cx, (y0 + y1) / 2 + 2.5, o["id"], 7.5, "#c62828")
        if o["z0"] <= zf + 1e-6:   # sill at FFL: caption inside the box, clear of the dim line
            txt(cx, y1 - 7, "%.2f-%.2f" % (o["z0"], o["z1"]), 8.5, "#0a6e6e")
        else:
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#0a6e6e" stroke-width="0.4"/>' % (cx, y1, cx, y1 + 7 + 8 * rz))
            txt(cx, y1 + 9 + 8 * rz, "%.2f-%.2f" % (o["z0"], o["z1"]), 8.5, "#0a6e6e")
    cuts = sorted(set(cuts))
    for c in cuts:
        x = ox + (c - a0) * S
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.5"/>' % (x, oy + H + 24, x, oy + H + 32))
    segs = [(ca, cb) for ca, cb in zip(cuts, cuts[1:]) if cb - ca >= 1e-6]
    for (ca, cb) in segs:
        xa = ox + (ca - a0) * S; xb = ox + (cb - a0) * S
        for cx in (xa, xb):
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.5"/>' % (cx, oy + H + 24, cx, oy + H + 32))
        txt((xa + xb) / 2, oy + H + 40, "%.2f" % (cb - ca), 7 if cb - ca >= 0.40 else 7, "#333")
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.6"/>' % (ox, oy + H + 28, ox + L, oy + H + 28))

add('</svg>')
import re as _re   # dedupe identical line geometry (R12 F1: boundary ticks drawn per adjacent segment, some reversed)
def _lkey(_s):
    _m = _re.match(r"<line ([^>]*?)/>", _s)
    if not _m:
        return _s
    _a = dict(_re.findall(r"([\w-]+)=\"([^\"]*)\"", _m.group(1)))
    _p = sorted([(_a["x1"], _a["y1"]), (_a["x2"], _a["y2"])])
    return (_p[0], _p[1], _a.get("stroke"), _a.get("stroke-width"), _a.get("stroke-dasharray"))
_seen = set(); _out = []
for _s in out:
    if _s.startswith("<line "):
        _k = _lkey(_s)
        if _k in _seen:
            continue
        _seen.add(_k)
    _out.append(_s)
open(SRC + r"\blueprints\opt_B\hero_b_elevations.svg", "w").write("\n".join(_out))
print("ELEVATIONS_OK doors=%d wins=%d panels=%d" % (len(DOORS), len(WINS), len(PANELS)))
