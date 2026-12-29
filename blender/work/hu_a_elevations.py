# hu_a_elevations.py : HERO A frontal elevation per wall run (B language).
# Openings with position dims + z-chain (heights) + x-segment chain + schedule.
# ASCII only. Output: blueprints/opt_A/hero_a_elevations.svg
import os

W = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(W, "..", ".."))
S = 60.0
PLX, PTOP = 150.0, 70.0
out = []
def add(s): out.append(s)
def txt(x, y, s, size=7, fill="#333", anchor="middle", rot=None):
    t = '<text x="%s" y="%s" font-size="%s" text-anchor="%s" fill="%s"' % (x, y, size, anchor, fill)
    if rot is not None:
        t += ' transform="rotate(%s %s %s)"' % (rot, x, y)
    add(t + '>%s</text>' % s)
def line(x0, y0, x1, y1, stroke="#444", w=0.6):
    add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>' % (x0, y0, x1, y1, stroke, w))

add('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="100" viewBox="0 0 1100 100">')
out.clear()
add('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="@@H@@" viewBox="0 0 1100 @@H@@">')
add('<rect width="1100" height="@@H@@" fill="#ffffff"/>')
txt(PLX - 60, 40, "HERO A - OPENING SHEET: frontal elevations per wall run; z-chain = segment heights between ticks (FFL 0.00)", 13, "#111", "start")
txt(PLX - 60, 56, "exterior walls top 2.82; interior clear 2.70; door heads 2.10; window/slider heads 2.40; N + E walls face inside block 1 mass -> no openings", 8, "#333", "start")

# wall run: (label, axis, a0, a1, ztop, openings[(tag, k0, k1, z0, z1, kind)])
# Hero A sits on the penthouse SW bay of block 1: its NORTH and EAST faces abut the
# block building mass (party walls inside the block), so only S (terrace facade) and
# W (entry gable) are exterior faces and carry openings.
WALLS = [
    ("EXT N", "x", -0.2, 12.4, 2.82, []),   # party wall: faces inside block 1 building mass -> no openings
    ("EXT S", "x", -0.2, 12.4, 2.82, [("S1", 1.00, 3.40, 0.0, 2.40, "slide"), ("W6", 5.05, 6.25, 0.90, 2.40, "win"),
                                      ("W7", 7.05, 7.95, 0.90, 2.40, "win"), ("S2", 9.20, 11.60, 0.0, 2.40, "slide")]),
    ("EXT W", "y", -0.2, 8.8, 2.82, [("W8", 1.20, 2.80, 0.90, 2.40, "win"), ("D1", 4.40, 5.30, 0.0, 2.10, "door")]),  # R18: W9 retired, entry D1 here
    ("EXT E", "y", -0.2, 8.8, 2.82, []),    # party wall: faces inside block 1 building mass -> no openings
    ("BAND_S", "x", 0.0, 8.4, 2.70, [("D3", 1.00, 3.40, 0.0, 2.10, "cased"), ("D4", 5.05, 6.25, 0.0, 2.10, "cased"),
                                     ("D5", 7.25, 8.05, 0.0, 2.10, "door")]),
    ("BAND_N", "x", 0.0, 12.2, 2.70, [("D6", 2.45, 3.25, 0.0, 2.10, "door"),   # R18: D2 retired with foyer
                                      ("D7", 5.15, 5.95, 0.0, 2.10, "door"), ("D8", 7.30, 8.00, 0.0, 2.10, "door"),
                                      ("D10", 8.95, 9.75, 0.0, 2.10, "door"), ("D11", 10.90, 11.60, 0.0, 2.10, "door")]),
    ("MST_W", "y", 0.0, 8.6, 2.70, [("D9", 4.50, 5.40, 0.0, 2.10, "door")]),
    ("P_KIT", "y", 0.0, 4.2, 2.70, []),
    ("P_LND", "y", 0.0, 4.2, 2.70, []),
    ("P_B23", "y", 5.7, 8.6, 2.70, []),
    ("P_BA2", "y", 5.7, 8.6, 2.70, []),
]

# schedule table
sy = PTOP + 10
txt(PLX - 60, sy, "schedule: ID | wall | kind | width | sill z | head z", 8, "#111", "start")
rows = []
for lab, ax, a0, a1, zt, ops in WALLS:
    for tag, k0, k1, z0, z1, kind in ops:
        rows.append("%s | %s | %s | %.2f | %.2f | %.2f" % (tag, lab, kind, k1 - k0, z0, z1))
for j, r in enumerate(rows):
    txt(PLX - 60 + (j % 3) * 412, sy + 12 + 10 * (j // 3), r, 8, "#333", "start")
oy = sy + 12 + 10 * ((len(rows) + 2) // 3) + 26
GRID0, ROWG, pidx = 0.0, 226.0, 0   # per-run 2-col grid (R10 #1)

for lab, ax, a0, a1, zt, ops in WALLS:
    L = a1 - a0
    H = zt * S
    mir = lab in ("EXT N", "EXT W")   # exterior view: from +Y plan-west lies right; from -X plan-south lies right
    prun = lab not in ("EXT N", "EXT S", "EXT W", "EXT E", "BAND_S", "BAND_N", "MST_W")
    if prun:   # narrow runs tile 2-up across the sheet; full-width rows stay centred
        if pidx == 0:
            GRID0 = oy
        pidx += 1
        ox = 70 + ((pidx - 1) % 3) * 343.3333 + (343.3333 - L * S) / 2.0   # 70 inset keeps col-1 z-axis labels on-sheet (R12 v1)
        oy0 = GRID0 + ((pidx - 1) // 3) * ROWG
    else:
        ox = (1100 - L * S) / 2.0   # centre each panel in the column (ragged-right stack was dead margin)
        oy0 = oy
    lab_txt = lab + (" (party wall - inside block)" if lab in ("EXT N", "EXT E") else "")
    txt(ox, oy0 - 14, lab_txt, 9, "#111", "start")
    txt(ox, oy0 - 4, "%.2f run, top %.2f" % (L, zt), 6.5, "#666", "start")
    # wall face + openings
    add('<rect x="%s" y="%s" width="%s" height="%s" fill="#f6f4ef" stroke="#3a3a3a" stroke-width="1"/>'
        % (ox, oy0, L * S, H))
    for tag, k0, k1, z0, z1, kind in ops:
        x0 = ox + (a1 - k1) * S if mir else ox + (k0 - a0) * S
        x1 = ox + (a1 - k0) * S if mir else ox + (k1 - a0) * S
        y0 = oy0 + (zt - z1) * S
        y1 = oy0 + (zt - z0) * S
        add('<rect x="%s" y="%s" width="%s" height="%s" fill="#ffffff" stroke="#3a3a3a" stroke-width="1"/>' % (x0, y0, x1 - x0, y1 - y0))
        if kind == "win":
            ym = (y0 + y1) / 2
            line(x0, ym - 2, x1, ym - 2, "#333", 0.7)
            line(x0, ym + 2, x1, ym + 2, "#333", 0.7)
        elif kind == "slide":
            mid = (x0 + x1) / 2
            add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#333" stroke-width="0.8"/>' % (x0 + 2, y0 + 4, mid - x0 - 4, y1 - y0 - 8))
            add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#333" stroke-width="0.8"/>' % (mid, y0 + 8, x1 - mid - 2, y1 - y0 - 8))
        cx = (x0 + x1) / 2
        add('<circle cx="%s" cy="%s" r="6" fill="#ffffff" stroke="#c62828" stroke-width="1"/>' % (cx, (y0 + y1) / 2))
        txt(cx, (y0 + y1) / 2 + 2, tag, 6, "#c62828")
    line(ox, oy0 + H, ox + L * S, oy0 + H, "#3a3a3a", 1.5)   # FFL
    if not ops:
        msg = "faces inside block building - no openings (party wall)" if lab in ("EXT N", "EXT E") else "no openings on this run"
        txt(ox + L * S / 2, oy0 + H / 2 + 3, msg, 9, "#555")
    # z chain (heights)
    zc = sorted(set([0.0, zt] + [min(max(o[3], 0), zt) for o in ops] + [min(max(o[4], 0), zt) for o in ops]))
    line(ox - 30, oy0 + H, ox - 30, oy0)
    for z in zc:
        line(ox - 26, oy0 + (zt - z) * S, ox - 30, oy0 + (zt - z) * S)
    for za, zb in zip(zc, zc[1:]):
        txt(ox - 34, oy0 + (zt - (za + zb) / 2) * S + 2.5, "%.2f" % (zb - za), 6.5, "#333", "end")
    txt(ox - 34, oy0 + H + 3, "FFL %.2f" % 0.0, 6.5, "#666", "end")
    # head value already stated in the run annotation ("top %.2f"); separate
    # head label dropped (R16: elev gate silent, matches opt_B baseline)
    # x segment chain
    cuts = sorted(set([round(a0, 2), round(a1, 2)] + [round(o[1], 2) for o in ops] + [round(o[2], 2) for o in ops]))
    merged = [cuts[0]]   # absorb fragments < 0.10 m into the neighbour segment; endpoints always kept
    for c in cuts[1:-1]:
        if c - merged[-1] >= 0.10:
            merged.append(c)
    if cuts[-1] - merged[-1] >= 0.10:
        merged.append(cuts[-1])
    elif len(merged) > 1:
        merged.pop()
    cuts = merged
    def xp(c):
        return ox + (a1 - c) * S if mir else ox + (c - a0) * S
    line(ox, oy0 + H + 8, ox + L * S, oy0 + H + 8)
    for c in cuts:
        line(xp(c), oy0 + H + 8, xp(c), oy0 + H + 16)
    for ca, cb in zip(cuts, cuts[1:]):
        txt((xp(ca) + xp(cb)) / 2, oy0 + H + 24, "%.2f" % (cb - ca), 7 if cb - ca >= 0.40 else 5.5, "#333")
    if not prun:
        oy = oy0 + H + 56

H_SHEET = int(GRID0 + ((pidx + 1) // 3) * ROWG + 60)
out[0] = out[0].replace("@@H@@", str(H_SHEET))
out[1] = out[1].replace("@@H@@", str(H_SHEET))
add('</svg>')
dst = os.path.join(ROOT, "blueprints", "opt_A", "hero_a_elevations.svg")
open(dst, "w").write("\n".join(out))
print("ELEVATIONS_A_OK panels=%d rows=%d" % (len(WALLS), len(rows)))