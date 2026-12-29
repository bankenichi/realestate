# Hero B standalone blueprint: walls drawn as closed poché bands (faces join
# at corners), per-segment dimension chains at 2 dp (exterior perimeter +
# interior wall runs), overall exterior dims, per-room USABLE dims, door
# openings cut in poché with red leaf + swing. Pure python, no bpy. D21 geom.
import json, re, math

SRC = r"C:\Users\kenic\Documents\realestate"
S = 44.0
NUDGE = {"Great Room + Kitchen": -0.45}   # wide label off the X550 GF chain zone (R7 F7)
ML, MT, MR, MB = 96.0, 90.0, 96.0, 290.0     # margins for dim chains + segment schedule
rooms = json.load(open(SRC + r"\blueprints\opt_B\hero_b_room_schedule.json"))["rooms"]

# wall bands per floor: (axis, fixed0, fixed1, along0, along1)
BANDS = {
    "1": [("Y", 0.00, 0.20, 0.00, 7.85), ("Y", 14.20, 14.40, 0.00, 7.85),
          ("X", 0.00, 0.20, 0.00, 14.40), ("X", 7.65, 7.85, 0.00, 14.40),
          ("Y", 9.30, 9.40, 0.20, 7.65),
          ("X", 5.50, 5.60, 9.40, 14.20), ("Y", 11.00, 11.10, 5.60, 7.65),
          ("Y", 12.50, 12.60, 5.60, 7.65)],
    "2": [("Y", 0.00, 0.20, 0.00, 7.85), ("Y", 14.20, 14.40, 0.00, 7.85),
          ("X", 0.00, 0.20, 0.00, 14.40), ("X", 7.65, 7.85, 0.00, 14.40),
          ("Y", 9.90, 10.00, 1.30, 7.65), ("X", 3.70, 3.80, 10.00, 14.20),
          ("Y", 11.90, 12.00, 1.30, 3.70), ("X", 1.20, 1.30, 9.90, 14.20),
          ("Y", 8.30, 8.40, 0.20, 3.80), ("Y", 8.30, 8.40, 4.90, 7.65),
          ("Y", 4.80, 4.90, 0.20, 3.70), ("Y", 6.10, 6.20, 0.20, 3.70),
          ("Y", 4.80, 4.90, 4.90, 7.65), ("Y", 4.10, 4.20, 5.00, 7.65), ("X", 3.70, 3.80, 0.20, 8.30),
          ("X", 4.90, 5.00, 0.20, 8.30), ("Y", 2.20, 2.30, 4.90, 7.65)],
}
# wall key -> (axis, fixed low face, thickness) for doors
WALL_T = {"N": ("Y", 0.00, 0.20), "S": ("Y", 14.20, 0.20), "E": ("X", 7.65, 0.20),
          "Y930": ("Y", 9.30, 0.10), "Y1250": ("Y", 12.50, 0.10), "Y990": ("Y", 9.90, 0.10),
          "Y1190": ("Y", 11.90, 0.10), "Y480": ("Y", 4.80, 0.10), "Y830": ("Y", 8.30, 0.10),
          "X570": ("X", 5.50, 0.10), "X260": ("X", 3.70, 0.10), "X490": ("X", 4.90, 0.10),
          "X370": ("X", 3.70, 0.10)}
CATPR = {"bath": 0, "bed": 1, "closet": 2, "office": 3, "living": 4,
         "utility": 5, "garage": 6, "stair": 7, "circ": 8, "outdoor": 9}
# dimension chains: (side, cut coords along axis) - exterior perimeter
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
# interior runs: (floor, axis, fixed, along0, along1, cuts, side sign for offset)
CHR = [
    ("1", "Y", 9.35, 0.20, 7.65, [0.20, 4.50, 5.40, 7.65], -1, "Y930"),
    ("1", "X", 5.55, 9.40, 14.20, [9.40, 9.50, 10.30, 11.00, 11.30, 12.10, 12.50, 12.90, 13.70, 14.20], -1, "X550"),
    ("2", "X", 1.25, 9.90, 14.20, [9.90, 14.20], +1, "X125"),   # R8 F1/F2: axis/fixed were swapped (phantom chains)
    ("2", "Y", 6.15, 0.20, 3.70, [0.20, 3.70], -1, "Y615"),   # bed3 north wall (UF)
    ("2", "Y", 2.25, 4.90, 7.65, [4.90, 7.65], -1, "Y225"),   # east-strip split (UF)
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

out = []
def add(s):
    out.append(s)

raw = open(SRC + r"\blender\work\hu_b_p1.py", "rb").read().decode("latin-1")
DOORS = []
for m in re.finditer(r'dict\(name="([^"]+)",\s*kind="([^"]+)",\s*wall="([^"]+)",\s*a=([0-9.]+),\s*b=([0-9.]+),\s*z0=([0-9.]+)', raw):
    DOORS.append(dict(name=m.group(1), kind=m.group(2), wall=m.group(3),
                      a=float(m.group(4)), b=float(m.group(5)), z0=float(m.group(6))))
for d in DOORS:
    ax, fx, t = WALL_T[d["wall"]]
    d["fixed"] = fx
WINS = [dict(wall=m.group(2), a0=float(m.group(3)), a1=float(m.group(4)),
             z0=float(m.group(5)), kind=m.group(7))
        for m in re.finditer(r'dict\(name="([^"]+)",\s*wall="([^"]+)",\s*a0=([0-9.]+),\s*a1=([0-9.]+),\s*z0=([0-9.]+),\s*z1=([0-9.]+),\s*kind="([^"]+)"', raw)]
# schedule IDs: D1 = garage sectional (elevations sheet), then p1 DOORS order
DID = dict((d["name"], "D%d" % (i + 2)) for i, d in enumerate(DOORS))
WID = dict((i, "W%d" % (i + 1)) for i in range(len(WINS)))

def px(x, y, ox, oy):
    return ox + x * S, oy + y * S

def _rows(spans, hw, gap=3.0):
    """greedy row assignment: each label goes to the first row that is clear
    of the labels already placed on it, so narrow segments never overlap."""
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

def chain(fl, side, cuts, ox, oy):
    """perimeter dim chain with per-segment 2dp labels, one per side.
    Labels that do not fit between their ticks stagger onto extra rows
    away from the plan (RUN-29: no overlapping labels)."""
    horiz = side in ("N", "S")
    segs = list(zip(cuts, cuts[1:]))
    if horiz:
        ybase = oy if side == "N" else oy + 14.40 * S
        sg = -1 if side == "N" else 1
        off = 40 if side == "S" else 26      # S clears the outward laundry swing
        ly = ybase + sg * off
        hw = [len("%.2f" % (b - a)) * 2.2 + 2 for (a, b) in segs]
        last, rows = [], []
        for (a, b), w in zip(segs, hw):
            c = (px(a, 0, ox, oy)[0] + px(b, 0, ox, oy)[0]) / 2
            r = 0
            while r < len(last) and c - w / 2 < last[r] + 2:
                r += 1
            if r == len(last):
                last.append(-1e9)
            rows.append(r)
            last[r] = c + w / 2
        for i, (a, b) in enumerate(segs):
            x0 = px(a, 0, ox, oy)[0]; x1 = px(b, 0, ox, oy)[0]
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>'
                % (x0, ly, x1, ly))
            add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#333"%s>%.2f</text>'
                % ((x0 + x1) / 2, ybase + sg * (off + 10 + rows[i] * 9), 8 if b - a >= 0.40 else 6.5,
                   "" if b - a >= 0.40 else ' transform="rotate(90 %s %s)"' % ((x0 + x1) / 2, ybase + sg * (off + 10 + rows[i] * 9)),
                   b - a))
            for c in (x0, x1):
                add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>'
                    % (c, ybase + sg * 14, c, ybase + sg * off))
    else:
        xbase = ox if side == "W" else ox + 7.85 * S
        sg = -1 if side == "W" else 1
        lx = xbase + sg * 26
        hw = [len("%.2f" % (b - a)) * 2.2 + 2 for (a, b) in segs]
        last, rows = [], []
        for (a, b), w in zip(segs, hw):
            c = (px(0, a, ox, oy)[1] + px(0, b, ox, oy)[1]) / 2
            r = 0
            while r < len(last) and c - w / 2 < last[r] + 2:
                r += 1
            if r == len(last):
                last.append(-1e9)
            rows.append(r)
            last[r] = c + w / 2
        for i, (a, b) in enumerate(segs):
            y0 = px(0, a, ox, oy)[1]; y1 = px(0, b, ox, oy)[1]
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>'
                % (lx, y0, lx, y1))
            add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#333"%s>%.2f</text>'
                % (xbase + sg * (36 + rows[i] * 9), (y0 + y1) / 2, 8 if b - a >= 0.40 else 6.5,
                   ' transform="rotate(-90 %s %s)"' % (xbase + sg * (36 + rows[i] * 9), (y0 + y1) / 2) if b - a >= 0.40 else "",
                   b - a))
            for c in (y0, y1):
                add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>'
                    % (xbase + sg * 14, c, xbase + sg * 26, c))

def rchain(fl, axis, fixed, a0, a1, cuts, sgn, ox, oy, key=""):
    """interior wall-run dim chain, offset to one side."""
    d = sgn * (52 if (axis == "X" and abs(fixed - 5.55) < 0.01 and fl == "1") else 14)
    for i in range(len(cuts) - 1):
        a, b = cuts[i], cuts[i + 1]
        if axis == "Y":
            x0, y0 = px(a, fixed, ox, oy); x1, y1 = px(b, fixed, ox, oy)
            ly = y0 + d
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9aa" stroke-width="0.4"/>' % (x0, ly, x1, ly))
            _lxm = (x0 + x1) / 2 + (43 if key == "Y615" else 0)   # R9 F5: clear of Closet-3 rotated ink
            _lxt = "" if b - a >= 0.40 else ' transform="rotate(90 %s %s)"' % (_lxm, ly + sgn * 10)
            add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="none" stroke="#ffffff" stroke-width="2.6"%s>%.2f</text>'
                % (_lxm, ly + sgn * 10, 7 if b - a >= 0.40 else 5.5, _lxt, b - a))
            add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#667"%s>%.2f</text>'
                % (_lxm, ly + sgn * 10, 7 if b - a >= 0.40 else 5.5, _lxt, b - a))
        else:
            x0, y0 = px(fixed, a, ox, oy); x1, y1 = px(fixed, b, ox, oy)
            lx = x0 + d
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9aa" stroke-width="0.4"/>' % (lx, y0, lx, y1))
            _lxt = ' transform="rotate(-90 %s %s)"' % (lx + sgn * 10, (y0 + y1) / 2) if b - a >= 0.40 else ""
            add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="none" stroke="#ffffff" stroke-width="2.6"%s>%.2f</text>'
                % (lx + sgn * 10, (y0 + y1) / 2, 7 if b - a >= 0.40 else 5.5, _lxt, b - a))
            add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#667"%s>%.2f</text>'
                % (lx + sgn * 10, (y0 + y1) / 2, 7 if b - a >= 0.40 else 5.5, _lxt, b - a))
    for i, c in enumerate(cuts):
        if axis == "Y":
            x, y = px(c, fixed, ox, oy)
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9aa" stroke-width="0.4"/>' % (x, y + d - 3, x, y + d + 3))
        else:
            x, y = px(fixed, c, ox, oy)
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9aa" stroke-width="0.4"/>' % (x + d - 3, y, x + d + 3, y))

def panel(fl, ox, oy, title):
    add('<text x="%s" y="%s" font-size="15" font-weight="bold" fill="#222">%s</text>' % (ox, oy - 58, title))
    if fl == "1":
        add('<rect x="%s" y="%s" width="%s" height="%s" fill="#eef3ea" stroke="#9aa892" stroke-width="1"/>'
            % (px(7.85, 0, ox, oy)[0], oy, (9.20 - 7.85) * S, 14.40 * S))
        add('<rect x="%s" y="%s" width="%s" height="%s" fill="#e8f0e4" stroke="#9aa892" stroke-width="1"/>'
            % (px(0, 14.40, ox, oy)[0], px(0, 14.40, ox, oy)[1], 9.20 * S, 4.00 * S))
    # poché bands
    for a, f0, f1, s0, s1 in BANDS[fl]:
        if a == "Y":
            x0, y0 = px(s0, f0, ox, oy); x1, y1 = px(s1, f1, ox, oy)
        else:
            x0, y0 = px(f0, s0, ox, oy); x1, y1 = px(f1, s1, ox, oy)
        add('<rect x="%s" y="%s" width="%s" height="%s" fill="#3a3a3a"/>' % (x0, y0, x1 - x0, y1 - y0))
    doors = [d for d in DOORS if (d["z0"] == 0.0) == (fl == "1")]
    for d in doors:                                   # cut opening in poché
        ax, fx, t = WALL_T[d["wall"]]
        if ax == "Y":
            x0, y0 = px(d["a"], fx - 0.02, ox, oy); x1, y1 = px(d["b"], fx + t + 0.02, ox, oy)
        else:
            x0, y0 = px(fx - 0.02, d["a"], ox, oy); x1, y1 = px(fx + t + 0.02, d["b"], ox, oy)
        add('<rect x="%s" y="%s" width="%s" height="%s" fill="#f6f4ef"/>' % (x0, y0, x1 - x0, y1 - y0))
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3a3a3a" stroke-width="2"/>'
            % (x0, y0, x1, y0))                       # keep jambs visible at both ends
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3a3a3a" stroke-width="2"/>'
            % (x0, y1, x1, y1))
    # windows + garage door: cut opening in poché + plan symbol
    wops = [(w["wall"], w["a0"], w["a1"], w["kind"]) for w in WINS
            if (w["z0"] >= 3.0) == (fl == "2")]
    if fl == "1":
        wops.append(("N", 0.85, 6.60, "sec"))
    for wk, a, b, kind in wops:
        ax, fx, t = WALL_T[wk]
        yc = fx + t / 2
        if ax == "Y":
            x0, y0 = px(a, fx - 0.02, ox, oy); x1, y1 = px(b, fx + t + 0.02, ox, oy)
        else:
            x0, y0 = px(fx - 0.02, a, ox, oy); x1, y1 = px(fx + t + 0.02, b, ox, oy)
        add('<rect x="%s" y="%s" width="%s" height="%s" fill="#f6f4ef"/>' % (x0, y0, x1 - x0, y1 - y0))
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3a3a3a" stroke-width="2"/>' % (x0, y0, x1, y0))
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3a3a3a" stroke-width="2"/>' % (x0, y1, x1, y1))
        if kind == "slider":
            # two leaves on offset tracks = leaf outlines, unmistakably a slider
            mid = (a + b) / 2
            def orect(p, q):
                x0, y0 = p; x1, y1 = q
                add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#3a3a3a" stroke-width="0.9"/>'
                    % (min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0)))
            if ax == "Y":
                orect(px(a, yc - 0.07, ox, oy), px(mid, yc - 0.02, ox, oy))
                orect(px(mid, yc + 0.02, ox, oy), px(b, yc + 0.07, ox, oy))
            else:
                orect(px(yc - 0.07, a, ox, oy), px(yc - 0.02, mid, ox, oy))
                orect(px(yc + 0.02, mid, ox, oy), px(yc + 0.07, b, ox, oy))
        elif kind == "sec":
            if ax == "Y":
                add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3a3a3a" stroke-width="0.9" stroke-dasharray="4 2"/>'
                    % (px(a, yc, ox, oy) + px(b, yc, ox, oy)))
            else:
                add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3a3a3a" stroke-width="0.9" stroke-dasharray="4 2"/>'
                    % (px(yc, a, ox, oy) + px(yc, b, ox, oy)))
        else:
            for off in (-0.025, 0.025):
                if ax == "Y":
                    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3a3a3a" stroke-width="0.7"/>'
                        % (px(a, yc + off, ox, oy) + px(b, yc + off, ox, oy)))
                else:
                    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3a3a3a" stroke-width="0.7"/>'
                        % (px(yc + off, a, ox, oy) + px(yc + off, b, ox, oy)))
    if fl == "1":   # GF stair treads BEFORE labels so the halo knock-out paints over them
        for i in range(1, 15):
            y = 12.90 - 0.25 * i
            x0, yy = px(0.20, y, ox, oy); x1, _ = px(1.40, y, ox, oy)
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#8d6e63" stroke-width="1"/>' % (x0, yy, x1, yy))
        ux, uy = px(1.52, 11.40, ox, oy)
        add('<text x="%s" y="%s" font-size="8" fill="#33691e">UP</text>' % (ux, uy))
    # room labels: usable dims
    for r in rooms:
        if r["floor"] != fl:
            continue
        x0, y0, x1, y1 = r["rect_m"]
        # label nudge (m, plan x): keeps wide labels clear of interior chain zones, stays inside rect
        cx, cy = px((x0 + x1) / 2 + NUDGE.get(r["name"], 0.0), (y0 + y1) / 2, ox, oy)
        narrow = min(x1 - x0, y1 - y0) < 1.6
        rot = narrow and max(x1 - x0, y1 - y0) > 3.0   # long narrow rooms: label along the room
        fs = 6.0 if rot else (5.0 if narrow else (8.5 if (x1 - x0) >= 1.6 else 6.0))
        dfs = 6.0 if rot else (4.5 if narrow else 6.5)
        rt = ' transform="rotate(-90 %s %s)"' % (cx, cy) if rot else ""
        if r["name"].startswith("Stair"):   # footprint boundary + halo over tread hatch
            q0, q1 = px(x0, y0, ox, oy)
            q2, q3 = px(x1, y1, ox, oy)
            add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#8d6e63" stroke-width="1"/>'
                % (q0, q1, q2 - q0, q3 - q1))
        add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="none" stroke="#ffffff" stroke-width="2.6"%s>%s</text>'
            % (cx, cy - 6, fs, rt, r["name"]))
        add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#333"%s>%s</text>'
            % (cx, cy - 6, fs, rt, r["name"]))
        add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="none" stroke="#ffffff" stroke-width="2.6"%s>%.2f x %.2f m usable</text>'
            % (cx, cy + 4, dfs, rt, x1 - x0, y1 - y0))
        add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#0a6e6e"%s>%.2f x %.2f m usable</text>'
            % (cx, cy + 4, dfs, rt, x1 - x0, y1 - y0))
    for d in doors:
        swing(d, ox, oy)
    def tag(tx, ty, tid):
        qx, qy = px(tx, ty, ox, oy)
        add('<circle cx="%s" cy="%s" r="6" fill="#ffffff" stroke="#c62828" stroke-width="1"/>' % (qx, qy))
        add('<text x="%s" y="%s" font-size="6" text-anchor="middle" fill="#c62828">%s</text>' % (qx, qy + 2, tid))
    if fl == "1":
        tag(3.725, 0.10, "D1")
    for d in doors:
        ax, fx, t = WALL_T[d["wall"]]
        c = fx + t / 2
        m = (d["a"] + d["b"]) / 2 if d["kind"] != "slide" else d["b"] + 0.25   # tag clear of slider leaves
        tag(m, c, DID[d["name"]]) if ax == "Y" else tag(c, m, DID[d["name"]])
    for i, w in enumerate(WINS):
        if (w["z0"] >= 3.0) != (fl == "2"):
            continue
        c = {"N": 0.10, "S": 14.30, "E": 7.75}[w["wall"]]
        m = (w["a0"] + w["a1"]) / 2
        if w["wall"] in ("N", "S"):
            tag(m, c, WID[i])
        else:
            tag(c, m, WID[i])
    if fl != "1":
        x0, y0 = px(0.20, 9.40, ox, oy); x1, y1 = px(1.20, 12.90, ox, oy)
        add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#999" stroke-width="1" stroke-dasharray="4 3"/>'
            % (x0, y0, x1 - x0, y1 - y0))
        vx, vy = px(0.70, 11.10, ox, oy)
        add('<text x="%s" y="%s" font-size="7" text-anchor="middle" fill="#888">void</text>' % (vx, vy))
    for side in ("N", "S", "W", "E"):
        chain(fl, side, CH[(fl, side)], ox, oy)
    # overall exterior dims below the south chain
    yb = oy + 18.40 * S
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="1"/>' % (ox, yb + 64, ox + 7.85 * S, yb + 64))
    add('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#111">%.2f built</text>' % (ox + 7.85 * S / 2, yb + 60, 7.85))
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="1"/>' % (ox, yb + 82, ox + 9.20 * S, yb + 82))
    add('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#111">%.2f plot</text>' % (ox + 9.20 * S / 2, yb + 78, 9.20))
    for _ex in (ox, ox + 7.85 * S):   # end ticks, hero-A overall-rule convention
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="1"/>' % (_ex, yb + 60, _ex, yb + 68))
    for _ex in (ox, ox + 9.20 * S):
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="1"/>' % (_ex, yb + 78, _ex, yb + 86))
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="1"/>' % (ox - 62, oy, ox - 62, yb))
    for _ey in (oy, yb):   # end ticks on the vertical plot rule (R10 F3)
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="1"/>' % (ox - 66, _ey, ox - 58, _ey))
    add('<text x="%s" y="%s" font-size="9" fill="#111" transform="rotate(-90 %s %s)">%.2f plot</text>'
        % (ox - 66, (oy + yb) / 2, ox - 66, (oy + yb) / 2, 18.40))
    _n = {f: 4 + len([r for r in CHR if r[0] == f]) for f in ("1", "2")}
    lx, ly = ox, yb + 96 + ((_n["2"] - _n["1"]) * 4.5 if fl == "1" else 0)   # centre GF block on UF extent (R11 v3)
    add('<text x="%s" y="%s" font-size="8" fill="#111">segment schedule - per-segment dims (m) along each run:</text>' % (lx, ly))
    i = 0
    for side in ("N", "S", "W", "E"):
        c = CH[(fl, side)]
        add('<text x="%s" y="%s" font-size="8" fill="#333">%s: %s</text>'
            % (lx, ly + 12 + 9 * i, side,
               " | ".join("%.2f" % (c[k + 1] - c[k]) for k in range(len(c) - 1))))
        i += 1
    for r in CHR:
        if r[0] != fl:
            continue
        nm = r[7] if len(r) > 7 else "%s%.2f" % (r[1], r[2])
        add('<text x="%s" y="%s" font-size="8" fill="#333">%s: %s</text>'
            % (lx, ly + 12 + 9 * i, nm,
               " | ".join("%.2f" % (r[5][k + 1] - r[5][k]) for k in range(len(r[5]) - 1))))
        i += 1
    for c in [c for c in CHR if c[0] == fl]:
        rchain(fl, c[1], c[2], c[3], c[4], c[5], c[6], ox, oy, c[7])

def swing(d, ox, oy):
    ax, fx, t = WALL_T[d["wall"]]
    c = fx + t / 2
    a, b, w = d["a"], d["b"], d["b"] - d["a"]
    fl = "1" if d["z0"] == 0.0 else "2"
    sides = []
    for r in rooms:
        if r["floor"] != fl:
            continue
        x0, y0, x1, y1 = r["rect_m"]
        if ax == "Y":
            if abs(y1 - c) < 0.12 and min(b, x1) - max(a, x0) > 0.15:
                sides.append((-1, r))
            if abs(y0 - c) < 0.12 and min(b, x1) - max(a, x0) > 0.15:
                sides.append((1, r))
        else:
            if abs(x1 - c) < 0.12 and min(b, y1) - max(a, y0) > 0.15:
                sides.append((-1, r))
            if abs(x0 - c) < 0.12 and min(b, y1) - max(a, y0) > 0.15:
                sides.append((1, r))
    if d["kind"] == "ext":
        outward = [s for s in sides if s[1]["category"] == "outdoor"]
        if outward:
            sgn = outward[0][0]
        else:
            sides.sort(key=lambda s: (CATPR.get(s[1]["category"], 8), -s[1]["net_m2"]))
            sgn = sides[0][0] if sides else 1
    else:
        sides.sort(key=lambda s: (CATPR.get(s[1]["category"], 8), -s[1]["net_m2"]))
        sgn = sides[0][0] if sides else 1
    face = c + sgn * t / 2
    if d["kind"] == "slide":
        # two leaves on offset tracks (parity with window slider symbol): unmistakable
        pw = w * 0.46
        o1, o2 = c - 0.025, c + 0.025
        if ax == "Y":
            for off in (o1, o2):
                p0, p1 = px(a, off, ox, oy), px(b, off, ox, oy)
                add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#c62828" stroke-width="0.7"/>'
                    % (p0[0], p0[1], p1[0], p1[1]))
            for la, lb, off in ((a, a + pw, o1), (b - pw, b, o2)):
                p0, p1 = px(la, off - 0.02, ox, oy), px(lb, off + 0.02, ox, oy)
                add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#c62828" stroke-width="1.1"/>'
                    % (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]))
        else:
            for off in (o1, o2):
                p0, p1 = px(off, a, ox, oy), px(off, b, ox, oy)
                add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#c62828" stroke-width="0.7"/>'
                    % (p0[0], p0[1], p1[0], p1[1]))
            for la, lb, off in ((a, a + pw, o1), (b - pw, b, o2)):
                p0, p1 = px(off - 0.02, la, ox, oy), px(off + 0.02, lb, ox, oy)
                add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#c62828" stroke-width="1.1"/>'
                    % (p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]))
        return
    pts = []
    for i in range(17):
        phi = math.radians(90.0 * i / 16.0)
        if ax == "Y":
            pts.append(px(a + w * math.cos(phi), face + sgn * w * math.sin(phi), ox, oy))
        else:
            pts.append(px(face + sgn * w * math.sin(phi), a + w * math.cos(phi), ox, oy))
    poly = " ".join("%s,%s" % p for p in pts)
    hx, hy = px(a, face, ox, oy) if ax == "Y" else px(face, a, ox, oy)
    tipx, tipy = pts[-1]
    add('<polyline points="%s" fill="none" stroke="#c62828" stroke-width="1.1"/>' % poly)
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#c62828" stroke-width="2"/>' % (hx, hy, tipx, tipy))
    add('<circle cx="%s" cy="%s" r="1.6" fill="#c62828"/>' % (hx, hy))

gO = (ML, MT)
uO = (ML + 9.20 * S + 90, MT)
add('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica,Arial,sans-serif">'
    % (int(uO[0] + 9.20 * S + MR), int(MT + 18.40 * S + MB)))
out.insert(1, '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>'
            % (int(uO[0] + 9.20 * S + MR), int(MT + 18.40 * S + MB)))
add('<text x="%s" y="12" font-size="13" font-weight="bold" fill="#111">HERO B BLUEPRINT - north up - per-segment dims 2 dp - '
    'usable clear dims per room - walls solid (ext 0.20 / partitions 0.10)</text>' % ML)
panel("1", gO[0], gO[1], "GROUND FLOOR")
panel("2", uO[0], uO[1], "UPPER FLOOR")
# north arrows: outside top-right of every panel (hero A rule, one convention per sheet)
_ux, _uy = gO[0] + 8.60 * S, gO[1] - 34   # GF arrow outside top-right, same rule as UF/hero A
add('<path d="M %s %s l -5 12 l 5 -4 l 5 4 z" fill="#222"/>' % (_ux, _uy))
add('<text x="%s" y="%s" font-size="10" text-anchor="middle" fill="#222">N</text>' % (_ux, _uy - 14))
_ux, _uy = uO[0] + 8.60 * S, uO[1] - 34   # north arrow on UF panel too
add('<path d="M %s %s l -5 12 l 5 -4 l 5 4 z" fill="#222"/>' % (_ux, _uy))
add('<text x="%s" y="%s" font-size="10" text-anchor="middle" fill="#222">N</text>' % (_ux, _uy - 14))
add('<text x="%s" y="%s" font-size="10" fill="#333">wall thickness: exterior 0.20 m | partitions 0.10 m | '
    'party wall W 0.20 m (no openings) | doors: red leaf + swing arc at opening</text>'
    % (ML, int(MT + 18.40 * S + MB - 12)))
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
open(SRC + r"\blueprints\opt_B\hero_b_blueprint.svg", "w").write("\n".join(_out))
print("BLUEPRINT_OK doors=%d" % len(DOORS))