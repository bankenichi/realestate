# hu_a_blueprint.py : HERO A plan sheet in the HERO-B blueprint language.
# Data: hu_a_geo.json (measured bbox dump of hu_a.blend) + hero_a_room_schedule.json.
# ASCII only. Output: blueprints/opt_A/hero_a_blueprint.svg
import json, os

W = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(W, "..", ".."))
GEO = json.load(open(os.path.join(W, "hu_a_geo.json")))
SCH = json.load(open(os.path.join(ROOT, "blueprints", "opt_A", "hero_a_room_schedule.json")))

S = 110.0                      # px per meter
ML, MT, MR, MB = 100.0, 70.0, 100.0, 250.0
X0W, Y0W = -2.30, 10.75        # world top-left of drawing window (R18: west landing margin)
def X(wx): return ML + (wx - X0W) * S
def Y(wy): return MT + (Y0W - wy) * S
SW = ML + (12.7 - X0W) * S + MR
SH = MT + (Y0W + 3.7) * S + MB

out = []
def add(s): out.append(s)
def rect(x0, y0, x1, y1, fill, stroke="#3a3a3a", sw=0.8):
    add('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="%s" stroke-width="%s"/>'
        % (X(x0), Y(y1), (x1 - x0) * S, (y1 - y0) * S, fill, stroke, sw))
def line(x0, y0, x1, y1, stroke="#444", w=0.7):
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>'
        % (X(x0), Y(y0), X(x1), Y(y1), stroke, w))
def txt(wx, wy, s, size=8, fill="#333", anchor="middle", rot=None):
    t = '<text x="%s" y="%s" font-size="%s" text-anchor="%s" fill="%s"' % (X(wx), Y(wy), size, anchor, fill)
    if rot is not None:
        t += ' transform="rotate(%s %s %s)"' % (rot, X(wx), Y(wy))
    add(t + '>%s</text>' % s)

add('<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s">' % (SW, SH, SW, SH))
add('<rect width="%s" height="%s" fill="#ffffff"/>' % (SW, SH))
add('<text x="%s" y="%s" font-size="15" font-weight="bold" fill="#222">HERO A - OPTION A APARTMENT - PLAN  (total private %.1f m2 = %.1f interior net + %.1f terrace)</text>'
    % (ML, MT - 28, SCH["total_private_reported_m2"], SCH["net_reported_m2"], SCH["terrace_reported_m2"]))
add('<text x="%s" y="%s" font-size="9" fill="#666" text-anchor="start">party walls: NORTH + EAST abut block 1 building mass (no openings)  |  SOUTH = terrace facade  |  WEST = entry gable</text>'
    % (ML, MT - 13))

# ---------------- context: terrace, landing ----------------
rect(-0.3, -3.4, 12.5, -0.2, "#eef4e6", "#8aa87a", 0.8)
txt(6.1, -1.7, "Terrace", 10, "#222")
txt(6.1, -2.1, "12.20 x 3.20 m usable", 8, "#00796B")
rect(-1.70, 4.10, -0.20, 5.60, "none", "#b9b4a8", 0.6)   # entry landing (west margin, R18 entry on west face)
rect(-2.15, 4.40, -1.70, 5.30, "none", "#b9b4a8", 0.6)   # entry step
txt(-0.95, 5.85, "entry landing + step", 7, "#777")

# ---------------- rooms ----------------
TINT = {"Interior Oak Floor": "#fbf7ef", "Terrazzo Deck": "#eef3f4"}
for r in SCH["rooms"]:
    rect(r["x"], r["y"], r["x"] + r["w"], r["y"] + r["d"], TINT[r["material"]], "#ffffff", 0.4)
for r in SCH["rooms"]:
    cx = r["x"] + r["w"] / 2.0
    cy = r["y"] + r["d"] / 2.0
    big = r["w"] >= 1.6 and r["d"] >= 1.4
    txt(cx, cy, r["name"], 9 if big else 6.5, "#222")
    txt(cx, cy - 0.32 if big else cy - 0.24, "%.2f x %.2f m usable" % (r["w"], r["d"]),
        8 if big else 5.5, "#00796B")

# ---------------- walls (poché) ----------------
WALLS = [GEO[k][:6] for k in ("HUA_WALL_EXT_NORTH", "HUA_WALL_EXT_SOUTH",
                             "HUA_WALL_EXT_WEST", "HUA_WALL_EXT_EAST")]
WALLS += [v[:6] for k, v in sorted(GEO.items()) if k.startswith("HUA_PARTITION_")]
for b in WALLS:
    rect(b[0], b[1], b[3], b[4], "#3a3a3a", "#3a3a3a", 0.4)

# ---------------- openings ----------------
# (tag, kind, wall-band axis 'x'/'y', a0, a1, t0, t1, hinge, opens, z0, z1)
OP = []
def jamb_span(name):
    k = name if name.startswith("HUA_") else "HUA_" + name
    a = GEO[k + "_JAMB_A"]; b = GEO[k + "_JAMB_B"]
    return a, b
DOOR = [  # name, ax, hinge, opens  (spans measured from jambs below)
    ("D1_ENTRY", "y", "S", "E"),   # R18: west face, opens east onto corridor
    ("D3_LIVCOR", "x", None, None), ("D4_KITCOR", "x", None, None),
    ("D5_LNDCOR", "x", "E", "S"), ("D6_BED2COR", "x", "W", "N"),
    ("D7_BED3COR", "x", "E", "N"), ("D8_BATH2COR", "x", "E", "N"),
    ("D9_MSTCOR", "y", "S", "E"), ("D10_MSTWIC", "x", "W", "N"),
    ("D11_MSTMB", "x", "E", "N")]  # D2 retired with the foyer (R18)
for nm, ax, hg, op in DOOR:
    ja, jb = jamb_span(nm)
    if ax == "x":
        a0, a1 = ja[0], jb[3]; t0, t1 = ja[1], jb[4]
        band = (4.2, 4.3) if nm in ("D3_LIVCOR", "D4_KITCOR", "D5_LNDCOR") else (5.6, 5.7)
    else:
        a0, a1 = ja[1], jb[4]; t0, t1 = ja[0], jb[3]
        band = {"D1_ENTRY": (-0.2, 0.0), "D9_MSTCOR": (8.4, 8.5)}[nm]
    OP.append(dict(tag=nm.split("_")[0], kind="cased" if hg is None else "door",
                   ax=ax, a0=a0, a1=a1, t0=band[0], t1=band[1], hg=hg, op=op, z0=0.0, z1=2.10))
# Windows: W1-W5 (north) and W10-W11 (east) removed - those walls abut the block 1
# building mass and are party walls. Only W6/W7 (south terrace facade) and W8 (west
# entry gable) remain as exterior windows. W9 retired (R18): west span carries D1.
for i in (6, 7, 8):
    nm = [k for k in GEO if k.startswith("HUA_W%d_" % i)][0].split("_FRM_")[0]
    fb = GEO[nm + "_FRM_B"]
    ft = GEO.get(nm + "_FRM_T")
    head = ft[5] if ft else 2.40
    ax = "y" if fb[1] < fb[4] and fb[3] - fb[0] < 0.01 else "x"
    # west/east windows (W8, W10, W11) run along y; north/south along x
    if i in (8, 10, 11):
        ax = "y"
    if ax == "y":
        a0, a1 = fb[1], fb[4]; t0, t1 = fb[0], fb[3]
        band = (-0.2, 0.0) if i == 8 else (12.2, 12.4)
    else:
        a0, a1 = fb[0], fb[3]; t0, t1 = fb[1], fb[4]
        band = (8.6, 8.8) if i in (1, 2, 3, 4, 5) else (-0.2, 0.0)
    OP.append(dict(tag="W%d" % i, kind="win", ax=ax, a0=a0, a1=a1, t0=band[0], t1=band[1],
                   hg=None, op=None, z0=fb[2], z1=head, mul=("HUA_%s_MUL" % nm) in GEO))
for nm, tag in (("HUA_S1_LIV", "S1"), ("HUA_S2_MST", "S2")):
    ja, jb = jamb_span(nm)
    OP.append(dict(tag=tag, kind="slide", ax="x", a0=ja[0], a1=jb[3], t0=-0.2, t1=0.0,
                   hg=None, op=None, z0=0.0, z1=2.40))
SIDE = {"D1_ENTRY": "W", "D3_LIVCOR": None, "D4_KITCOR": None,
        "D5_LNDCOR": None, "D6_BED2COR": None, "D7_BED3COR": None, "D8_BATH2COR": None,
        "D9_MSTCOR": None, "D10_MSTWIC": None, "D11_MSTMB": None}
WINSIDE = {6: "S", 7: "S", 8: "W"}

for o in OP:
    if o["ax"] == "x":
        rect(o["a0"], o["t0"] - 0.01, o["a1"], o["t1"] + 0.01, "#ffffff", "#ffffff", 0)
        ym = (o["t0"] + o["t1"]) / 2.0
        if o["kind"] == "door":
            hgpt = o["a0"] if o["hg"] == "W" else o["a1"]
            d = 1 if o["op"] == "N" else -1
            wx = (o["a1"] - o["a0"])
            hy = ym + d * 0.0
            line(hgpt, ym, hgpt, ym + d * wx, "#c62828", 1.2)
            tipx, tipy = hgpt, ym + d * wx
            endx = o["a1"] if o["hg"] == "W" else o["a0"]
            sw = 1 if (o["hg"] == "W" and o["op"] == "N") or (o["hg"] == "E" and o["op"] == "S") else 0
            add('<path d="M %s %s A %s %s 0 0 %d %s %s" fill="none" stroke="#c62828" stroke-width="0.9"/>'
                % (X(tipx), Y(tipy), wx * S, wx * S, sw, X(endx), Y(ym)))
            add('<circle cx="%s" cy="%s" r="1.6" fill="#c62828"/>' % (X(hgpt), Y(ym)))
        else:  # cased: jamb ticks only
            line(o["a0"], o["t0"], o["a0"], o["t1"], "#3a3a3a", 1.0)
            line(o["a1"], o["t0"], o["a1"], o["t1"], "#3a3a3a", 1.0)
    else:
        rect(o["t0"] - 0.01, o["a0"], o["t1"] + 0.01, o["a1"], "#ffffff", "#ffffff", 0)
        xm = (o["t0"] + o["t1"]) / 2.0
        if o["kind"] == "door":
            hgpt = o["a0"] if o["hg"] == "S" else o["a1"]
            d = 1 if o["op"] == "E" else -1
            wx = (o["a1"] - o["a0"])
            line(xm, hgpt, xm + d * wx, hgpt, "#c62828", 1.2)
            tipx, tipy = xm + d * wx, hgpt
            endx = o["a1"] if o["hg"] == "S" else o["a0"]
            sw = 1 if (o["hg"] == "S" and o["op"] == "E") or (o["hg"] == "N" and o["op"] == "W") else 0
            add('<path d="M %s %s A %s %s 0 0 %d %s %s" fill="none" stroke="#c62828" stroke-width="0.9"/>'
                % (X(tipx), Y(tipy), wx * S, wx * S, sw, X(xm), Y(endx)))
            add('<circle cx="%s" cy="%s" r="1.6" fill="#c62828"/>' % (X(xm), Y(hgpt)))
        else:
            line(o["t0"], o["a0"], o["t1"], o["a0"], "#3a3a3a", 1.0)
            line(o["t0"], o["a1"], o["t1"], o["a1"], "#3a3a3a", 1.0)
    if o["kind"] == "win":
        ym = (o["t0"] + o["t1"]) / 2.0
        if o["ax"] == "x":
            line(o["a0"], ym - 0.02, o["a1"], ym - 0.02, "#333", 0.8)
            line(o["a0"], ym + 0.02, o["a1"], ym + 0.02, "#333", 0.8)
            if o.get("mul"):
                line((o["a0"] + o["a1"]) / 2, o["t0"], (o["a0"] + o["a1"]) / 2, o["t1"], "#333", 0.8)
        else:
            line(xm if False else (o["t0"] + o["t1"]) / 2 - 0.02, o["a0"], (o["t0"] + o["t1"]) / 2 - 0.02, o["a1"], "#333", 0.8)
            line((o["t0"] + o["t1"]) / 2 + 0.02, o["a0"], (o["t0"] + o["t1"]) / 2 + 0.02, o["a1"], "#333", 0.8)
            if o.get("mul"):
                line(o["t0"], (o["a0"] + o["a1"]) / 2, o["t1"], (o["a0"] + o["a1"]) / 2, "#333", 0.8)
    if o["kind"] == "slide":
        for tag2, (la, lb), (ya, yb) in (("A", (o["a0"] + 0.065, o["a0"] + 0.065 + (o["a1"] - o["a0"]) / 2 - 0.03), (-0.165, -0.115)),
                                         ("B", (o["a1"] - 0.065 - ((o["a1"] - o["a0"]) / 2 - 0.03), o["a1"] - 0.065), (-0.095, -0.045))):
            add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#333" stroke-width="0.8"/>'
                % (X(la), Y(yb), (lb - la) * S, (yb - ya) * S))
    # tag
    if o["ax"] == "x":
        tx, ty = (o["a0"] + o["a1"]) / 2, (o["t0"] + o["t1"]) / 2
    else:
        tx, ty = (o["t0"] + o["t1"]) / 2, (o["a0"] + o["a1"]) / 2
    add('<circle cx="%s" cy="%s" r="6" fill="#ffffff" stroke="#c62828" stroke-width="1"/>' % (X(tx), Y(ty)))
    add('<text x="%s" y="%s" font-size="6" text-anchor="middle" fill="#c62828">%s</text>' % (X(tx), Y(ty) + 2, o["tag"]))

# ---------------- dimension chains ----------------
def cuts_side(side):
    cuts = set()
    if side in ("N", "S"):
        y0, y1 = (8.6, 8.8) if side == "N" else (-0.2, 0.0)
        cuts.update((-0.2, 12.4))
        for b in WALLS[4:]:
            if b[4] >= y0 - 1e-6 and b[1] <= y1 + 1e-6:
                cuts.update((round(b[0], 4), round(b[3], 4)))
        for o in OP:
            sd = {"W1": "N", "W2": "N", "W3": "N", "W4": "N", "W5": "N",
                  "S1": "S", "W6": "S", "W7": "S", "S2": "S"}.get(o["tag"])
            if sd == side and o["ax"] == "x":
                cuts.update((round(o["a0"], 4), round(o["a1"], 4)))
    else:
        x0, x1 = (-0.2, 0.0) if side == "W" else (12.2, 12.4)
        cuts.update((-0.2, 8.8))
        for b in WALLS[4:]:
            if b[3] >= x0 - 1e-6 and b[0] <= x1 + 1e-6:
                cuts.update((round(b[1], 4), round(b[4], 4)))
        for o in OP:
            if o["tag"].startswith("W") and o["tag"][1:].isdigit():
                sd = {8: "W", 10: "E", 11: "E"}.get(int(o["tag"][1:]))
            elif o["tag"] == "D1":
                sd = "W"      # R18: entry door on the west face
            else:
                sd = None
            if sd == side and o["ax"] == "y":
                cuts.update((round(o["a0"], 4), round(o["a1"], 4)))
    return sorted(cuts)

# labels/schedule use cuts rounded to 2 dp (telescoping sum closes on overall dim)
CH = {s: sorted(set(round(c, 2) for c in cuts_side(s))) for s in ("N", "S", "W", "E")}
BAND = sorted(set([round(b[0], 2) for b in WALLS[4:] if b[1] <= 4.25 <= b[4]] +
                  [round(b[3], 2) for b in WALLS[4:] if b[1] <= 4.25 <= b[4]] +
                  [round(o["a0"], 2) for o in OP if o["ax"] == "x" and abs(o["t0"] - 4.2) < 1e-6] +
                  [round(o["a1"], 2) for o in OP if o["ax"] == "x" and abs(o["t0"] - 4.2) < 1e-6]))

def chain(side, cuts):
    horiz = side in ("N", "S")
    if horiz:
        ybase = Y(8.8) if side == "N" else Y(-0.2)
        sg = -1 if side == "N" else 1
        ly = ybase + sg * 26
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (X(cuts[0]), ly, X(cuts[-1]), ly))
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 1e-6:
                continue
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (X(a), ybase + sg * 14, X(a), ly))
            add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#333"%s>%.2f</text>'
                % ((X(a) + X(b)) / 2, ybase + sg * 36 + 3, 8 if b - a >= 0.40 else 6.5,
                   "" if b - a >= 0.40 else ' transform="rotate(90 %s %s)"' % ((X(a) + X(b)) / 2, ybase + sg * 36 + 3),
                   b - a))
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (X(cuts[-1]), ybase + sg * 14, X(cuts[-1]), ly))   # end tick (R10 F1)
    else:
        xbase = X(-0.2) if side == "W" else X(12.4)
        sg = -1 if side == "W" else 1
        lx = xbase + sg * 26
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (lx, Y(cuts[-1]), lx, Y(cuts[0])))
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 1e-6:
                continue
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (xbase + sg * 14, Y(a), lx, Y(a)))
            add('<text x="%s" y="%s" font-size="%s" text-anchor="middle" fill="#333"%s>%.2f</text>'
                % (xbase + sg * 36, (Y(a) + Y(b)) / 2, 8 if b - a >= 0.40 else 6.5,
                   ' transform="rotate(-90 %s %s)"' % (xbase + sg * 36, (Y(a) + Y(b)) / 2) if b - a >= 0.40 else "",
                   b - a))
        add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (xbase + sg * 14, Y(cuts[-1]), lx, Y(cuts[-1])))   # end tick (R10 F1)

for s in ("N", "S", "W", "E"):
    chain(s, CH[s])
# interior chain along BAND_S (y 4.20..4.30), labels below into living
yb = Y(4.2)
_brk = sorted([(o["a0"] - 0.06, o["a1"] + 0.06) for o in OP
               if o["ax"] == "x" and abs(o["t0"] - 4.2) < 1e-6 and o["kind"] in ("door", "slide")])
_seg, _cur = [], yb and BAND[0]
for _b0, _b1 in _brk:
    if _b0 > _cur:
        _seg.append((_cur, _b0))
    _cur = max(_cur, _b1)
if _cur < BAND[-1]:
    _seg.append((_cur, BAND[-1]))
for _a, _b in _seg:
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9aa" stroke-width="0.5"/>' % (X(_a), yb + 26, X(_b), yb + 26))
for a, b in zip(BAND, BAND[1:]):
    if b - a < 1e-6:
        continue
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9aa" stroke-width="0.5"/>' % (X(a), yb + 14, X(a), yb + 26))
    if b - a >= 0.12:
        add('<text x="%s" y="%s" font-size="7" text-anchor="middle" stroke="#ffffff" stroke-width="2.4">%s</text>'
            % ((X(a) + X(b)) / 2, yb + 38, "%.2f" % (b - a)))
        add('<text x="%s" y="%s" font-size="7" text-anchor="middle" fill="#667">%.2f</text>' % ((X(a) + X(b)) / 2, yb + 38, b - a))
add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9aa" stroke-width="0.5"/>' % (X(BAND[-1]), yb + 14, X(BAND[-1]), yb + 26))

# overall dims
add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (X(-0.2), Y(8.8) - 60, X(12.4), Y(8.8) - 60))
for c in (-0.2, 12.4):
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (X(c), Y(8.8) - 56, X(c), Y(8.8) - 64))
add('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#333">12.60</text>' % ((X(-0.2) + X(12.4)) / 2, Y(8.8) - 66))
add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (X(-0.2) - 60, Y(-0.2), X(-0.2) - 60, Y(8.8)))
for c in (-0.2, 8.8):
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#444" stroke-width="0.7"/>' % (X(-0.2) - 56, Y(c), X(-0.2) - 64, Y(c)))
add('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#333" transform="rotate(-90 %s %s)">9.00</text>'
    % (X(-0.2) - 66, (Y(-0.2) + Y(8.8)) / 2, X(-0.2) - 66, (Y(-0.2) + Y(8.8)) / 2))

# N arrow
add('<path d="M %s %s l -5 12 l 5 -4 l 5 4 z" fill="#222"/>' % (X(13.1), Y(9.6)))
add('<text x="%s" y="%s" font-size="10" text-anchor="middle" fill="#222">N</text>' % (X(13.1), Y(9.6) - 14))   # N above arrowhead: set convention (R9 #15)

# ---------------- legend ----------------
ly = SH - MB + 34
add('<text x="%s" y="%s" font-size="9" fill="#111">segment schedule (m) per run - every chain segment listed (narrow ones also rotated on the chain):</text>' % (ML, ly))
i = 0
for s in ("N", "S", "W", "E"):
    add('<text x="%s" y="%s" font-size="9" fill="#333">%s: %s</text>'
        % (ML + (0 if i < 3 else 617), ly + 12 + 9 * (i % 3), s, " | ".join("%.2f" % (b - a) for a, b in zip(CH[s], CH[s][1:]) if b - a > 1e-6)))
    i += 1
add('<text x="%s" y="%s" font-size="9" fill="#333">BAND (y 4.20-4.30): %s</text>'
    % (ML + 617, ly + 12 + 9 * (i % 3), " | ".join("%.2f" % (b - a) for a, b in zip(BAND, BAND[1:]) if b - a > 1e-6)))
ly2 = ly + 12 + 9 * 3 + 14
add('<text x="%s" y="%s" font-size="9" fill="#111">openings (m): doors 0-2.10 head / windows sill-head / sliders 0-2.40:</text>' % (ML, ly2))
j = 0
rows = []
for o in OP:
    w = o["a1"] - o["a0"]
    if o["kind"] == "door":
        rows.append("%s door %.2f, hinge %s, opens %s" % (o["tag"], w, o["hg"], o["op"]))
    elif o["kind"] == "cased":
        rows.append("%s cased opening %.2f" % (o["tag"], w))
    elif o["kind"] == "win":
        rows.append("%s window %.2f wide, sill %.2f, head %.2f" % (o["tag"], w, o["z0"], o["z1"]))
    else:
        rows.append("%s slider %.2f, 2 tracks" % (o["tag"], w))
for r in rows:
    add('<text x="%s" y="%s" font-size="9" fill="#333">%s</text>' % (ML + (j % 3) * 617, ly2 + 12 + 9 * (j // 3), r))
    j += 1
add('<text x="%s" y="%s" font-size="8" fill="#333">wall thickness: exterior 0.20 m | partitions 0.10 m | ceiling 2.70 m | doors: red leaf + swing arc at opening | sliders: 2 leaves on offset tracks</text>' % (ML, ly2 + 12 + 9 * ((j + 2) // 3)))
add('</svg>')

svg = "\n".join(out)
dst = os.path.join(ROOT, "blueprints", "opt_A", "hero_a_blueprint.svg")
open(dst, "w").write(svg)
print("BLUEPRINT_A_OK doors=%d wins=%d" % (sum(1 for o in OP if o["kind"] in ("door", "cased")), sum(1 for o in OP if o["kind"] == "win")))