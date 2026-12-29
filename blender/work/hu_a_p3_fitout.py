# ============================================================================
# hu_a_p3_fitout.py : STRUCTURE-ONLY fit-out (R18 lock).  Built-in
# millwork + fixtures + terrace railing/planters ONLY.  NO furniture, NO
# staging props, NO decor (beds/sofas/tables/rugs/art are p3b scope).
# Every placement below was checked against the locked door swing arcs (p2a):
#   D1 entry sweep  WEST face x 0..0.90, y 4.40..5.30 (corridor: NO built-ins)
#   D5 laundry      x 7.25..8.05, y 3.50..4.30  (W/D south y<=0.65, shelf y<=2.50)
#   D6 bed2         x 2.45..3.25, y 5.60..6.40  (bed2: wardrobe x>=3.62)
#   D7 bed3         x 5.15..5.95, y 5.60..6.40  (bed3: desk x<=4.95, bed y>=6.60)
#   D8 bath2        x 7.30..8.00, y 5.60..6.30  (vanity corner 1.108 from hinge)
#   D9 master       x 8.45..9.35, y 4.50..5.40  (master: no built-ins in zone)
#   D10 WIC         x 8.95..9.75, y 5.60..6.40  (shelving starts y 6.60)
#   D11 mbath       x 10.90..11.60, y 5.60..6.30 (vanity corner 1.128 from hinge)
#   CORRIDOR: kept COMPLETELY clear (full 1.30 width, R16 rule).
# ============================================================================
M_STEEL = MAT["Appliance Steel"]
M_COOK = MAT["Dark Glass Cooktop"]
M_MIRR = MAT["Mirror Silver"]
M_SOIL = MAT["Soil / Mulch"]          # p1 MAT_DEF name (no "Soil Dark" exists)
M_FOLI = MAT["Foliage Light Sage"]    # shrubs = sage foliage, not ground mat

def basin(name, x0, x1, y0, y1, z0, z1, wall=0.04):
    """Open-top porcelain basin: outer box minus inner cavity (boolean)."""
    ob = box(name, x0, x1, y0, y1, z0, z1, M_PORT, C_HERO)
    cut_opening(name, x0 + wall, x1 - wall, y0 + wall, y1 - wall,
                z0 + wall, z1 + 0.01)

def wc(name, x_tank0, x_tank1, y0, y1, bowl_west):
    """WC proxy: tank + bowl + seat.  Tank against wall (x_tank side)."""
    box(f"HUA_{name}_TANK", x_tank0, x_tank1, y0, y1, 0.0, 0.72, M_PORT,
        C_HERO, 0.006)
    bx0, bx1 = (bowl_west, x_tank0) if bowl_west < x_tank0 else (x_tank1, bowl_west)
    ym = (y0 + y1) / 2.0
    box(f"HUA_{name}_BOWL", bx0, bx1, ym - 0.25, ym + 0.25, 0.0, 0.40, M_PORT,
        C_HERO, 0.006)
    box(f"HUA_{name}_SEAT", bx0 + 0.03, bx1 - 0.03, ym - 0.22, ym + 0.22,
        0.40, 0.44, M_PORT, C_HERO, 0.010)

def shower(name, x0, x1, y0, y1, glass_e, glass_s, gap=0.0, gap_side='e'):
    """Corner shower: low tray + two glass sides + rain head + mixer.
    glass_e/glass_s: which sides get glass ('e' = +x edge, 's' = y0 edge,
    'w' = -x edge for the glass_e slot).  gap>0 leaves an entry opening in
    the south panel at the given end ('e' = east end, 'w' = west end)."""
    box(f"HUA_{name}_TRAY", x0, x1, y0, y1, 0.0, 0.04, M_PORT, C_HERO, 0.005)
    if glass_e in ("e", "b"):   # panel on east (+x) edge
        box(f"HUA_{name}_GL_E", x1 - 0.02, x1, y0, y1, 0.04, 2.00, M_GLASS, C_HERO)
    if glass_e == "w":          # panel on west (-x) edge
        box(f"HUA_{name}_GL_W", x0, x0 + 0.02, y0, y1, 0.04, 2.00, M_GLASS, C_HERO)
    if glass_s in ("s", "b"):   # panel on south (y0) edge, minus entry gap
        if gap > 0.0:
            if gap_side == 'e':   # opening at east end
                box(f"HUA_{name}_GL_S", x0, x1 - 0.02 - gap, y0, y0 + 0.02,
                    0.04, 2.00, M_GLASS, C_HERO)
            else:                 # opening at west end
                box(f"HUA_{name}_GL_S", x0 + gap, x1 - 0.02, y0, y0 + 0.02,
                    0.04, 2.00, M_GLASS, C_HERO)
        else:
            box(f"HUA_{name}_GL_S", x0, x1 - 0.02, y0, y0 + 0.02, 0.04, 2.00,
                M_GLASS, C_HERO)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    cyl(f"HUA_{name}_HEADARM", cx, cy, 2.04, CH, 0.015, M_BRONZE, C_HERO, 12)
    cyl(f"HUA_{name}_HEAD", cx, cy, 2.00, 2.04, 0.09, M_BRONZE, C_HERO, 20)
    # mixer on the north wall face (y1 == D) -- both showers touch it
    box(f"HUA_{name}_MIX", cx - 0.10, cx + 0.10, y1 - 0.04, y1, 1.00, 1.10,
        M_BRONZE, C_HERO, 0.004)

# ---------------------------------------------------------------- kitchen
# south run under window W6 (x 5.05..6.25): base + top, sink under the
# window, cooktop east of the sink, tall fridge column on the east wall
# (east wall moved 6.80 -> 6.60 per R18; room now x 4.20..6.60).
# D4 cased approach (x 5.05..6.25, y >= 3.40) kept clear.
box("HUA_KIT_BASE", 4.20, 6.60, 0.0, 0.60, 0.0, 0.86, M_LACQ, C_HERO, 0.004)
ktop = box("HUA_KIT_TOP", 4.20, 6.60, 0.0, 0.62, 0.86, 0.90, M_QUARTZ, C_HERO)
# undermount sink at x 5.15..5.71 (under window W6)
cut_opening("HUA_KIT_TOP", 5.19, 5.67, 0.16, 0.44, 0.84, 0.92)
basin("HUA_KIT_SINK", 5.15, 5.71, 0.12, 0.48, 0.68, 0.86)
cyl("HUA_KIT_TAPPOST", 5.43, 0.54, 0.90, 1.18, 0.018, M_BRONZE, C_HERO, 12)
box("HUA_KIT_TAPSPOUT", 5.416, 5.444, 0.30, 0.562, 1.13, 1.16, M_BRONZE, C_HERO)
# cooktop east of the sink, west of the fridge column
box("HUA_KIT_COOK", 5.85, 6.15, 0.10, 0.50, 0.90, 0.915, M_COOK, C_HERO)
# tall fridge column + steel front (west face)
box("HUA_KIT_TALL", 6.00, 6.60, 0.70, 1.90, 0.0, 2.10, M_LACQ, C_HERO, 0.004)
box("HUA_KIT_TALL_FR", 5.985, 6.00, 0.75, 1.85, 0.15, 1.95, M_STEEL, C_HERO, 0.003)

# ---------------------------------------------------------------- laundry
# washer + dryer along the SOUTH wall under window W7 (x 7.05..7.95,
# sill 0.90 clears the 0.85 machines; west wall moved 6.90 -> 6.70 per R18).
# East-wall shelf y 0.70..2.50 keeps the D5 door approach zone
# (x 7.25..8.05, y 3.50..4.30) clear.
for tag, (xa, xb) in (("WSH", (6.75, 7.35)), ("DRY", (7.37, 7.97))):
    box(f"HUA_LND_{tag}", xa, xb, 0.0, 0.65, 0.0, 0.85, M_PORT, C_HERO, 0.006)
    xm = (xa + xb) / 2.0
    box(f"HUA_LND_{tag}_WIN", xm - 0.16, xm + 0.16, 0.65, 0.665, 0.28, 0.62,
        M_COOK, C_HERO)
box("HUA_LND_SHELF", 7.85, 8.38, 0.70, 2.50, 1.40, 1.44, M_TEAK, C_HERO, 0.003)

# ---------------------------------------------------------------- WIC shelving
# east-wall open shelving only (0.60 deep; aisle x 8.50..9.60 = 1.10 clear),
# y 6.60..8.40 (clear of the D10 swing arc: corner (9.60,6.60) is 1.19 from
# hinge (8.95,5.60) > 0.80 leaf)
box("HUA_WIC_BACK_E", 10.16, 10.20, 6.60, 8.40, 0.0, 2.10, M_LACQ, C_HERO)
box("HUA_WIC_SIDE_E1", 9.60, 10.16, 6.60, 6.64, 0.0, 2.10, M_LACQ, C_HERO)
box("HUA_WIC_SIDE_E2", 9.60, 10.16, 8.36, 8.40, 0.0, 2.10, M_LACQ, C_HERO)
for i, z in enumerate((0.30, 0.72, 1.14, 1.56, 2.06)):
    box(f"HUA_WIC_SHELF_E{i}", 9.60, 10.16, 6.64, 8.36, z, z + 0.04, M_LACQ, C_HERO)

# ---------------------------------------------------------------- bed2 wardrobe
# east wall x 3.62..4.20 (0.58 deep), y 5.70..7.30; clear of the D6 sweep
# (max x 3.25) and the bed (base ends x 3.57)
box("HUA_B2_WARD", 3.62, 4.20, 5.70, 7.30, 0.0, 2.10, M_LACQ, C_HERO, 0.004)
for i, (ya, yb) in enumerate(((5.72, 6.48), (6.52, 7.28))):
    box(f"HUA_B2_WARD_DR{i}", 3.605, 3.62, ya, yb, 0.02, 2.08, M_LACQ, C_HERO,
        0.003)
    box(f"HUA_B2_WARD_HND{i}", 3.590, 3.605, (ya + yb) / 2 - 0.015,
        (ya + yb) / 2 + 0.015, 0.95, 1.35, M_BRONZE, C_HERO, 0.003)

# ---------------------------------------------------------------- bath 2
# vanity west wall (face moved 6.90 -> 6.70 per R18); wc east wall; shower
# NE corner x 7.60..8.38, y 7.80..8.60 (glass E + S sides; S panel carries a
# 0.50 entry gap at its WEST end -> entry from the vanity side, away from D8)
box("HUA_B2V_BASE", 6.72, 7.32, 6.60, 7.60, 0.0, 0.82, M_LACQ, C_HERO, 0.004)
box("HUA_B2V_TOP", 6.70, 7.34, 6.58, 7.62, 0.82, 0.86, M_QUARTZ, C_HERO)
basin("HUA_B2V_BASIN", 6.82, 7.22, 6.85, 7.35, 0.86, 0.98)
cyl("HUA_B2V_TAPPOST", 7.02, 7.48, 0.86, 1.10, 0.015, M_BRONZE, C_HERO, 12)
box("HUA_B2V_TAPSPOUT", 7.005, 7.035, 7.10, 7.465, 1.06, 1.09, M_BRONZE, C_HERO)
box("HUA_B2V_MIRROR", 6.70, 6.72, 6.75, 7.45, 1.15, 1.95, M_MIRR, C_HERO)
# wc: tank against EAST wall (x 8.40 face), bowl faces west.  Bowl
# x 7.74..8.14 clears the D8 arc (corner 0.889 from hinge > 0.70 leaf).
wc("HUA_B2_WC", 8.14, 8.38, 6.40, 7.00, 7.74)
shower("HUA_B2_SH", 7.60, 8.38, 7.80, 8.60, "e", "s", gap=0.50, gap_side='w')

# ---------------------------------------------------------------- master bath
# vanity west wall (x 10.30 face; corner 1.128 from the D11 hinge > 0.70);
# wc east wall south of the shower; shower NE corner x 11.40..12.18,
# y 7.80..8.60 (glass W + S sides; S panel has a 0.60 entry gap at its west
# end).  W11 (east, y 6.60..7.80, sill 1.50) clears the shower glass (y>=7.80).
box("HUA_MBV_BASE", 10.32, 10.92, 6.50, 7.50, 0.0, 0.82, M_LACQ, C_HERO, 0.004)
box("HUA_MBV_TOP", 10.30, 10.94, 6.48, 7.52, 0.82, 0.86, M_QUARTZ, C_HERO)
basin("HUA_MBV_BASIN", 10.42, 10.82, 6.75, 7.25, 0.86, 0.98)
cyl("HUA_MBV_TAPPOST", 10.62, 7.38, 0.86, 1.10, 0.015, M_BRONZE, C_HERO, 12)
box("HUA_MBV_TAPSPOUT", 10.605, 10.635, 7.00, 7.365, 1.06, 1.09, M_BRONZE, C_HERO)
box("HUA_MBV_MIRROR", 10.30, 10.32, 6.65, 7.35, 1.15, 1.95, M_MIRR, C_HERO)
# wc: tank against EAST wall, bowl faces west (corridor to vanity = 0.62)
box("HUA_MB_WC_TANK", 11.94, 12.18, 6.40, 7.00, 0.0, 0.72, M_PORT, C_HERO, 0.006)
box("HUA_MB_WC_BOWL", 11.54, 11.94, 6.45, 6.95, 0.0, 0.40, M_PORT, C_HERO, 0.006)
box("HUA_MB_WC_SEAT", 11.57, 11.91, 6.48, 6.92, 0.40, 0.44, M_PORT, C_HERO, 0.010)
shower("HUA_MB_SH", 11.40, 12.18, 7.80, 8.60, "w", "s", gap=0.60, gap_side='w')

# ---------------------------------------------------------------- terrace
# railing h=1.10: teak cap + bronze posts + glass infill, inside floor edges.
# South run x -0.30..12.50 at y -3.40..-3.30; E/W returns y -3.30..-0.20
# (returns start north of the south cap -> no intersecting corner solids).
box("HUA_TERR_RAIL_S_TOP", -0.30, 12.50, -3.40, -3.30, 1.04, 1.10, M_TEAK,
    C_HERO, 0.004)
_n = 11
_xs = [-0.275 + i * (12.375 + 0.275) / (_n - 1) for i in range(_n)]
for _i, _cx in enumerate(_xs):
    box(f"HUA_TERR_RAIL_S_POST{_i:02d}", _cx - 0.025, _cx + 0.025, -3.40,
        -3.35, 0.0, 1.04, M_BRONZE, C_HERO)
for _i in range(_n - 1):
    box(f"HUA_TERR_RAIL_S_GLS{_i:02d}", _xs[_i] + 0.025, _xs[_i + 1] - 0.025,
        -3.385, -3.365, 0.03, 0.98, M_GLASS, C_HERO)
for tag, (px0, px1, gx0, gx1) in (
        ("W", (-0.30, -0.25, -0.285, -0.265)),
        ("E", (12.45, 12.50, 12.465, 12.485))):
    rx0, rx1 = (-0.30, -0.20) if tag == "W" else (12.40, 12.50)
    box(f"HUA_TERR_RAIL_{tag}_TOP", rx0, rx1, -3.30, -0.20, 1.04, 1.10, M_TEAK,
        C_HERO, 0.004)
    _wy = (-3.25, -2.25, -1.25, -0.35)
    for _i, _cy in enumerate(_wy):
        box(f"HUA_TERR_RAIL_{tag}_POST{_i}", px0, px1, _cy - 0.025, _cy + 0.025,
            0.0, 1.04, M_BRONZE, C_HERO)
    for _i in range(len(_wy) - 1):
        box(f"HUA_TERR_RAIL_{tag}_GLS{_i}", gx0, gx1, _wy[_i] + 0.025,
            _wy[_i + 1] - 0.025, 0.03, 0.98, M_GLASS, C_HERO)

# built-in planters (west + east ends), soil + one shrub each
for tag, (x0, x1) in (("W", (0.30, 0.90)), ("E", (11.50, 12.10))):
    box(f"HUA_TERR_PLT_{tag}", x0, x1, -3.10, -2.50, 0.0, 0.50, M_CONC, C_HERO,
        0.006)
    box(f"HUA_TERR_PLT_{tag}_SOIL", x0 + 0.04, x1 - 0.04, -3.06, -2.54, 0.42,
        0.48, M_SOIL)
    ico(f"HUA_TERR_SHRUB_{tag}", (x0 + x1) / 2, -2.80, 0.66, 0.26, M_FOLI,
        C_HERO, scale=(1, 1, 0.85))

print("[HUA][P3] fit-out done. objects:", len(C_HERO.objects))
