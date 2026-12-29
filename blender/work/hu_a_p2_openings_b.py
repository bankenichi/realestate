# ============================================================================
# hu_a_p2_openings_b.py : windows, terrace sliders, thresholds, entry landing
# (R16 redo lock).  Window grid: sill 0.90 / head 2.40 (baths sill 1.50 /
# head 2.40).  Sliders: living 2.40 wide (S1 x 1.00..3.40), master 2.40 wide
# (S2 x 9.20..11.60), head 2.40 (>=2.30 required).  Every window serves a
# room that touches an exterior wall (R16: every room reaches ext wall /
# terrace; the corridor spine gets W9 on the west face).
# ============================================================================

# --- glass materials: enable Cycles transmission (p1 made them opaque) ---
for _gn, _tv in (("Glass Clear Green", 1.0), ("Glass Bronze Tint", 1.0),
                 ("Privacy Frosted Glass", 0.9)):
    _b = MAT[_gn].node_tree.nodes.get("Principled BSDF")
    for _iname in ("Transmission Weight", "Transmission"):
        if _iname in _b.inputs:
            _b.inputs[_iname].default_value = _tv
            break

WFW = 0.05    # window frame face width
WFI = 0.005   # frame inset from wall faces (kills coplanar z-fight)

def win(name, wall_name, ax, a0, a1, t0, t1, sill, top):
    """Framed + glazed window.  ax='x': along x, wall thickness y t0..t1."""
    f0, f1 = t0 + WFI, t1 - WFI
    ymid = (t0 + t1) / 2.0
    if ax == 'x':
        cut_opening(wall_name, a0, a1, t0 - 0.02, t1 + 0.02, sill, top)
        box(f"HUA_{name}_FRM_B", a0, a1, f0, f1, sill, sill + WFW, M_BRONZE, C_HERO)
        box(f"HUA_{name}_FRM_T", a0, a1, f0, f1, top - WFW, top, M_BRONZE, C_HERO)
        box(f"HUA_{name}_FRM_L", a0, a0 + WFW, f0, f1,
            sill + WFW, top - WFW, M_BRONZE, C_HERO)
        box(f"HUA_{name}_FRM_R", a1 - WFW, a1, f0, f1,
            sill + WFW, top - WFW, M_BRONZE, C_HERO)
        mul = (a1 - a0) > 1.60
        am = (a0 + a1) / 2.0
        if mul:
            box(f"HUA_{name}_MUL", am - 0.02, am + 0.02,
                ymid - 0.03, ymid + 0.03, sill + WFW, top - WFW, M_BRONZE, C_HERO)
            box(f"HUA_{name}_GLS_A", a0 + WFW, am - 0.02,
                ymid - 0.01, ymid + 0.01, sill + WFW, top - WFW, M_GLASS, C_HERO)
            box(f"HUA_{name}_GLS_B", am + 0.02, a1 - WFW,
                ymid - 0.01, ymid + 0.01, sill + WFW, top - WFW, M_GLASS, C_HERO)
        else:
            box(f"HUA_{name}_GLS", a0 + WFW, a1 - WFW,
                ymid - 0.01, ymid + 0.01, sill + WFW, top - WFW, M_GLASS, C_HERO)
    else:
        cut_opening(wall_name, t0 - 0.02, t1 + 0.02, a0, a1, sill, top)
        xmid = (t0 + t1) / 2.0
        box(f"HUA_{name}_FRM_B", f0, f1, a0, a1, sill, sill + WFW, M_BRONZE, C_HERO)
        box(f"HUA_{name}_FRM_T", f0, f1, a0, a1, top - WFW, top, M_BRONZE, C_HERO)
        box(f"HUA_{name}_FRM_L", f0, f1, a0, a0 + WFW,
            sill + WFW, top - WFW, M_BRONZE, C_HERO)
        box(f"HUA_{name}_FRM_R", f0, f1, a1 - WFW, a1,
            sill + WFW, top - WFW, M_BRONZE, C_HERO)
        mul = (a1 - a0) > 1.60
        am = (a0 + a1) / 2.0
        if mul:
            box(f"HUA_{name}_MUL", xmid - 0.03, xmid + 0.03,
                am - 0.02, am + 0.02, sill + WFW, top - WFW, M_BRONZE, C_HERO)
            box(f"HUA_{name}_GLS_A", xmid - 0.01, xmid + 0.01,
                a0 + WFW, am - 0.02, sill + WFW, top - WFW, M_GLASS, C_HERO)
            box(f"HUA_{name}_GLS_B", xmid + 0.02, a1 - WFW,
                am + 0.02, a1 - WFW, sill + WFW, top - WFW, M_GLASS, C_HERO)
        else:
            box(f"HUA_{name}_GLS", xmid - 0.01, xmid + 0.01,
                a0 + WFW, a1 - WFW, sill + WFW, top - WFW, M_GLASS, C_HERO)

# ---- window table (R16 lock; SSOT for geometry + schedule JSON).
# (tag, wall, ax, a0, a1, t0, t1, sill, top, room)
WIN_TABLE = [
    # R44 ruling: the hero's north face looks into BLK1's central hall (interior) after
    # the penthouse-cell move + mirror - no windows there; wall stays solid.
    # ("W1_BED2_N",  "HUA_WALL_EXT_NORTH", 'x', 2.15, 3.55,  D, D + TW,      0.90, 2.40, "Bedroom 2"),
    # ("W2_BED3_N",  "HUA_WALL_EXT_NORTH", 'x', 4.95, 6.15,  D, D + TW,      0.90, 2.40, "Bedroom 3 / Study"),
    # ("W3_BATH2_N", "HUA_WALL_EXT_NORTH", 'x', 7.20, 8.10,  D, D + TW,      1.50, 2.40, "Bath 2"),
    # ("W4_WIC_N",   "HUA_WALL_EXT_NORTH", 'x', 8.85, 9.95,  D, D + TW,      0.90, 2.40, "WIC"),
    # ("W5_MBATH_N", "HUA_WALL_EXT_NORTH", 'x', 10.55, 11.75, D, D + TW,     1.50, 2.40, "Master Bath"),
    ("W6_KIT_S",   "HUA_WALL_EXT_SOUTH", 'x', 5.05, 6.25,  -TW, 0.0,       0.90, 2.40, "Kitchen"),
    ("W7_LND_S",   "HUA_WALL_EXT_SOUTH", 'x', 7.05, 7.95,  -TW, 0.0,       0.90, 2.40, "Laundry"),
    ("W8_LIV_W",   "HUA_WALL_EXT_WEST",  'y', 1.20, 2.80,  -TW, 0.0,       0.90, 2.40, "Living / Dining"),
    # W9 RETIRED (R18): west-wall corridor span y 4.30..5.60 now carries the
    # entry door D1 (y 4.40..5.30); corridor reaches the exterior wall via D1.
    ("W10_MST_E",  "HUA_WALL_EXT_EAST",  'y', 1.20, 2.60,  W, W + TW,      0.90, 2.40, "Master Bedroom"),
    ("W11_MBATH_E","HUA_WALL_EXT_EAST",  'y', 6.60, 7.80,  W, W + TW,      1.50, 2.40, "Master Bath"),
]
for _tag, _wall, _ax, _a0, _a1, _t0, _t1, _sill, _top, _room in WIN_TABLE:
    win(_tag, _wall, _ax, _a0, _a1, _t0, _t1, _sill, _top)
    OPENINGS.append(dict(tag=_tag, kind="win", wall=_wall, ax=_ax,
                         a0=round(_a0, 3), a1=round(_a1, 3),
                         t0=round(_t0, 3), t1=round(_t1, 3),
                         hinge=None, opens=None, frm=_room, to=None,
                         width=round(_a1 - _a0, 3), sill_z=_sill, head_z=_top))

# ---- terrace sliders (south wall) ----
def slider(name, x0, x1, room, hei=2.40):
    t0, t1 = -TW, 0.0
    f0, f1 = t0 + 0.005, t1 - 0.005
    cut_opening("HUA_WALL_EXT_SOUTH", x0, x1, t0 - 0.02, t1 + 0.02, -0.01, hei)
    # perimeter: jambs + head (bronze); flush threshold plate on slab
    box(f"HUA_{name}_JAMB_A", x0, x0 + 0.06, f0, f1, 0.0, hei - 0.012, M_BRONZE, C_HERO)
    box(f"HUA_{name}_JAMB_B", x1 - 0.06, x1, f0, f1, 0.0, hei - 0.012, M_BRONZE, C_HERO)
    box(f"HUA_{name}_HEAD", x0 + 0.06, x1 - 0.06, f0, f1,
        hei - 0.072, hei - 0.012, M_BRONZE, C_HERO)
    box(f"HUA_{name}_THR", x0, x1, t0, t1, -0.02, 0.0, M_BRONZE, C_HERO)
    # two leaves: outer track (A, fixed) + inner track (B, slider, overlaps A)
    lw = (x1 - x0) / 2.0
    xa, xb = x0 + 0.065, x0 + 0.065 + lw - 0.03
    xc, xd = xb - 0.05, x1 - 0.065
    for tag, (la, lb), (ya, yb) in (
            ("A", (xa, xb), (-0.165, -0.115)),
            ("B", (xc, xd), (-0.095, -0.045))):
        ym = (ya + yb) / 2.0
        box(f"HUA_{name}_LF{tag}_BR", la, lb, ya, yb, 0.005, 0.075, M_BRONZE, C_HERO)
        box(f"HUA_{name}_LF{tag}_TR", la, lb, ya, yb,
            hei - 0.145, hei - 0.085, M_BRONZE, C_HERO)
        box(f"HUA_{name}_LF{tag}_SL", la, la + 0.055, ya, yb,
            0.075, hei - 0.145, M_BRONZE, C_HERO)
        box(f"HUA_{name}_LF{tag}_SR", lb - 0.055, lb, ya, yb,
            0.075, hei - 0.145, M_BRONZE, C_HERO)
        box(f"HUA_{name}_LF{tag}_GL", la + 0.055, lb - 0.055,
            ym - 0.008, ym + 0.008, 0.075, hei - 0.145, M_GLASS, C_HERO)
    # pull on slider leaf B meeting stile (interior side, +y)
    box(f"HUA_{name}_PULL", xc + 0.015, xc + 0.040, -0.045, -0.018,
        0.95, 1.45, M_BRONZE, C_HERO, 0.004)
    OPENINGS.append(dict(tag=name.split("_")[0], kind="slide",
                         wall="HUA_WALL_EXT_SOUTH", ax='x',
                         a0=round(x0, 3), a1=round(x1, 3), t0=-TW, t1=0.0,
                         hinge=None, opens=None, frm=room, to="Terrace",
                         width=round(x1 - x0, 3), sill_z=0.0, head_z=hei))

slider("S1_LIV", 1.00, 3.40, "Living / Dining")   # living -> terrace, 2.40 wide
slider("S2_MST", 9.20, 11.60, "Master Bedroom")   # master -> terrace, 2.40 wide

# ---- entry threshold plate (fills 2 cm slab dip inside the D1 cut) ----
box("HUA_D1_ENTRY_THR", -TW, 0.0, 4.40, 5.30, -0.02, 0.0, M_CONC, C_HERO)

# ---- entry landing + step (WEST side per R18; pavers; top flush with FFL)
box("HUA_ENTRY_LANDING", -TW - 1.50, -TW, 4.10, 5.60, -0.30, 0.0,
    MAT["Pavers"], C_HERO)
box("HUA_ENTRY_STEP", -TW - 1.95, -TW - 1.50, 4.40, 5.30, -0.30, -0.12,
    MAT["Pavers"], C_HERO)

print("[HUA][P2B] windows/sliders/landing done. objects:", len(C_HERO.objects))
