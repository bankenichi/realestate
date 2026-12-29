# ============================================================================
# hu_a_p2_openings_a.py : door + cased-opening assemblies (R16 redo lock).
# p1 scope: W, D, DS, DC, DN, T, TW, CH, Y_BS0/Y_BS1/Y_BN0/Y_BN1, XS, ROOMS,
# MAT aliases, box/cyl/ico, C_HERO.  Door heads WHT = 2.10.  Openings are
# passed as EXACT cut ranges; leaves are modeled CLOSED filling the framed
# opening.  Swings documented in schedule + door graph.
# R18 circulation: foyer DELETED - entry D1 sits on the WEST face inside the
# corridor span (y 4.40..5.30) and opens DIRECTLY onto the Corridor.  Every
# bedroom/bath/laundry door opens DIRECTLY off the Corridor too; Living/
# Corridor cased D3 >= 1.50; Kitchen cased D4; Master -> Corridor D9; WIC
# (D10) + Master Bath (D11) open off the MASTER ONLY (en-suite pair).
# ============================================================================
WHT = 2.10          # door head height
DFW = 0.045         # door frame face width
DLI = 0.012         # frame liner inset from opening edge
LDN = 0.010         # frame depth inset from each wall face

def cut_opening(wall_name, x0, x1, y0, y1, z0, z1):
    """Boolean-difference a rectangular cutter through `wall_name`."""
    cut = box("HUA_CUT", x0, x1, y0, y1, z0, z1, M_STUCCO)
    wall = bpy.data.objects[wall_name]
    for _o in bpy.context.selected_objects:
        _o.select_set(False)
    wall.select_set(True)
    bpy.context.view_layer.objects.active = wall
    mod = wall.modifiers.new("cut", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cut
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut, do_unlink=True)

def _frame_x(name, a0, a1, t0, t1, hei, leaf):
    """E-W wall frame ring (jambs 0..hei-FW-DLI, head above) + optional leaf.
    Handle always on the MIN-y leaf face (interior side for every door here)."""
    box(f"HUA_{name}_JAMB_A", a0, a0 + DFW, t0 + LDN, t1 - LDN,
        0.0, hei - DLI - DFW, M_IPE, C_HERO, 0.004)
    box(f"HUA_{name}_JAMB_B", a1 - DFW, a1, t0 + LDN, t1 - LDN,
        0.0, hei - DLI - DFW, M_IPE, C_HERO, 0.004)
    box(f"HUA_{name}_HEAD", a0, a1, t0 + LDN, t1 - LDN,
        hei - DLI - DFW, hei - DLI, M_IPE, C_HERO, 0.004)
    if not leaf:
        return
    ymid = (t0 + t1) / 2.0
    ya, yb = ymid - 0.0225, ymid + 0.0225
    la, lb = a0 + DFW + 0.003, a1 - DFW - 0.003
    lz0, lz1 = 0.006, hei - DLI - DFW - 0.006
    box(f"HUA_{name}_LEAF", la, lb, ya, yb, lz0, lz1,
        M_LACQ if leaf == 'entry' else M_TEAK, C_HERO, 0.004)
    hx = (lb - 0.10) if leaf != 'r' else (la + 0.10)
    box(f"HUA_{name}_HND", hx - 0.06, hx + 0.06, ya - 0.025, ya,
        1.00, 1.03, M_BRONZE, C_HERO, 0.003)

def _frame_y(name, a0, a1, t0, t1, hei, leaf):
    """N-S wall frame ring + optional leaf.  Handle on MIN-x leaf face."""
    box(f"HUA_{name}_JAMB_A", t0 + LDN, t1 - LDN, a0, a0 + DFW,
        0.0, hei - DLI - DFW, M_IPE, C_HERO, 0.004)
    box(f"HUA_{name}_JAMB_B", t0 + LDN, t1 - LDN, a1 - DFW, a1,
        0.0, hei - DLI - DFW, M_IPE, C_HERO, 0.004)
    box(f"HUA_{name}_HEAD", t0 + LDN, t1 - LDN, a0, a1,
        hei - DLI - DFW, hei - DLI, M_IPE, C_HERO, 0.004)
    if not leaf:
        return
    xmid = (t0 + t1) / 2.0
    xa, xb = xmid - 0.0225, xmid + 0.0225
    la, lb = a0 + DFW + 0.003, a1 - DFW - 0.003
    lz0, lz1 = 0.006, hei - DLI - DFW - 0.006
    box(f"HUA_{name}_LEAF", xa, xb, la, lb, lz0, lz1,
        M_LACQ if leaf == 'entry' else M_TEAK, C_HERO, 0.004)
    hy = (lb - 0.10) if leaf != 'r' else (la + 0.10)
    box(f"HUA_{name}_HND", xa - 0.025, xa, hy - 0.06, hy + 0.06,
        1.00, 1.03, M_BRONZE, C_HERO, 0.003)

def door(name, wall_name, ax, a0, a1, t0, t1, hinge='l', entry=False):
    """Framed door assembly.  ax='x': opening a0..a1 along x, wall y t0..t1.
       ax='y': opening a0..a1 along y, wall x t0..t1.
       hinge 'l'/'r' = min/max jamb; only affects handle side (leaf closed)."""
    cut_opening(wall_name,
                a0, a1, t0 - 0.02, t1 + 0.02, -0.01, WHT) if ax == 'x' else \
        cut_opening(wall_name,
                    t0 - 0.02, t1 + 0.02, a0, a1, -0.01, WHT)
    lf = 'entry' if entry else hinge
    if ax == 'x':
        _frame_x(name, a0, a1, t0, t1, WHT, lf)
    else:
        _frame_y(name, a0, a1, t0, t1, WHT, lf)

def cased(name, wall_name, ax, a0, a1, t0, t1):
    """Cased opening: frame liner only, NO leaf (foyer<->corridor,
    living<->corridor, kitchen<->corridor)."""
    if ax == 'x':
        cut_opening(wall_name, a0, a1, t0 - 0.02, t1 + 0.02, -0.01, WHT)
        _frame_x(name, a0, a1, t0, t1, WHT, None)
    else:
        cut_opening(wall_name, t0 - 0.02, t1 + 0.02, a0, a1, -0.01, WHT)
        _frame_y(name, a0, a1, t0, t1, WHT, None)

# ---- DOOR TABLE (R16 lock; SSOT for geometry + schedule JSON + door graph).
# (tag, kind, wall, ax, a0, a1, t0, t1, hinge, opens, from_room, to_room)
DOOR_TABLE = [
    # entry (R18): WEST ext wall inside the corridor span y 4.30..5.60,
    # leaf 0.90 (y 4.40..5.30), hinged SOUTH jamb, opens EAST into corridor.
    ("D1_ENTRY",   "entry", "HUA_WALL_EXT_WEST",      'y', 4.40, 5.30, -TW, 0.0, 'l', 'E', "Exterior", "Corridor"),
    # D2 RETIRED with the foyer (R18): no foyer<->corridor opening any more.
    # living -> corridor (CASED 2.40 >= 1.50 rule, BAND_S y 4.20..4.30)
    ("D3_LIVCOR",  "cased", "HUA_PARTITION_BAND_S",   'x', 1.00, 3.40, Y_BS0, Y_BS1, None, None, "Living / Dining", "Corridor"),
    # kitchen -> corridor (cased 1.20, BAND_S)
    ("D4_KITCOR",  "cased", "HUA_PARTITION_BAND_S",   'x', 5.05, 6.25, Y_BS0, Y_BS1, None, None, "Kitchen", "Corridor"),
    # laundry -> corridor (door 0.80, hinged EAST, opens south into laundry)
    ("D5_LNDCOR",  "door",  "HUA_PARTITION_BAND_S",   'x', 7.25, 8.05, Y_BS0, Y_BS1, 'r', 'S', "Laundry", "Corridor"),
    # bedroom 2 -> corridor (door 0.80, hinged WEST, opens north into bed2)
    ("D6_BED2COR", "door",  "HUA_PARTITION_BAND_N",   'x', 2.45, 3.25, Y_BN0, Y_BN1, 'l', 'N', "Bedroom 2", "Corridor"),
    # bedroom 3 -> corridor (door 0.80, hinged EAST, opens north into bed3)
    ("D7_BED3COR", "door",  "HUA_PARTITION_BAND_N",   'x', 5.15, 5.95, Y_BN0, Y_BN1, 'r', 'N', "Bedroom 3 / Study", "Corridor"),
    # bath 2 -> corridor (door 0.70, hinged EAST, opens north into bath2)
    ("D8_BATH2COR","door",  "HUA_PARTITION_BAND_N",   'x', 7.30, 8.00, Y_BN0, Y_BN1, 'r', 'N', "Bath 2", "Corridor"),
    # master -> corridor (door 0.90 in MST_W x 8.40..8.50, hinged SOUTH,
    # opens east into master)
    ("D9_MSTCOR",  "door",  "HUA_PARTITION_MST_W",    'y', 4.50, 5.40, XS["m0"], XS["mz0"], 'l', 'E', "Master Bedroom", "Corridor"),
    # WIC -> MASTER ONLY (en-suite; door 0.80, hinged WEST, opens north)
    ("D10_MSTWIC", "door",  "HUA_PARTITION_BAND_N",   'x', 8.95, 9.75, Y_BN0, Y_BN1, 'l', 'N', "WIC", "Master Bedroom"),
    # master bath -> MASTER ONLY (en-suite; door 0.70, hinged EAST, opens north)
    ("D11_MSTMB",  "door",  "HUA_PARTITION_BAND_N",   'x', 10.90, 11.60, Y_BN0, Y_BN1, 'r', 'N', "Master Bath", "Master Bedroom"),
]

OPENINGS = []   # registry consumed by p4 (schedule JSON door/window schedule)
for _tag, _kind, _wall, _ax, _a0, _a1, _t0, _t1, _hg, _op, _frm, _to in DOOR_TABLE:
    if _kind == "cased":
        cased(_tag, _wall, _ax, _a0, _a1, _t0, _t1)
    else:
        door(_tag, _wall, _ax, _a0, _a1, _t0, _t1, hinge=_hg,
             entry=(_kind == "entry"))
    OPENINGS.append(dict(tag=_tag, kind=_kind, wall=_wall, ax=_ax,
                         a0=round(_a0, 3), a1=round(_a1, 3),
                         t0=round(_t0, 3), t1=round(_t1, 3),
                         hinge=_hg, opens=_op, frm=_frm, to=_to,
                         width=round(_a1 - _a0, 3), head_z=WHT))

print("[HUA][P2A] doors done. objects:", len(C_HERO.objects))
