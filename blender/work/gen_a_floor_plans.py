# -*- coding: utf-8 -*-
"""gen_a_floor_plans.py — Option A block floor-plan sheets, one per floor level.

Source of truth: site_a_build.py constants (R34 cross-hall ruling 28-Dec):
module 12.60 x 9.00, cross hall 1.80 at the unit seam, central hall 1.80,
end core 6.00 (stair N end / lift S end / lobby landing mid), block 33.00 x 19.80,
4 units/floor/block, 5 floors, 2 blocks. Entries on the SIDE walls facing the
cross hall (hero A side-entry ruling) -> no unit-unit party walls.
Emits blueprints/opt_A/a_floor_f{n}.svg (n = 1..5), both blocks side by side.
Unit numbering: W = BLK2 (west), E = BLK1 (east); floor f -> f00 + bay (1..4).
"""
import os

ROOT = r"C:\Users\kenic\Documents\realestate"
OUT = os.path.join(ROOT, "blueprints", "opt_A")

MW, MD, CORR, XCORR = 12.60, 9.00, 1.80, 1.80
BLK_L, BLK_D = MW * 2 + XCORR + 6.0, 2 * MD + CORR     # 33.00 x 19.80
CORE = 6.00
S = 20.0                      # px per metre
PAD_L, PAD_R, PAD_T = 46, 46, 96
GAP = 70
DIM_H, NOTE_H = 84, 78
PW, PH = BLK_L * S, BLK_D * S  # 660 x 396
W = PAD_L + PW + GAP + PW + PAD_R
H = PAD_T + PH + DIM_H + NOTE_H

INK, WALL, THIN, MUT, ACC = "#1d2a33", "#22303a", "#8a9aa5", "#5b6b76", "#0f7d6c"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;")


def plan(bx, by, block, floor, mir=False, svc=False):
    """One block plan at sheet px origin (bx, by). mir=True mirrors the local x
    (R40: west block mirrored, core to the court-facing end); svc=True cuts the
    cross-hall south leg into a utility shaft leaving a T hall (R40)."""
    o = []
    X = lambda m: bx + m * S
    Y = lambda m: by + (BLK_D - m) * S          # y north = up
    def mx(x):
        return BLK_L - x if mir else x
    def rect(x0, y0, x1, y1, stroke=WALL, sw=2.0, fill="none", dash=None):
        if mir:
            x0, x1 = BLK_L - x1, BLK_L - x0
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"%s/>'
                 % (X(x0), Y(y1), (x1 - x0) * S, (y1 - y0) * S, fill, stroke, sw, d))
    def txt(x, y, t, size=13, fill=INK, anchor="middle", weight="normal", rot=None):
        if mir:
            x = BLK_L - x
            if anchor == "start":
                anchor = "end"
            elif anchor == "end":
                anchor = "start"
        tr = ' transform="rotate(%s %.1f %.1f)"' % (rot, X(x), Y(y)) if rot else ""
        o.append('<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s"%s>%s</text>'
                 % (X(x), Y(y), size, fill, anchor, weight, tr, esc(t)))
    def line(x0, y0, x1, y1, stroke=THIN, sw=1.2, dash=None):
        if mir:
            x0, x1 = BLK_L - x0, BLK_L - x1
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f"%s/>'
                 % (X(x0), Y(y0), X(x1), Y(y1), stroke, sw, d))
    # exterior wall
    rect(0, 0, BLK_L, BLK_D, WALL, 3.0)
    # circulation voids: central hall + cross hall
    if svc:
        # R49 ruling: service/storage shaft = OUTER arm of the central corridor (west arm
        # on the east tower, mirrored to the east arm on the west tower); the cross hall
        # is a full hall again - T = cross hall + corridor east arm.
        rect(0, MD, MW, MD + CORR, ACC, 1.6)
        txt(MW / 2, MD + CORR / 2 + 0.4, "SERVICE", 9, ACC)
        txt(MW / 2, MD + CORR / 2 - 0.5, "1.80 x 12.60", 8, MUT)
        rect(MW, 0, MW + XCORR, BLK_D, THIN, 1.2)
        txt(MW + XCORR / 2, 2.0, "CROSS", 9, MUT)
        txt(MW + XCORR / 2, 1.1, "1.80", 9, MUT)
        rect(MW + XCORR, MD, BLK_L - CORE, MD + CORR, THIN, 1.2)
        txt((MW + XCORR + BLK_L - CORE) / 2, MD + CORR / 2 - 0.15, "HALL 12.60 x 1.80", 10, MUT)
    else:
        rect(0, MD, BLK_L - CORE, MD + CORR, THIN, 1.2)
        txt((BLK_L - CORE) / 2 - 3.0, MD + CORR / 2 - 0.15, "HALL 1.80 x 27.00", 10, MUT)
        rect(MW, 0, MW + XCORR, BLK_D, THIN, 1.2)
        txt(MW + XCORR / 2, 2.0, "CROSS", 9, MUT)
        txt(MW + XCORR / 2, 1.1, "1.80", 9, MUT)
    # unit modules: west bay x0, east bay x1 = MW+XCORR ; entries on SIDE walls
    for side, y0, y1 in (("S", 0.0, MD), ("N", MD + CORR, BLK_D)):
        for u in range(2):
            x0 = u * (MW + XCORR)
            rect(x0 + (0.25 if u == 0 else 0.12), y0, x0 + MW - (0.12 if u == 0 else 0.25), y1, THIN, 1.4)
            # side entry facing the cross hall (hero D1 side-entry ruling), swing into unit;
            # R48: entry Y follows the band (N-band doors were drawn into the S band = "missing");
            # swing arc is mirror-aware (W sheet flips x and handedness)
            ex = x0 + (MW if u == 0 else 0.0)          # entry wall: E wall for west bay, W for east bay
            sgn = -1.0 if u == 0 else 1.0              # swing into unit
            eyb = 0.0 if side == "S" else MD + CORR
            ey0, ey1 = eyb + 4.4, eyb + 5.3
            exm = BLK_L - ex if mir else ex
            sgn2 = -sgn if mir else sgn
            line(ex, ey0, ex, ey1, ACC, 2.2)
            o.append('<path d="M %.1f %.1f A %.1f %.1f 0 0 %d %.1f %.1f" fill="none" stroke="%s" stroke-width="1.0"/>'
                     % (X(exm), Y(ey1), 0.9 * S, 0.9 * S, 0 if sgn2 > 0 else 1, X(exm + sgn2 * 0.9), Y(ey0), THIN))
            line(ex, ey0, ex + sgn * 0.9, ey0, THIN, 0.8)
            # exterior-face openings, hero schedule rhythm (S: S1/W6/W7/S2; N: W1..W5)
            wy = 0.0 if side == "S" else BLK_D
            if side == "S":
                ops = ((1.0, 3.4), (5.05, 6.25), (7.05, 7.95), (9.2, 11.6))
            else:
                ops = ((2.15, 3.55), (4.95, 6.15), (7.2, 8.1), (8.85, 9.95), (10.55, 11.75))
            for a0, a1 in ops:
                line(x0 + a0, wy, x0 + a1, wy, ACC, 3.0)
    # core: stair N end / lift S end / lobby landing mid (28-Dec ruling)
    rect(BLK_L - CORE, 0, BLK_L, BLK_D, WALL, 2.0)
    cx0, cx1 = BLK_L - CORE + 0.6, BLK_L - 0.6
    # winding U-switchback stair (28-Dec ruling): 2 x 1.50 flights + mid landing N;
    # arrival edge at S (y 13.8) so every floor's flight lands in the lobby landing
    rect(27.0, 13.8, 33.0, 19.8, WALL, 1.6)              # enclosure
    rect(27.0, 13.8, 28.5, 18.3, THIN, 1.2)              # flight A (up N)
    for i in range(10):
        y = 14.05 + i * (4.1 / 9)
        line(27.0, y, 28.5, y, THIN, 0.8)
    rect(31.5, 13.8, 33.0, 18.3, THIN, 1.2)              # flight B (down S -> next floor lobby)
    for i in range(10):
        y = 14.05 + i * (4.1 / 9)
        line(31.5, y, 33.0, y, THIN, 0.8)
    rect(27.0, 18.3, 33.0, 19.8, THIN, 1.2)              # mid landing
    txt(30.0, 18.85, "MID LANDING", 7, MUT)
    line(27.0, 13.8, 28.5, 13.8, ACC, 2.2)               # arrival/departure edge = lobby
    line(31.5, 13.8, 33.0, 13.8, ACC, 2.2)
    txt(30.0, 13.15, "WINDING STAIR + MID LANDING", 7, INK, "middle", "bold")
    # two lifts S end (28-Dec ruling): pax 2.00 x 2.00 + service 2.60 x 3.00 (furniture/equipment)
    # shafts share ONE wall line at y 3.00 (N face): doors line up on that wall, no stagger
    px0, px1 = BLK_L - CORE + 0.5, BLK_L - CORE + 2.5      # 27.5..29.5
    rect(px0, 1.0, px1, 3.0, THIN, 1.2)
    line(px0, 1.0, px1, 3.0, THIN, 0.9)
    line(px0, 3.0, px1, 1.0, THIN, 0.9)
    line(px0 + 0.5, 3.0, px1 - 0.5, 3.0, ACC, 2.2)         # pax door on shared wall
    txt((px0 + px1) / 2, 0.55, "LIFT 2.00 x 2.00", 7, MUT)
    sx0, sx1 = BLK_L - CORE + 3.0, BLK_L - CORE + 5.6      # 30.0..32.6
    rect(sx0, 0.0, sx1, 3.0, THIN, 1.2)
    line(sx0, 0.0, sx1, 3.0, THIN, 0.9)
    line(sx0, 3.0, sx1, 0.0, THIN, 0.9)
    line(sx0 + 0.6, 3.0, sx1 - 0.5, 3.0, ACC, 2.2)         # service door on shared wall
    txt((sx0 + sx1) / 2, 3.5, "SERVICE 2.60 x 3.00", 7, MUT)
    txt(30.0, 8.2, "LOBBY LANDING", 10, INK, "middle", "bold")
    txt(30.0, 7.3, "6.00 x 11.20 mid-core", 9, MUT)
    line(BLK_L - CORE, MD, BLK_L - CORE, MD + CORR, ACC, 2.2)   # hall -> lobby door
    # unit tags
    n = 1
    for side in ("S", "N"):
        for u in range(2):
            x0 = u * (MW + XCORR)
            cy = MD / 2 if side == "S" else (MD + CORR + BLK_D) / 2
            txt(x0 + MW / 2, cy, "%s%d%02d" % (block, floor, n), 15, INK, "middle", "bold")
            txt(x0 + MW / 2, cy - 1.1, "12.60 x 9.00 · 113.4 m² gross · 100.0 net", 9, MUT)
            n += 1
    # gable windows at both ends, per band
    for yb in ((0.0, MD), (MD + CORR, BLK_D)):
        for gx in (0.0, BLK_L):
            line(gx, yb[0] + 3.4, gx, yb[1] - 3.4, ACC, 3.0)
    return o


def dims(bx, by, mir=False):
    o = []
    X = lambda m: bx + m * S
    Y = lambda m: by + (BLK_D - m) * S
    def tick(x, y):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.0"/>' % (X(x), Y(y) - 6, X(x), Y(y) + 6, MUT))
    yd = by + PH + 34
    chain = [(0, MW, "12.60"), (MW, MW + XCORR, "1.80"), (MW + XCORR, 2 * MW + XCORR, "12.60"),
             (2 * MW + XCORR, BLK_L, "6.00 core")]
    if mir:
        # R49: reverse AND mirror the segment coords - the plan features are mirrored
        # (BLK_L - x), so an unmirrored chain lands the labels over the wrong bays
        chain = [(BLK_L - b, BLK_L - a, t) for a, b, t in chain][::-1]
    for a, b, t in chain:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.0"/>' % (X(a), yd, X(b), yd, MUT))
        tick(a, yd); tick(b, yd)
        o.append('<text x="%.1f" y="%.1f" font-size="12" fill="%s" text-anchor="middle">%s</text>' % ((X(a) + X(b)) / 2, yd - 8, INK, t))
    o.append('<text x="%.1f" y="%.1f" font-size="12" fill="%s" text-anchor="middle">33.00 total</text>' % ((X(0) + X(BLK_L)) / 2, yd + 26, MUT))
    xl = bx - 30
    yc = [(0, MD, "9.00"), (MD, MD + CORR, "1.80"), (MD + CORR, BLK_D, "9.00")]
    for a, b, t in yc:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.0"/>' % (xl, Y(a), xl, Y(b), MUT))
        o.append('<text x="%.1f" y="%.1f" font-size="12" fill="%s" text-anchor="middle" transform="rotate(-90 %.1f %.1f)">%s</text>'
                 % (xl - 8, (Y(a) + Y(b)) / 2, INK, xl - 8, (Y(a) + Y(b)) / 2, t))
    o.append('<text x="%.1f" y="%.1f" font-size="12" fill="%s" text-anchor="middle" transform="rotate(-90 %.1f %.1f)">19.80 total</text>'
             % (xl - 26, (Y(0) + Y(BLK_D)) / 2, MUT, xl - 26, (Y(0) + Y(BLK_D)) / 2))
    return o


for floor in range(1, 6):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial, Helvetica, sans-serif">' % (W, H, W, H),
         '<rect width="%d" height="%d" fill="#f7f5f0"/>' % (W, H),
         '<text x="%d" y="40" font-size="24" font-weight="bold" fill="%s">OPTION A - BLOCK FLOOR PLANS - FLOOR %d OF 5</text>' % (PAD_L, INK, floor),
         '<text x="%d" y="66" font-size="13" fill="%s">Double-loaded bars, 28-Dec cross-hall ruling: 4 units/floor/block (2 S + 2 N) - 20/block - 40 site. Side entries face the cross hall: no unit-unit party walls. Identical on every floor.</text>' % (PAD_L, MUT)]
    o += plan(PAD_L, PAD_T, "W", floor, mir=True, svc=True)
    o += plan(PAD_L + PW + GAP, PAD_T, "E", floor, svc=True)
    o += dims(PAD_L, PAD_T, True)
    o += dims(PAD_L + PW + GAP, PAD_T)
    yn = H - 46
    o.append('<text x="%d" y="%d" font-size="12" fill="%s">Area chain per floor/block: 4 x 113.40 m² modules = 453.60 + service arm 12.60 x 1.80 = 22.68 + hall arm 12.60 x 1.80 = 22.68 + cross hall 1.80 x 19.80 = 35.64 − overlap 3.24 + core 6.00 x 19.80 = 118.80 → 653.40 m² = footprint 33.00 x 19.80 (exact fit, zero slack).</text>'
             % (PAD_L, yn, INK))
    o.append('<text x="%d" y="%d" font-size="12" fill="%s">Net 4 x 100.0 = 400.1 m² per floor/block (eff 88.2%%). Units W%d01-%d04 / E%d01-%d04 on this floor; 4 units x 5 floors x 2 blocks = 40 site.</text>'
             % (PAD_L, yn + 20, MUT, floor, floor, floor, floor))
    o.append('</svg>')
    p = os.path.join(OUT, "a_floor_f%d.svg" % floor)
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    print("WROTE", p)