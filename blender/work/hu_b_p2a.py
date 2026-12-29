# =====================================================================
# PART 2a: exterior walls, partitions, doors, windows, garage door,
#          stair, guardrail, site (round-13 footprint: plot 8.8 x 17.6)
# =====================================================================
def box_rot(name, cx, cy, cz, sx, sy, sz, mat, ang_x=0.0, coll=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if ang_x:
        bmesh.ops.rotate(bm, cent=(0,0,0), matrix=Matrix.Rotation(ang_x, 3, 'X'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=bm.verts)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    (coll or C_HERO).objects.link(obj)
    return obj

# ---------------- exterior walls with real openings ----------------
# D20: walls OUTSIDE usable rects. North (street face y=0): garage sectional + UF N windows
wall("HUB_WALL_EXT_NORTH", 0.0, 0.0, 7.85, 0.20, 0.0, 5.90, M["stucco"], openings=[
    (0.85, -0.05, 0.00, 6.60, 0.25, 2.30),    # garage sectional door
    (1.20, -0.05, 3.90, 2.80, 0.25, 5.40),    # N_BED3
    (5.20, -0.05, 4.60, 6.80, 0.25, 5.40),    # N_BATH_F
])
# South (yard face y=14.20): stair win + slider + laundry door + UF S windows
wall("HUB_WALL_EXT_SOUTH", 0.0, 14.20, 7.85, 14.40, 0.0, 5.90, M["stucco"], openings=[
    (0.30, 14.15, 0.90, 0.90, 14.45, 2.40),   # stair window
    (2.00, 14.15, 0.00, 3.80, 14.45, 2.40),   # slider to yard
    (5.90, 14.15, 0.00, 6.80, 14.45, 2.10),   # laundry -> yard door
    (4.40, 14.15, 3.90, 6.40, 14.45, 5.40),   # S_MASTER
    (1.60, 14.15, 4.60, 2.80, 14.45, 5.40),   # S_MBATH high
])
# East straight face: one 0.20 wall 7.65..7.85 both floors (D21 alignment)
wall("HUB_WALL_EXT_E_G", 7.65, 0.0, 7.85, 14.40, 0.0, 2.70, M["stucco"], openings=[
    (7.60, 11.40, 0.00, 7.90, 12.30, 2.10),   # entry door -> corridor
    (7.60, 9.50, 1.50, 7.90, 10.10, 2.10),    # E_BATH_G high
])
wall("HUB_WALL_EXT_E_U", 7.65, 0.0, 7.85, 14.40, 3.00, 5.90, M["stucco"], openings=[
    (7.60, 10.90, 3.90, 7.90, 12.50, 5.40),   # E_MASTER
    (7.60, 5.40, 3.90, 7.90, 7.00, 5.40),     # E_BED2
])
# WEST = party wall, solid, built in p1 (no openings - row unit side).

# ---------------- ground floor partitions (0.10, outside usable rects) ----------------
wall("HUB_PARTITION_G_Y930", 0.20, 9.30, 7.65, 9.40, 0.0, 2.70, M["stucco"], openings=[
    (4.50, 9.25, 0.00, 5.40, 9.45, 2.10),     # garage -> house door (kitchen side)
])
wall("HUB_PARTITION_G_X570", 5.50, 9.40, 5.60, 14.20, 0.0, 2.70, M["stucco"], openings=[
    (5.45, 9.50, 0.00, 5.65, 10.30, 2.10),    # bath_g door
])
wall("HUB_PARTITION_G_Y1100", 5.60, 11.00, 7.65, 11.10, 0.0, 2.70, M["stucco"])
wall("HUB_PARTITION_G_Y1250", 5.60, 12.50, 7.65, 12.60, 0.0, 2.70, M["stucco"])


# ---------------- upper floor partitions (0.10, outside usable rects) ----------------
wall("HUB_PARTITION_U_Y990", 1.30, 9.90, 7.65, 10.00, 3.00, 5.70, M["stucco"], openings=[
    (5.40, 9.85, 3.00, 6.20, 10.05, 5.10),    # master door
])
wall("HUB_PARTITION_U_X260", 3.70, 10.00, 3.80, 14.20, 3.00, 5.70, M["stucco"], openings=[
    (3.65, 10.30, 3.00, 3.85, 11.10, 5.10),   # wic door (from master)
    (3.65, 12.70, 3.00, 3.85, 13.50, 5.10),   # mbath door (from master)
])
wall("HUB_PARTITION_U_Y1190", 1.30, 11.90, 3.70, 12.00, 3.00, 5.70, M["stucco"], openings=[
    (1.60, 11.85, 3.00, 2.40, 12.05, 5.10),   # mbath door (from wic)
])
# void east edge: solid wall on the SLAB side (centered would float over the cut)
wall("HUB_PARTITION_U_VOID_E", 1.20, 9.90, 1.30, 14.20, 3.00, 5.70, M["stucco"])
# single T-hall: bar y[8.40,9.90] + stem x[3.80,4.90]; stem mouth = FULL-WIDTH
# AIR (D17 ruling kept): wall only west + east of the mouth.
wall("HUB_PARTITION_U_Y830_W", 0.20, 8.30, 3.80, 8.40, 3.00, 5.70, M["stucco"], openings=[
    (1.80, 8.25, 3.00, 2.60, 8.45, 5.10),     # office door
])
wall("HUB_PARTITION_U_Y830_E", 4.90, 8.30, 7.65, 8.40, 3.00, 5.70, M["stucco"])
wall("HUB_PARTITION_U_Y480_W", 0.20, 4.80, 3.70, 4.90, 3.00, 5.70, M["stucco"], openings=[
    (1.80, 4.75, 3.00, 2.60, 4.95, 5.10),    # closet3 door (from bed3)
])
wall("HUB_PARTITION_U_Y620", 0.20, 6.10, 3.70, 6.20, 3.00, 5.70, M["stucco"])
wall("HUB_PARTITION_U_Y480_E", 4.90, 4.80, 7.65, 4.90, 3.00, 5.70, M["stucco"], openings=[
    (5.60, 4.75, 3.00, 6.40, 4.95, 5.10),     # closet4 door (from bed2)
])
wall("HUB_PARTITION_U_Y420_E", 5.00, 4.10, 7.65, 4.20, 3.00, 5.70, M["stucco"])
wall("HUB_PARTITION_U_X370", 3.70, 0.20, 3.80, 8.30, 3.00, 5.70, M["stucco"], openings=[
    (3.65, 3.60, 3.00, 3.85, 4.40, 5.10),     # bed3 door
])
wall("HUB_PARTITION_U_X490", 4.90, 0.20, 5.00, 8.30, 3.00, 5.70, M["stucco"], openings=[
    (4.85, 3.00, 3.00, 5.05, 3.80, 5.10),     # storage door (from hall stem)
    (4.85, 5.90, 3.00, 5.05, 6.70, 5.10),     # bed2 door
    (4.85, 0.60, 3.00, 5.05, 1.40, 5.10),     # bath_f door
])
wall("HUB_PARTITION_U_Y220", 4.90, 2.20, 7.65, 2.30, 3.00, 5.70, M["stucco"])

# interior partitions get their own mid-tone so wall junctions read
for _ob in bpy.data.objects:
    if _ob.name.startswith("HUB_PARTITION"):
        _ob.data.materials[0] = M["stucco_int"]

# ---------------- door units (frame + leaf) ----------------
def door_frame_leaf(name, axis, fixed, a, b, z0, z1, t_wall, mat_leaf, coll=None, kind="int"):
    """axis 'X': wall runs N-S at x=fixed..fixed+t; opening along y a..b.
       axis 'Y': wall runs E-W at y=fixed..fixed+t; opening along x a..b."""
    c = coll or C_HERO
    ft = 0.06  # frame face
    fd = min(t_wall, 0.12)
    if axis == "X":
        x0, x1 = fixed, fixed + t_wall
        xf0, xf1 = (x0 + x1) / 2 - fd/2, (x0 + x1) / 2 + fd/2
        box(name + "_JAMB1", xf0, a, z0, xf1, a+ft, z1, M["metal_b"], c)
        box(name + "_JAMB2", xf0, b-ft, z0, xf1, b, z1, M["metal_b"], c)
        box(name + "_HEAD", xf0, a, z1-ft, xf1, b, z1, M["metal_b"], c)
        if kind != "slide":
            box(name + "_LEAF", (x0+x1)/2-0.02, a+0.03, z0+0.01, (x0+x1)/2+0.02, b-0.03, z1-0.03, M[mat_leaf], c)
    else:
        y0, y1 = fixed, fixed + t_wall
        yf0, yf1 = (y0 + y1) / 2 - fd/2, (y0 + y1) / 2 + fd/2
        box(name + "_JAMB1", a, yf0, z0, a+ft, yf1, z1, M["metal_b"], c)
        box(name + "_JAMB2", b-ft, yf0, z0, b, yf1, z1, M["metal_b"], c)
        box(name + "_HEAD", a, yf0, z1-ft, b, yf1, z1, M["metal_b"], c)
        if kind != "slide":
            box(name + "_LEAF", a+0.03, (y0+y1)/2-0.02, z0+0.01, b-0.03, (y0+y1)/2+0.02, z1-0.03, M[mat_leaf], c)

# wall key -> (axis, fixed coord, thickness); matches p1 DOORS/WINDOWS wall keys
WALL_T = {
    "N": ("Y", 0.00, 0.20), "S": ("Y", 14.20, 0.20), "E": ("X", 7.65, 0.20),
    "Y930": ("Y", 9.30, 0.10), "Y1250": ("Y", 12.50, 0.10),
    "Y990": ("Y", 9.90, 0.10), "Y1190": ("Y", 11.90, 0.10), "Y480": ("Y", 4.80, 0.10),
    "Y830": ("Y", 8.30, 0.10),
    "X570": ("X", 5.50, 0.10), "X260": ("X", 3.70, 0.10),
    "X490": ("X", 4.90, 0.10), "X370": ("X", 3.70, 0.10),
}
for d in DOORS:
    ax, fx, t = WALL_T[d["wall"]]
    door_frame_leaf(d["name"], ax, fx, d["a"], d["b"], d["z0"], d["z1"], t, d["mat"], kind=d.get("kind", "int"))

# ---------------- windows (frame + glass + mullions) ----------------
def window_unit(name, axis, fixed, a0, a1, z0, z1, t_wall, kind="fixed", coll=None):
    c = coll or C_HERO
    ft = 0.05
    if axis == "X":
        x0, x1 = fixed, fixed + t_wall
        xc = (x0 + x1) / 2
        box(name + "_J1", xc-0.05, a0, z0, xc+0.05, a0+ft, z1, M["metal_b"], c)
        box(name + "_J2", xc-0.05, a1-ft, z0, xc+0.05, a1, z1, M["metal_b"], c)
        box(name + "_SILL", xc-0.05, a0, z0, xc+0.05, a1, z0+ft, M["metal_b"], c)
        box(name + "_HEAD", xc-0.05, a0, z1-ft, xc+0.05, a1, z1, M["metal_b"], c)
        box(name + "_GLASS", xc-0.012, a0+ft, z0+ft, xc+0.012, a1-ft, z1-ft, M["glass"], c)
        if kind == "slider":
            box(name + "_MULL", xc-0.04, (a0+a1)/2-0.03, z0, xc+0.04, (a0+a1)/2+0.03, z1, M["metal_b"], c)
    else:
        y0, y1 = fixed, fixed + t_wall
        yc = (y0 + y1) / 2
        box(name + "_J1", a0, yc-0.05, z0, a0+ft, yc+0.05, z1, M["metal_b"], c)
        box(name + "_J2", a1-ft, yc-0.05, z0, a1, yc+0.05, z1, M["metal_b"], c)
        box(name + "_SILL", a0, yc-0.05, z0, a1, yc+0.05, z0+ft, M["metal_b"], c)
        box(name + "_HEAD", a0, yc-0.05, z1-ft, a1, yc+0.05, z1, M["metal_b"], c)
        box(name + "_GLASS", a0+ft, yc-0.012, z0+ft, a1-ft, yc+0.012, z1-ft, M["glass"], c)
        if kind == "slider":
            box(name + "_MULL", (a0+a1)/2-0.03, yc-0.04, z0, (a0+a1)/2+0.03, yc+0.04, z1, M["metal_b"], c)
        elif kind == "fixed" and (a1-a0) > 1.6:
            box(name + "_MULL", (a0+a1)/2-0.025, yc-0.04, z0, (a0+a1)/2+0.025, yc+0.04, z1, M["metal_b"], c)

for wq in WINDOWS:
    ax, fx, t = WALL_T[wq["wall"]]
    window_unit(wq["name"], ax, fx, wq["a0"], wq["a1"], wq["z0"], wq["z1"], t, wq["kind"])

# ---------------- garage sectional door (north/street face) ----------------
gx0, gx1, gz1 = GARAGE_OPEN["a"], GARAGE_OPEN["b"], GARAGE_OPEN["z1"]
box("HUB_GARAGE_DOOR_FRAME_L", gx0-0.06, 0.00, 0.0, gx0, 0.20, gz1+0.06, M["metal_k"])
box("HUB_GARAGE_DOOR_FRAME_R", gx1, 0.00, 0.0, gx1+0.06, 0.20, gz1+0.06, M["metal_k"])
box("HUB_GARAGE_DOOR_FRAME_H", gx0, 0.00, gz1, gx1, 0.20, gz1+0.06, M["metal_k"])
_np = 4
for i in range(_np):
    za = gz1 * i / _np + 0.012
    zb = gz1 * (i+1) / _np - 0.012
    box("HUB_GARAGE_DOOR_PANEL_%d" % i, gx0+0.02, 0.03, za, gx1-0.02, 0.07, zb, M["conc_bf"])
box("HUB_GARAGE_DOOR_ACCENT", gx0+0.02, 0.02, gz1-0.14, gx1-0.02, 0.03, gz1-0.06, M["teak"])

# ---------------- stair (straight run, west wall, bottom S y=12.60 + 0.50 approach, climbs -Y) ----------------
td = ST["tread_d"]; yb = ST["y1"]; TOPS = ST_TOPS
for i in range(1, ST["treads"]+1):
    yt1 = yb - (i-1)*td; yt0 = yt1 - td
    zt = TOPS[i-1]
    box("HUB_FIX_STAIR_TREAD_%02d" % i, ST["x0"], yt0, zt-0.05, ST["x1"], yt1, zt, M["oak"])
# stringer cleat on west (party-wall side); climb toward -Y -> negative ang_x
_srun = ST["treads"] * td
_srise = TOPS[ST["treads"]-1]          # tread 14 top = 2.800 m
box_rot("HUB_FIX_STAIR_STRINGER", 0.23, yb - _srun/2, _srise/2 - 0.07,
        0.06, math.hypot(_srun, _srise)*1.02, 0.18, M["metal_k"],
        ang_x=-math.atan2(_srise, _srun))
# handrail east side: posts (standing ON the tread at their y) + sloped teak rail
hz0 = TOPS[0] + 0.95; hz1 = TOPS[ST["treads"]-1] + 0.95
for py in (12.28, 11.28, 10.28, 9.52):
    _ti = math.ceil((yb - py) / td - 1e-6)   # tread index the post stands on
    pz_base = TOPS[_ti-1]
    box("HUB_FIX_STAIR_POST_%.2f" % py, 1.145, py-0.02, pz_base, 1.185, py+0.02,
        hz0 + (hz1-hz0)*(yb-py)/(yb-ST["y0"]), M["metal_k"])
_r0 = ST["y1"]   # full-run rail; step-on from the 0.50 m south floor approach
_rrun = _srun - (yb - _r0)
_rz0 = hz0 + (hz1-hz0)*(yb-_r0)/(yb-ST["y0"])
box_rot("HUB_FIX_STAIR_HANDRAIL", 1.165, (_r0 + ST["y0"])/2, (_rz0+hz1)/2 + 0.03,
        0.05, math.hypot(_rrun, hz1-_rz0)*1.01, 0.06, M["teak"],
        ang_x=-math.atan2(hz1-_rz0, _rrun))

# ---------------- guardrail (void east edge, open segment only) ----------------
def guard(name, x0, y0, x1, y1, z_base=3.00, h=1.05, glass_mat=None):
    gm = glass_mat or M["glass"]
    box(name + "_GLASS", x0, y0, z_base+0.05, x1, y1, z_base+h-0.04, gm)
    box(name + "_RAIL", x0-0.01, y0-0.01, z_base+h-0.04, x1+0.01, y1+0.01, z_base+h, M["metal_k"])

guard("HUB_FIX_GUARD_VOID_E", 1.20, 9.40, 1.22, 10.40)

# ---------------- fixed built-ins: kitchen run + island (doubles as dining) ----------------
box("HUB_FIX_KIT_COUNTER", 1.50, 9.40, 0.00, 4.60, 10.00, 0.86, M["cabinet"])
box("HUB_FIX_KIT_TOP", 1.48, 9.38, 0.86, 4.62, 10.02, 0.90, M["quartz"])
box("HUB_FIX_ISLAND", 2.00, 11.20, 0.00, 3.60, 12.10, 0.86, M["cabinet"])
box("HUB_FIX_ISLAND_TOP", 1.96, 11.16, 0.86, 3.64, 12.14, 0.90, M["teak"])

# ---------------- site: plot 9.2 x 18.4, street at -Y ----------------
box("HUB_SITE_GROUND", -6.0, -7.0, -0.40, 15.5, 26.0, -0.25, M["grass"], C_HERO)
box("HUB_SITE_CORRIDOR", 7.85, 0.00, -0.30, 9.20, 14.40, -0.05, M["paver"])
box("HUB_SITE_YARD", 0.00, 14.40, -0.30, 9.20, 18.40, -0.05, M["grass"])
box("HUB_SITE_STREET", -6.0, -4.00, -0.30, 15.5, -1.50, -0.12, M["asphalt"])
box("HUB_SITE_CURB", -6.0, -1.50, -0.30, 15.5, -1.35, -0.05, M["conc_l"])
box("HUB_SITE_WALK_ENTRY", 7.85, -1.35, -0.30, 9.20, 0.00, -0.05, M["paver"])
box("HUB_SITE_APRON", 0.60, -1.35, -0.30, 6.85, 0.00, -0.05, M["paver"])
# yard tree (context; stays whole in dollhouse - TREE exempt)
cyl("HUB_SITE_TREE_TRUNK", 2.0, 17.6, -0.05, 1.6, 0.07, M["ipe"], seg=16)

def _canopy(name, x, y, z0, z1, r, mat, seed):
    import random as _rnd
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    _rnd.seed(seed)
    for v in bm.verts:
        v.co *= 1.0 + 0.16 * _rnd.uniform(-1.0, 1.0)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    ob.scale = (r, r, (z1 - z0) / 2.0)
    ob.location = (x, y, (z0 + z1) / 2.0)
    ob.data.materials.append(mat)
    C_HERO.objects.link(ob)
    return ob

_canopy("HUB_SITE_TREE_CANOPY", 2.0, 17.6, 1.5, 2.6, 0.75, M["foliage_d"], 7)

# ---------------- presentation pass: staging + lamps (user ruling: complete renders) ----------------
# great room: sofa east partition, coffee table, dining stools at island
box("HUB_FIX_SOFA_SEAT", 4.70, 11.50, 0.12, 5.35, 13.40, 0.42, M["uph"])
box("HUB_FIX_SOFA_BACK", 5.35, 11.50, 0.42, 5.50, 13.40, 0.78, M["uph"])
box("HUB_FIX_COFFEE_TOP", 3.90, 12.30, 0.30, 4.40, 13.20, 0.35, M["teak"])
box("HUB_FIX_COFFEE_PED", 4.05, 12.50, 0.00, 4.25, 13.00, 0.30, M["metal_k"])
cyl("HUB_FIX_STOOL_1", 3.85, 11.45, 0.00, 0.45, 0.17, M["ipe"])
cyl("HUB_FIX_STOOL_2", 3.85, 11.95, 0.00, 0.45, 0.17, M["ipe"])
# master bedroom
box("HUB_FIX_BED_M_BASE", 4.60, 12.20, 3.00, 6.40, 14.05, 3.35, M["ipe"])
box("HUB_FIX_BED_M_HEAD", 4.60, 14.05, 3.00, 6.40, 14.20, 3.90, M["ipe"])
box("HUB_FIX_BED_M_MATT", 4.65, 12.25, 3.35, 6.35, 14.00, 3.55, M["linen"])
box("HUB_FIX_BED_M_PIL1", 4.80, 13.60, 3.55, 5.55, 13.95, 3.70, M["linen"])
box("HUB_FIX_BED_M_PIL2", 5.65, 13.60, 3.55, 6.40, 13.95, 3.70, M["linen"])
# bedroom 2
box("HUB_FIX_BED_2_BASE", 5.60, 6.00, 3.00, 7.00, 7.90, 3.35, M["ipe"])
box("HUB_FIX_BED_2_HEAD", 5.60, 7.90, 3.00, 7.00, 8.05, 3.80, M["ipe"])
box("HUB_FIX_BED_2_MATT", 5.65, 6.05, 3.35, 6.95, 7.90, 3.55, M["linen"])
box("HUB_FIX_BED_2_PIL", 5.85, 7.50, 3.55, 6.75, 7.85, 3.70, M["linen"])
# bedroom 3
box("HUB_FIX_BED_3_BASE", 1.10, 1.20, 3.00, 2.50, 3.10, 3.35, M["ipe"])
box("HUB_FIX_BED_3_HEAD", 1.10, 3.10, 3.00, 2.50, 3.25, 3.80, M["ipe"])
box("HUB_FIX_BED_3_MATT", 1.15, 1.25, 3.35, 2.45, 3.10, 3.55, M["linen"])
box("HUB_FIX_BED_3_PIL", 1.25, 2.70, 3.55, 2.35, 3.05, 3.70, M["linen"])
# garage cars (2): body + glass cabin + roof + 24-seg cylinder wheels
def _wheel(name, cx, cy, cz, r, w, mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=w)
    for v in bm.verts:                      # axis Z -> X
        _x, _y, _z = v.co
        v.co = (_z, _y, -_x)
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=bm.verts)
    bm.to_mesh(mesh); bm.free()
    ob = bpy.data.objects.new(name, mesh)
    ob.data.materials.append(mat)
    C_HERO.objects.link(ob)
    return ob

for _cx in (0.20, 4.45):
    _bx0, _bx1 = 0.70+_cx, 2.50+_cx
    box("HUB_FIX_CAR_BODY_%d" % _cx, _bx0, 2.20, 0.35, _bx1, 6.60, 0.95, M["car"])
    box("HUB_FIX_CAR_CAB_%d" % _cx, _bx0+0.15, 3.40, 0.95, _bx1-0.15, 5.10, 1.40, M["glass"])
    box("HUB_FIX_CAR_ROOF_%d" % _cx, _bx0+0.10, 3.75, 1.40, _bx1-0.10, 4.75, 1.46, M["car"])
    for _wx in (_bx0+0.10, _bx1-0.10):
        for _wy in (2.75, 5.65):
            _wheel("HUB_FIX_CAR_W_%.2f_%.2f" % (_wx, _wy), _wx, _wy, 0.33, 0.33, 0.24, M["metal_k"])
# laundry machines + yard clothesline
box("HUB_FIX_WASHER", 7.10, 12.70, 0.00, 7.65, 13.25, 0.85, M["appl"])
box("HUB_FIX_DRYER", 7.10, 13.35, 0.00, 7.65, 13.90, 0.85, M["appl"])
cyl("HUB_FIX_LINE_POST_1", 5.00, 15.60, 0.00, 1.75, 0.03, M["metal_k"])
cyl("HUB_FIX_LINE_POST_2", 5.00, 17.00, 0.00, 1.75, 0.03, M["metal_k"])
box("HUB_FIX_LINE", 4.98, 15.60, 1.70, 5.02, 17.00, 1.74, M["white_p"])
# baths: vanities + sanitary
box("HUB_FIX_VAN_G", 6.50, 9.50, 0.00, 7.60, 10.05, 0.82, M["cabinet"])
box("HUB_FIX_VAN_G_TOP", 6.48, 9.48, 0.82, 7.62, 10.07, 0.86, M["quartz"])
box("HUB_FIX_WC_G", 5.90, 10.50, 0.00, 6.35, 10.95, 0.42, M["porcel"])
box("HUB_FIX_VAN_M", 1.30, 12.10, 3.00, 2.50, 12.65, 3.82, M["cabinet"])
box("HUB_FIX_VAN_M_TOP", 1.28, 12.08, 3.82, 2.52, 12.67, 3.86, M["quartz"])
box("HUB_FIX_SHWR_M", 1.30, 13.60, 3.00, 2.10, 14.15, 3.06, M["porcel"])
box("HUB_FIX_VAN_F", 5.00, 1.25, 3.00, 6.20, 1.75, 3.82, M["cabinet"])
box("HUB_FIX_VAN_F_TOP", 4.98, 1.23, 3.82, 6.22, 1.77, 3.86, M["quartz"])
box("HUB_FIX_TUB_F", 6.50, 0.35, 3.00, 7.60, 1.10, 3.55, M["porcel"])
# lamp discs (GF z2.56 / UF z5.56)
for _lx, _ly, _lz in ((3.60,11.60,2.56),(6.80,11.80,2.56),(6.80,10.20,2.56),(6.80,13.30,2.56),
                      (2.20,4.70,2.56),(5.90,5.10,2.56),(4.60,12.40,5.56),(6.50,6.60,5.56),
                      (1.90,2.40,5.56),(4.60,10.10,5.56),(4.10,8.90,5.56)):
    cyl("HUB_LMP_%.1f_%.1f" % (_lx, _ly), _lx, _ly, _lz, _lz+0.04, 0.16, M["lamp"], seg=24)
