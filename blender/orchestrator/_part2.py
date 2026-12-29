# ---------------------------------------------------------------- clear
def clear_collections():
    removed = 0
    for ckey in C.values():
        c = bpy.data.collections.get(ckey)
        if c is None:
            continue
        for ob in list(c.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
            removed += 1
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    return removed


# ---------------------------------------------------------------- terrain
def build_terrain():
    px0, py0, px1, py1 = POOL
    slabs = [
        (0.0, 0.0, 160.0, py0),
        (0.0, py0, px0, py1),
        (px1, py0, 160.0, py1),
        (0.0, py1, 160.0, 70.0),
    ]
    for i, r in enumerate(slabs):
        box("terrain_%d" % i, r[0], r[1], -0.5, r[2], r[3], 0.0, "GRASS", "site")
    t = 0.15
    box("pool_basin_floor", px0, py0, -1.45, px1, py1, -1.30, "POOL_BASIN", "amen1")
    box("pool_wall_s", px0 - t, py0 - t, -1.45, px1 + t, py0, 0.0, "POOL_BASIN", "amen1")
    box("pool_wall_n", px0 - t, py1, -1.45, px1 + t, py1 + t, 0.0, "POOL_BASIN", "amen1")
    box("pool_wall_w", px0 - t, py0, -1.45, px0, py1, 0.0, "POOL_BASIN", "amen1")
    box("pool_wall_e", px1, py0, -1.45, px1 + t, py1, 0.0, "POOL_BASIN", "amen1")


def build_roads():
    for r, nm in ROADS:
        plane("road_" + nm, r[0], r[1], 0.02, r[2], r[3], "ASPHALT", "site")
        reg_pave(r)
    for r, nm in PATHS:
        plane("path_" + nm, r[0], r[1], 0.04, r[2], r[3], "PAVING", "site")
        reg_pave(r)
    for i, r in enumerate(((76.0, 14.0, 77.0, 69.0), (83.0, 14.0, 84.0, 69.0))):
        plane("conn_edge_%d" % i, r[0], r[1], 0.03, r[2], r[3], "PAVING", "site")
        reg_pave(r)


# ---------------------------------------------------------------- unit prototypes
def unit_prototypes():
    """Hidden proto boxes for the variant home exterior 5.60 x 11.00 (D1).
    Local frame: x in [0,BW], y in [0,BD]; north (garage/street) facade at
    y=BD; south (rear/yard) facade at y=0. Schedule derived from baseline
    notes section 9.5, rescaled (see notes section 10)."""
    protos = []

    def p(nm, x0, y0, z0, x1, y1, z1, mat):
        ob = box("proto_" + nm, x0, y0, z0, x1, y1, z1, mat, "bld")
        ob.hide_render = True
        ob.hide_viewport = True
        protos.append(ob)

    # side walls, 0.15 thk, BOTH long faces (D5): pair-interior faces form
    # the 0.30 party wall pair; outer faces close the volume toward strip.
    p("side_w", 0.0, 0.0, 0.0, 0.15, BD, ROOF_Z, "STUCCO")
    p("side_e", BW - 0.15, 0.0, 0.0, BW, BD, ROOF_Z, "STUCCO")

    # north (garage/street) facade, y = BD, wall thk 0.20
    yn0, yn1 = BD - 0.20, BD
    for i, (a, b) in enumerate(((0.15, 0.70), (3.00, 3.40), (4.30, 4.50))):
        p("n_pier%d" % i, a, yn0, 0.0, b, yn1, 3.10, "STUCCO")
    p("n_lintel_garage", 0.70, yn0, 2.20, 3.00, yn1, 3.10, "STUCCO")
    p("n_lintel_entry", 3.40, yn0, 2.10, 4.30, yn1, 3.10, "STUCCO")
    p("n_lintel_win", 4.50, yn0, 2.30, 5.45, yn1, 3.10, "STUCCO")
    p("n_win_sill", 4.50, yn0, 0.0, 5.45, yn1, 1.00, "STUCCO")
    p("garage_door", 0.75, BD - 0.16, 0.05, 2.95, BD - 0.06, 2.15, "GARAGE_DOOR")
    p("entry_door", 3.45, BD - 0.14, 0.05, 4.25, BD - 0.04, 2.05, "WOOD_DARK")
    p("n_win_reveal", 4.50, BD - 0.10, 1.00, 5.45, BD - 0.02, 2.30, "REVEAL")
    p("n_win_glass", 4.55, BD - 0.09, 1.05, 5.40, BD - 0.03, 2.25, "GLASS")
    # north upper (z 3.10-6.20): one 1.40 window at x[2.10,3.50]
    for i, (a, b) in enumerate(((0.15, 2.10), (3.50, 5.45))):
        p("nu_pier%d" % i, a, yn0, 3.10, b, yn1, ROOF_Z, "STUCCO")
    p("nu_lintel", 2.10, yn0, 5.50, 3.50, yn1, ROOF_Z, "STUCCO")
    p("nu_sill", 2.10, yn0, 3.10, 3.50, yn1, 4.00, "STUCCO")
    p("nu_reveal", 2.10, BD - 0.10, 4.00, 3.50, BD - 0.02, 5.50, "REVEAL")
    p("nu_glass", 2.15, BD - 0.09, 4.05, 3.45, BD - 0.03, 5.45, "GLASS")

    # south (rear/yard) facade, y = 0, wall thk 0.20
    ys0, ys1 = 0.0, 0.20
    for i, (a, b) in enumerate(((0.15, 0.80), (2.40, 3.40), (4.50, 5.45))):
        p("s_pier%d" % i, a, ys0, 0.0, b, ys1, 3.10, "STUCCO")
    p("s_lintel_win", 0.80, ys0, 2.40, 2.40, ys1, 3.10, "STUCCO")
    p("s_lintel_door", 3.40, ys0, 2.10, 4.30, ys1, 3.10, "STUCCO")
    p("s_win_sill", 0.80, ys0, 0.0, 2.40, ys1, 1.00, "STUCCO")
    p("s_win_reveal", 0.80, 0.02, 1.00, 2.40, 0.10, 2.40, "REVEAL")
    p("s_win_glass", 0.85, 0.03, 1.05, 2.35, 0.09, 2.35, "GLASS")
    p("rear_door", 3.45, 0.04, 0.05, 4.25, 0.14, 2.05, "WOOD_DARK")
    # south upper: slider x[1.60,4.00] + balcony projecting 1.20 past facade
    for i, (a, b) in enumerate(((0.15, 1.60), (4.00, 5.45))):
        p("su_pier%d" % i, a, ys0, 3.10, b, ys1, ROOF_Z, "STUCCO")
    p("su_lintel", 1.60, ys0, 5.45, 4.00, ys1, ROOF_Z, "STUCCO")
    p("su_slider", 1.60, 0.06, 3.15, 4.00, 0.14, 5.40, "GLASS")
    p("balcony_slab", 1.40, -1.20, 3.05, 4.20, 0.05, 3.20, "CONCRETE")
    p("balcony_rail", 1.45, -1.15, 3.20, 4.15, -1.13, 4.25, "GLASS")
    p("balcony_toprail", 1.42, -1.18, 4.25, 4.18, -1.10, 4.31, "METAL_DARK")
    return protos


def place_unit(protos, name, loc, rot_z):
    for pr in protos:
        linked(pr, name + "_" + pr.name[len("proto_"):], loc, "bld", rot_z)
