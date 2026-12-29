# -*- coding: utf-8 -*-
"""site_b_build.py â€” Option B (condo townhomes) site skeleton v03 (40-unit re-layout).

Run headless:
  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background ^
    "C:\\Users\\kenic\\Documents\\realestate\\blender\\master_opt_B_condo.blend" ^
    --python "C:\\Users\\kenic\\Documents\\realestate\\blender\\orchestrator\\site_b_build.py"

Idempotent. Writes docs/site_b_metrics.json + renders/preview/site_b_*.png.
Meters; plot SW corner (0,0,0); +X east, +Y north, +Z up. docs/feasibility_brief.md Â§2.
Layout v03: plot 172 x 76 (enlarged east+north, user-authorized); 2 twin row-bands x 2 rows x
10 bays x 2 floors = 40 units; module 7.85 x 14.40 (hero B verified). Hero B slot FIXED at
(101.375, 20) = east band / row2 / bay 2, excluded from row massing at source (export script
+ viewer walk-map depend on the coords). 4 m private backyard strips behind each row; spine
promenade between rows; amenity core in rear (south) strip. Coverage ~34.6% (<= 35% target).
Palette ruling (user 2026-12-28): no plain whites â€” M_STUCCO/M_CONCRETE/M_PAVING off-whites.
"""
import bpy, json, math, os

ROOT = r"C:\Users\kenic\Documents\realestate"
DO_RENDER = os.environ.get("SITE_QUICK", "0") != "1"

# ---------------------------------------------------------------- constants
YS = -4.0                  # R58: plot extended 4 m south (user: expand whatever needs expanding)
PLOT_W, PLOT_D = 196.0, 100.6           # 196 x (YS..96.6): rear strip now fits pool + chairs + sidewalk
                                          # needs 92 m rows x 2 bands; 1.89 ha
MW, MD = 9.20, 14.40                     # bay pitch = body 7.85 + 1.35 side green corridor (hero B schedule)
BODY = 7.85                              # unit body width (hero B verified); corridor = MW - BODY = 1.35
UNITS_PER_ROW = 10                       # 40 units = 2 bands x 10 bays x 2 floors
ROW_L = MW * UNITS_PER_ROW               # 92.0
F2F = 3.00                               # floor-to-floor (hero B)
ROOF_Z = 2 * F2F                         # 6.0; parapet top = ROOF_Z + 0.65 = 6.65
HERO_SLOT = (117.575, 20.0, 126.775, 34.4)  # east band / row2 / bay2 @ 9.2 pitch; export + viewer walkmap follow
HERO_BAND, HERO_ROW_NAME, HERO_BAY = 1, "R2", 2   # excluded from massing
BANDS = [(1.175, 93.175), (99.175, 191.175)]     # x ranges of the two bands (10 bays each)
CONN_ROAD = (93.175, 10.0, 99.175, 72.0)         # N-S connector road (lane2 -> lane1, through spine)
Y = dict(front=(72.0, 78.0), lane1=(66.0, 72.0), row1=(47.6, 62.0),
         spine=(34.4, 47.6), row2=(20.0, 34.4), lane2=(10.0, 16.0), rear=(0.0, 10.0))
STRIP2 = (16.0, 20.0)   # row2 private backyard strip (4 m, garage side)
STRIP1 = (62.0, 66.0)   # row1 private backyard strip (4 m, garage side)
# R54 relayout (user: pool east, 2 ranchos each side, chairs W/E/S, gym+cow east):
# rear strip west->east = visitor 4..24 | W ranchos | deck 38..64 | E ranchos | dog | gym | cow
# R57 (user): pool read as sitting on lane2 and lane2 had no sidewalk. Rear strip
# y0..10 re-cut: chair band y0.5..2.4 + coping/water y2.65..7.85 inside deck
# y0.4..8.1; 1.5 m sidewalk y8.1..9.6 between deck and lane2 (y10..16); grass
# y9.6..10. Dog/pavilions pulled back to y<=7.9 so nothing crosses the sidewalk.
POOL = (41.0, -1.35, 61.0, 5.65)       # water 20 x 7 restored on the expanded strip
POOL_DECK = (38.0, -3.6, 64.0, 8.1)
RANCHO_C = [(27.5, 5.5), (34.5, 5.5), (67.5, 5.5), (74.5, 5.5)]   # 2 west + 2 east of the pool
DOG = (79.0, -3.2, 89.0, 3.9)          # shifted east + south band; clear of sidewalk
PAVIL_GYM = (92.0, 2.1, 102.0, 7.9)
PAVIL_COW = (105.0, 2.1, 115.0, 7.9)
VISITOR = (4.0, 2.0, 24.0, 7.0)   # R48: 8 stalls in one aligned row (6 std + 2 ADA teal); was 4+2 split rects = 6 built
ADA = (14.0, 2.0, 19.0, 7.0)      # superseded by VISITOR row (kept for reference)

ROADS = [(0.0, 73.5, 196.0, 79.5),                      # front street 6 m (entry from north); R48: +1.5 N to open the spec 1.5 m sidewalk vs lane1
         CONN_ROAD,
         (1.175, 66.0, 93.175, 72.0), (99.175, 66.0, 191.175, 72.0),   # lane 1 (6 m)
         (1.175, 10.0, 93.175, 16.0), (99.175, 10.0, 191.175, 16.0)]   # lane 2 (6 m)
PATHS = [(1.175, 40.3, 93.175, 41.8), (99.175, 40.3, 191.175, 41.8),  # spine paths W/E
         (93.175, 40.3, 99.175, 41.8),                                 # crossing over connector
         (8.0, 7.0, 9.5, 10.0), (36.4, 7.6, 37.9, 9.6), (89.5, 5.25, 91.0, 6.75),  # amenity links (R58: west link ends at the sidewalk)
         (94.0, 79.5, 100.0, 96.6)]  # entry drive north edge -> front street (R48: starts at shifted front-street edge)

# ---------------------------------------------------------------- helpers
def srgb(hex6):
    h = hex6.lstrip("#"); out = []
    for i in (0, 2, 4):
        c = int(h[i:i+2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)

MAT_DEFS = {
    # User ruling 2026-12-28: no plain whites â€” off-white stucco/concrete/paving; other hexes as-is.
    "M_STUCCO": ("E8DCC8", 0.85, 0.0, 1.0), "M_CONCRETE": ("CFC9BC", 0.80, 0.0, 1.0),
    "M_CONC_DARK": ("C6C0B3", 0.80, 0.0, 1.0), "M_TEAK": ("B08356", 0.55, 0.0, 1.0),
    "M_WOOD_DARK": ("4F3A2A", 0.60, 0.0, 1.0), "M_GRASS": ("4C7C4A", 0.95, 0.0, 1.0),
    "M_FOLIAGE": ("2E5D3A", 0.90, 0.0, 1.0), "M_FOLIAGE2": ("3F7349", 0.90, 0.0, 1.0),
    "M_ASPHALT": ("6E6A63", 0.90, 0.0, 1.0),
    "M_PAVING": ("A39B8D", 0.85, 0.0, 1.0), "M_WATER": ("45B3A8", 0.08, 0.0, 0.85),
    "M_POOL_BASIN": ("1E6E68", 0.40, 0.0, 1.0), "M_GLASS": ("E8F1EC", 0.05, 0.0, 0.22),
    "M_REVEAL": ("2A2E33", 0.70, 0.0, 1.0), "M_METAL_DARK": ("3E3226", 0.40, 0.85, 1.0),
    "M_METAL_MID": ("8A8F94", 0.45, 0.60, 1.0),   # R45: PTAR fence, matches site A
    "M_WHITE_LINE": ("F5F2EA", 0.70, 0.0, 1.0), "M_ACCENT_TEAL": ("147D6F", 0.60, 0.0, 1.0),
    "M_ACCENT_AMBER": ("D9903F", 0.60, 0.0, 1.0), "M_ROOF_GRAVEL": ("9C968C", 0.95, 0.0, 1.0),
    "M_HEDGE": ("2E5D3A", 0.95, 0.0, 1.0), "M_GARAGE_DOOR": ("D8D2C6", 0.60, 0.0, 1.0),
}
_mats = {}
def M(name):
    if name in _mats: return _mats[name]
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes.get("Principled BSDF")
    if b is not None:
        hx, r, m, a = MAT_DEFS[name]
        b.inputs["Base Color"].default_value = (*srgb(hx), 1.0)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        if a < 1.0:
            b.inputs["Alpha"].default_value = a
            try: mat.surface_render_method = "BLENDED"
            except Exception:
                try: mat.blend_method = "BLEND"
                except Exception: pass
    _mats[name] = mat
    return mat

def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

C = {k: coll(v) for k, v in {
    "site": "00_Site_Terrain_Roads", "park": "01_Parking_Allocation",
    "amen1": "02_Amenities_Pool_Ranchos", "amen2": "03_Amenities_Gym_Cowork_DogPark",
    "bld": "04_Buildings_Shells_Instanced", "light": "06_Lighting_Cameras",
    "bp": "07_Blueprint_Helpers"}.items()}

BUILD_FOOT, PAVE_FOOT = [], []
def rect_area(r): return (r[2] - r[0]) * (r[3] - r[1])
def reg_build(r, c): BUILD_FOOT.append((r, c))
def reg_pave(r): PAVE_FOOT.append(r)

def box(name, x0, y0, z0, x1, y1, z1, mat, ckey):
    me = bpy.data.meshes.new(name)
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me.from_pydata(v, [], f); me.update()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(M(mat))
    C[ckey].objects.link(ob)
    return ob

def plane(name, x0, y0, x1, y1, z, mat, ckey):
    return box(name, x0, y0, z - 0.01, x1, y1, z, mat, ckey)

def linked(src, name, loc, ckey, rot_z=0.0):
    ob = src.copy(); ob.name = name; ob.location = loc
    ob.rotation_euler = (0.0, 0.0, rot_z)
    ob.hide_render = False; ob.hide_viewport = False
    C[ckey].objects.link(ob)
    return ob

# ---------------------------------------------------------------- clear
for ckey in ("site", "park", "amen1", "amen2", "bld", "light", "bp"):
    for ob in list(C[ckey].objects):
        bpy.data.objects.remove(ob, do_unlink=True)
for me in list(bpy.data.meshes):
    if me.users == 0: bpy.data.meshes.remove(me)

# ---------------------------------------------------------------- terrain (pool hole)
terr = [(0, YS, PLOT_W, POOL[1]), (0, POOL[1], POOL[0], POOL[3]),
        (POOL[2], POOL[1], PLOT_W, POOL[3]), (0, POOL[3], PLOT_W, PLOT_D)]
for i, (x0, y0, x1, y1) in enumerate(terr):
    box("SITE_TERRAIN_%d" % i, x0, y0, -0.5, x1, y1, 0.0, "M_GRASS", "site")
box("POOL_BASIN_FLOOR", POOL[0], POOL[1], -1.45, POOL[2], POOL[3], -1.30, "M_POOL_BASIN", "amen1")
for n, (x0, y0, x1, y1) in enumerate([(POOL[0]-0.15, POOL[1]-0.15, POOL[0], POOL[3]+0.15),
                                      (POOL[2], POOL[1]-0.15, POOL[2]+0.15, POOL[3]+0.15),
                                      (POOL[0], POOL[1]-0.15, POOL[2], POOL[1]),
                                      (POOL[0], POOL[3], POOL[2], POOL[3]+0.15)]):
    box("POOL_BASIN_WALL%d" % n, x0, y0, -1.45, x1, y1, 0.0, "M_POOL_BASIN", "amen1")

# ---------------------------------------------------------------- roads / paths
for i, r in enumerate(ROADS):
    plane("RD_%02d" % i, *r, 0.02, "M_ASPHALT", "site"); reg_pave(r)
for i, r in enumerate(PATHS):
    plane("PTH_%02d" % i, *r, 0.04, "M_PAVING", "site"); reg_pave(r)
# R48: spec sidewalk 1.5 m between front street and lane 1 (brief §roads: sidewalks 1.5 m)
plane("SW_FRONT_00", 0.0, 72.0, 196.0, 73.5, 0.045, "M_PAVING", "site"); reg_pave((0.0, 72.0, 196.0, 73.5))
# R57: 1.5 m sidewalks on both sides of lane2 (user: "there is no sidewalk")
# R59: north band continuous (CONN_ROAD starts at y10, so y8.1..9.6 has no road
# crossing - the gap read as a missing chunk in front of the gym); south band
# keeps the CONN crossing gap.
plane("SW_LANE2_N_0", 1.175, 8.1, 191.175, 9.6, 0.045, "M_PAVING", "site")
reg_pave((1.175, 8.1, 191.175, 9.6))
for _sw, (sx0, sx1) in enumerate(((1.175, 93.175), (99.175, 191.175))):
    plane("SW_LANE2_S_%d" % _sw, sx0, 16.0, sx1, 17.5, 0.045, "M_PAVING", "site")
    reg_pave((sx0, 16.0, sx1, 17.5))

# ---------------------------------------------------------------- private backyard strips (4 m)
for bi, (bx0, bx1) in enumerate(BANDS):
    for nm, (sy0, sy1) in (("2", STRIP2), ("1", STRIP1)):
        reg_pave((bx0, sy0, bx1, sy1))
        plane("STRIP_%s%d" % (nm, bi), bx0, sy0, bx1, sy1, 0.02, "M_GRASS", "site")

# ---------------------------------------------------------------- townhome rows
def unit_prototypes():
    protos = []
    def p(nm, x0, y0, z0, x1, y1, z1, mat):
        ob = box(nm, x0, y0, z0, x1, y1, z1, mat, "bld")
        ob.hide_render = True; ob.hide_viewport = True
        protos.append(ob)
    # --- north (garage/street) facade at y=MD ; 28-Dec: row facades matched to the
    # hero-B design - full-width 2-car sectional door x[0.715,6.875] (2.35 high) with
    # accent band; the entry door moved to the corridor-side wall (see place_unit).
    p("U_N_PIER1", 0.10, MD-0.20, 0, 0.715, MD, F2F, "M_STUCCO")
    p("U_N_PIER2", 6.875, MD-0.20, 0, 7.30, MD, F2F, "M_STUCCO")
    p("U_N_LINT_G", 0.715, MD-0.20, 2.42, 6.875, MD, F2F, "M_STUCCO")
    p("U_N_GARAGE", 0.715, MD-0.16, 0.07, 6.875, MD-0.06, 2.35, "M_GARAGE_DOOR")
    p("U_N_GAR_ACC", 0.715, MD-0.18, 2.22, 6.875, MD-0.10, 2.30, "M_METAL_DARK")
    p("U_N_TRIM_H", 0.715, MD-0.20, 2.35, 6.875, MD, 2.42, "M_CONCRETE")
    # upper floor north: windows x[1.0,2.4] & x[4.8,6.2], z[4.0,5.5]
    p("U_NU_PIER1", 0.10, MD-0.20, F2F, 1.00, MD, ROOF_Z, "M_STUCCO")
    p("U_NU_PIER2", 2.40, MD-0.20, F2F, 4.80, MD, ROOF_Z, "M_STUCCO")
    p("U_NU_PIER3", 6.20, MD-0.20, F2F, 7.30, MD, ROOF_Z, "M_STUCCO")
    for i, wx in enumerate((1.0, 4.8)):
        p("U_NU_SPN%d" % i, wx, MD-0.20, F2F, wx+1.4, MD, 4.00, "M_STUCCO")
        p("U_NU_LINT%d" % i, wx, MD-0.20, 5.50, wx+1.4, MD, ROOF_Z, "M_STUCCO")
        p("U_NU_REV%d" % i, wx, MD-0.10, 4.00, wx+1.4, MD-0.02, 5.50, "M_REVEAL")
        p("U_NU_GLS%d" % i, wx+0.05, MD-0.08, 4.05, wx+1.35, MD-0.05, 5.45, "M_GLASS")
    # --- south (patio/spine) facade at y=0 ; 28-Dec: hero-B design - great-room slider
    # x[2.045,3.745] + laundry-yard door x[5.925,6.765]
    p("U_S_PIER1", 0.10, 0.0, 0, 1.995, 0.20, F2F, "M_STUCCO")
    p("U_S_PIER2", 3.795, 0.0, 0, 5.895, 0.20, F2F, "M_STUCCO")
    p("U_S_PIER3", 6.795, 0.0, 0, 7.30, 0.20, F2F, "M_STUCCO")
    p("U_S_LINT_S", 1.995, 0.0, 2.46, 3.795, 0.20, F2F, "M_STUCCO")
    p("U_S_LINT_D", 5.895, 0.0, 2.16, 6.795, 0.20, F2F, "M_STUCCO")
    p("U_S_SILL", 1.995, 0.0, 0.06, 3.795, 0.20, 0.11, "M_CONCRETE")
    p("U_S_J1", 1.995, 0.0, 0.06, 2.045, 0.20, 2.46, "M_METAL_DARK")
    p("U_S_J2", 3.745, 0.0, 0.06, 3.795, 0.20, 2.46, "M_METAL_DARK")
    p("U_S_MULL", 2.865, 0.0, 0.06, 2.925, 0.20, 2.46, "M_METAL_DARK")
    p("U_S_GLS", 2.045, 0.05, 0.11, 3.745, 0.08, 2.41, "M_GLASS")
    p("U_S_YDLEAF", 5.925, 0.04, 0.07, 6.765, 0.14, 2.13, "M_WOOD_DARK")
    p("U_S_YDJ1", 5.895, 0.0, 0.06, 5.955, 0.20, 2.16, "M_STUCCO")
    p("U_S_YDJ2", 6.735, 0.0, 0.06, 6.795, 0.20, 2.16, "M_STUCCO")
    # upper south: slider x[2.3,4.9] z[3.15,5.45] + balcony
    p("U_SU_PIER1", 0.10, 0.0, F2F, 2.30, 0.20, ROOF_Z, "M_STUCCO")
    p("U_SU_PIER2", 4.90, 0.0, F2F, 7.30, 0.20, ROOF_Z, "M_STUCCO")
    p("U_SU_LINT", 2.30, 0.0, 5.45, 4.90, 0.20, ROOF_Z, "M_STUCCO")
    p("U_SU_GLS", 2.30, 0.05, F2F, 4.90, 0.08, 5.45, "M_GLASS")
    p("U_BALC_SLAB", 2.00, -1.20, 3.05, 5.20, 0.05, 3.20, "M_CONCRETE")
    p("U_BALC_RAIL", 2.00, -1.15, 3.20, 5.20, -1.13, 4.25, "M_GLASS")
    p("U_BALC_TOP", 2.00, -1.18, 4.25, 5.20, -1.10, 4.31, "M_METAL_DARK")
    return protos

protos = unit_prototypes()

def place_unit(row_x0, row_y0, i, mirror, tag):
    """mirror=False: garage faces +Y (row1). mirror=True: rot 180 (row2).
    tag = "<row><band>" (e.g. R21): keeps names unique across bands and clear of the
    export script's interim purge prefixes (U_M_2_*, PARTY_R21_02/03, ROOF_R21)."""
    ux = row_x0 + i * MW
    # 28-Dec ruling: the 1.35 m side corridor stays on the SAME site side (east of body)
    # for every row - mirrored rows pivot about the body's east edge so rot-180 does not
    # flip the corridor into the neighbour bay.
    if mirror:
        loc = (ux + BODY, row_y0 + MD, 0.0)
        rot = math.pi
    else:
        loc = (ux, row_y0, 0.0)
        rot = 0.0
    bx0 = ux
    for p in protos:
        linked(p, "U_%s_%s_%02d" % ("M" if mirror else "N", tag, i), loc, "bld", rot)
    # side walls close the box E/W (party walls deleted 28-Dec; the corridor is outside
    # them). 28-Dec: the corridor-side (east) wall carries the entry opening - hero-B
    # design puts the entry on the side-corridor wall, not the street facade.
    e0, e1 = (row_y0 + 11.43, row_y0 + 12.27) if mirror else (row_y0 + 2.13, row_y0 + 2.97)
    box("U_SW_%s_%02d" % (tag, i), bx0, row_y0, 0.0, bx0 + 0.20, row_y0 + MD, ROOF_Z, "M_STUCCO", "bld")
    box("U_EW_A_%s_%02d" % (tag, i), bx0 + BODY - 0.20, row_y0, 0.0, bx0 + BODY, e0, ROOF_Z, "M_STUCCO", "bld")
    box("U_EW_B_%s_%02d" % (tag, i), bx0 + BODY - 0.20, e1, 0.0, bx0 + BODY, row_y0 + MD, ROOF_Z, "M_STUCCO", "bld")
    box("U_ENTRY_LEAF_%s_%02d" % (tag, i), bx0 + BODY - 0.115, e0, 0.07, bx0 + BODY - 0.085, e1, 2.13, "M_WOOD_DARK", "bld")

row_defs = []
for bi, (bx0, bx1) in enumerate(BANDS):
    for row_name, ry0, ry1, mirror in (("R1", Y["row1"][0], Y["row1"][1], False),
                                       ("R2", Y["row2"][0], Y["row2"][1], True)):
        tag = "%s%d" % (row_name, bi)
        row_defs.append((bi, row_name, bx0, ry0, ry1, mirror))
        rx0 = bx0                      # band width == row length exactly (10 bays)
        rx1 = rx0 + ROW_L
        hero_row = (bi == HERO_BAND and row_name == HERO_ROW_NAME)
        # 28-Dec re-lay: party walls DELETED â€” the 1.35 m side green corridor separates every
        # pair of bodies (user ruling: units must not touch; hero schedule corridor on one side).
        # roof: per-unit cap over the BODY only, flush edges; the 1.35 m gap stays open sky/green.
        for i in range(UNITS_PER_ROW):
            if hero_row and i == HERO_BAY:
                continue
            cx0 = rx0 + i * MW   # cap over the BODY (body now always at bay west after pivot fix)
            cx1 = cx0 + BODY
            box("ROOF_%s_CAP%02d" % (tag, i), cx0, ry0 - 0.45, ROOF_Z, cx1,
                ry1 + 0.45, ROOF_Z + 0.25, "M_CONCRETE", "bld")
            box("ROOF_%s_FAS%02d" % (tag, i), cx0, ry0 - 0.45, ROOF_Z - 0.10, cx1,
                ry1 + 0.45, ROOF_Z, "M_WOOD_DARK", "bld")
            plane("ROOF_G_%s_%02d" % (tag, i), cx0 + 0.15, ry0 + 0.15, cx1 - 0.15, ry1 - 0.15,
                  ROOF_Z + 0.27, "M_ROOF_GRAVEL", "bld")
        # units + aprons + entry walks (hero bay keeps apron/walk/garden: paths, not massing)
        strip = STRIP2 if mirror else STRIP1
        for i in range(UNITS_PER_ROW):
            gx = rx0 + i * MW
            # side green corridor (hero schedule: 1.35 m on one side of every body; E for
            # garage-north rows, W for mirrored rows) â€” the seam that keeps units apart
            if not (hero_row and i == HERO_BAY):
                plane("COR_%s_%02d" % (tag, i), gx + BODY, ry0, gx + MW, ry1, 0.02, "M_GRASS", "site")
            if not (hero_row and i == HERO_BAY):
                place_unit(rx0, ry0, i, mirror, tag)
            if mirror:  # garage faces south (y=ry0) onto strip; entry faces north (spine)
                # 28-Dec facade match: apron spans the full-width garage door; the hero
                # bay is un-mirrored, so its door/yard/garden sit at the N-frame x spans.
                h = hero_row and i == HERO_BAY
                d0, d1 = (gx + 0.715, gx + 6.875) if h else (gx + 0.975, gx + 7.135)
                reg_pave((d0, ry0 - 0.8, d1, ry0))
                plane("APR_%s_%02d" % (tag, i), d0, ry0 - 0.8, d1, ry0, 0.03,
                      "M_PAVING", "site")
                plane("WKW_%s_%02d" % (tag, i), gx + 6.55, ry1, gx + 7.85, ry1 + 2.2, 0.03,
                      "M_PAVING", "site")
                g0, g1 = (gx + 0.9, gx + 3.5) if h else (gx + 4.35, gx + 6.95)
                box("GDN_%s_%02d" % (tag, i), g0, strip[0] + 0.4, 0.02, g1, strip[1] - 1.0,
                    0.045, "M_GRASS", "site")
                if h:
                    plane("BK_PATIO_%s_%02d" % (tag, i), gx + 5.3, strip[0] + 0.4, gx + 7.35,
                          strip[0] + 2.6, 0.03, "M_CONCRETE", "site")
                if not (hero_row and i == HERO_BAY):
                    # private entry-side yard (entry faces S/spine): lawn + patio + hedge at walk edge
                    plane("YD_LAWN_%s_%02d" % (tag, i), gx + 0.3, 41.85, gx + 7.55, ry0 - 0.5,
                          0.02, "M_GRASS", "site")
                    plane("YD_PATIO_%s_%02d" % (tag, i), gx + 2.0, ry0 - 3.05, gx + 6.8, ry0 - 0.5,
                          0.025, "M_CONCRETE", "site")
                    box("YD_HEDGE_%s_%02d" % (tag, i), gx + 0.3, 41.85, 0.0, gx + 7.55, 42.25, 0.8,
                        "M_HEDGE", "site")
                    # backyard patio at the yard door (locked 4 m backyard strip = grass)
                    plane("BK_PATIO_%s_%02d" % (tag, i), gx + 0.45, strip[0] + 0.4, gx + 2.55,
                          strip[0] + 2.6, 0.03, "M_CONCRETE", "site")
            else:       # garage faces north (y=ry1) onto strip; entry faces south (spine)
                reg_pave((gx + 0.715, ry1, gx + 6.875, ry1 + 0.8))
                plane("APR_%s_%02d" % (tag, i), gx + 0.715, ry1, gx + 6.875, ry1 + 0.8, 0.03,
                      "M_PAVING", "site")
                plane("WKW_%s_%02d" % (tag, i), gx + 6.55, ry0 - 2.2, gx + 7.85, ry0, 0.03,
                      "M_PAVING", "site")
                box("GDN_%s_%02d" % (tag, i), gx + 0.9, strip[0] + 0.4, 0.02, gx + 3.5, strip[1] - 0.6,
                    0.045, "M_GRASS", "site")
                if not (hero_row and i == HERO_BAY):
                    # private entry-side yard (entry faces N/spine): lawn + patio + hedge at walk edge
                    plane("YD_LAWN_%s_%02d" % (tag, i), gx + 0.3, ry1 + 0.45, gx + 7.55, 40.25,
                          0.02, "M_GRASS", "site")
                    plane("YD_PATIO_%s_%02d" % (tag, i), gx + 2.0, ry1 + 0.45, gx + 6.8, ry1 + 3.05,
                          0.025, "M_CONCRETE", "site")
                    box("YD_HEDGE_%s_%02d" % (tag, i), gx + 0.3, 39.85, 0.0, gx + 7.55, 40.25, 0.8,
                        "M_HEDGE", "site")
                    # backyard patio at the yard door (locked 4 m backyard strip = grass)
                    plane("BK_PATIO_%s_%02d" % (tag, i), gx + 5.3, strip[1] - 2.6, gx + 7.35,
                          strip[1] - 0.4, 0.03, "M_CONCRETE", "site")
        reg_build((rx0, ry0, rx1, ry1), "homes_row")
for p in protos:
    bpy.data.objects.remove(p, do_unlink=True)

# ---------------------------------------------------------------- spine gardens
import bmesh
spn_can_me = bpy.data.meshes.new("SPN_CAN_PROTO")
_bms = bmesh.new(); bmesh.ops.create_uvsphere(_bms, u_segments=12, v_segments=8, radius=1.5)
_bms.to_mesh(spn_can_me); _bms.free()
spn_can = bpy.data.objects.new("SPN_CAN_PROTO", spn_can_me)
spn_can.data.materials.append(M("M_FOLIAGE")); C["site"].objects.link(spn_can)
spn_can.hide_render = True; spn_can.hide_viewport = True
for bi, (bx0, bx1) in enumerate(BANDS):
    for i, tx in enumerate(range(int(bx0) + 6, int(bx1) - 4, 10)):
        box("SPN_TREE%d_%d" % (bi, i), tx - 0.09, 44.0 - 0.09, 0, tx + 0.09, 44.0 + 0.09, 2.6,
            "M_WOOD_DARK", "site")
        sc = linked(spn_can, "SPN_CAN%d_%d" % (bi, i), (tx, 44.0, 3.5), "site")
        sc.scale = (1.0, 1.0, 0.85)
    for i, bx in enumerate(range(int(bx0) + 10, int(bx1) - 8, 18)):
        box("SPN_BENCH%d_%d" % (bi, i), bx, 37.5, 0.04, bx + 1.8, 38.0, 0.5, "M_TEAK", "site")
bpy.data.objects.remove(spn_can, do_unlink=True)

# ---------------------------------------------------------------- visitor / ADA
# R48: one aligned row of 8 stalls (brief: visitor 4 + ADA 2 = 6 was built; plan/BOQ say 8):
# 6 std paving + 2 ADA teal, both bay lines on every stall so the row reads aligned.
for i in range(8):
    sx = VISITOR[0] + i * 2.5
    plane("PK_VIS_%d" % i, sx + 0.15, VISITOR[1] + 0.15, sx + 2.35, VISITOR[3] - 0.15, 0.03,
          "M_ACCENT_TEAL" if i >= 6 else "M_PAVING", "park")
    box("PK_VISL_%d" % i, sx - 0.04, VISITOR[1], 0.03, sx + 0.04, VISITOR[3], 0.04, "M_WHITE_LINE", "park")
    box("PK_VISR_%d" % i, sx + 2.36, VISITOR[1], 0.03, sx + 2.44, VISITOR[3], 0.04, "M_WHITE_LINE", "park")
reg_pave(VISITOR)

# ---------------------------------------------------------------- pool + ranchos
px0, py0, px1, py1 = POOL
dx0, dy0, dx1, dy1 = POOL_DECK
plane("AM_PDECK_S", dx0, dy0, dx1, py0, 0.06, "M_PAVING", "amen1")
plane("AM_PDECK_W", dx0, py0, px0, dy1, 0.06, "M_PAVING", "amen1")
plane("AM_PDECK_E", px1, py0, dx1, dy1, 0.06, "M_PAVING", "amen1")
plane("AM_PDECK_N", dx0, py1, dx1, dy1, 0.06, "M_PAVING", "amen1")
reg_pave(POOL_DECK)
plane("AM_POOL_WATER", px0 + 0.1, py0 + 0.1, px1 - 0.1, py1 - 0.1, -0.12, "M_WATER", "amen1")
for n, (x0, y0, x1, y1) in enumerate([(px0-0.25, py0-0.25, px1+0.25, py0), (px0-0.25, py1, px1+0.25, py1+0.25),
                                      (px0-0.25, py0, px0, py1), (px1, py0, px1+0.25, py1)]):
    box("AM_POOL_COPING%d" % n, x0, y0, 0.06, x1, y1, 0.14, "M_CONCRETE", "amen1")
# R54: pool chairs on W, E and S of the water (user). Teak frame + light cushion.
_chairs = []
for _i, _cy in enumerate((0.0, 3.0)):            # west strip (x 38..41)
    _chairs.append((38.5, _cy))
for _i, _cy in enumerate((0.0, 3.0)):            # east strip (x 61..64)
    _chairs.append((62.3, _cy))
for _i in range(4):                               # south row on the deck band (y -3.5..-1.6)
    _chairs.append((43.0 + _i * 3.6, -3.5))
for _i, (lx, ly) in enumerate(_chairs):
    box("AM_LOUNGER%d" % _i, lx, ly, 0.06, lx + 0.7, ly + 1.9, 0.30, "M_TEAK", "amen1")
    box("AM_LOUNGE%d_C" % _i, lx + 0.05, ly + 0.1, 0.30, lx + 0.65, ly + 1.8, 0.42, "M_WHITE_LINE", "amen1")
for ri, (cx, cy) in enumerate(RANCHO_C):
    for pi, (ox, oy) in enumerate([(-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2)]):
        box("AM_RANCHO%d_POST%d" % (ri, pi), cx+ox-0.07, cy+oy-0.07, 0.06, cx+ox+0.07, cy+oy+0.07, 2.5,
            "M_WOOD_DARK", "amen1")
    box("AM_RANCHO%d_ROOF" % ri, cx-1.6, cy-1.6, 2.5, cx+1.6, cy+1.6, 2.66, "M_WOOD_DARK", "amen1")
    plane("AM_RANCHO%d_SOFFIT" % ri, cx-1.55, cy-1.55, cx+1.55, cy+1.55, 2.5, "M_TEAK", "amen1")
    reg_pave((cx-1.6, cy-1.6, cx+1.6, cy+1.6))

# ---------------------------------------------------------------- dog park
fx0, fy0, fx1, fy1 = DOG
for i, (x0, y0, x1, y1) in enumerate([(fx0, fy0, fx1, fy0+0.05), (fx0, fy1-0.05, fx1, fy1),
                                      (fx0, fy0, fx0+0.05, fy1), (fx1-0.05, fy0, fx1, (fy0+fy1)/2-0.75),
                                      (fx1-0.05, (fy0+fy1)/2+0.75, fx1, fy1)]):
    box("AM_DOGFENCE_%d" % i, x0, y0, 0.02, x1, y1, 1.2, "M_WOOD_DARK", "amen2")
plane("AM_DOGGROUND", fx0+0.05, fy0+0.05, fx1-0.05, fy1-0.05, 0.03, "M_GRASS", "amen2")
box("AM_DOG_AGIL1", fx0+2.0, fy0+3.0, 0.03, fx0+2.6, fy0+3.6, 0.5, "M_TEAK", "amen2")
box("AM_DOG_AGIL2", fx0+5.0, fy0+6.0, 0.03, fx0+6.5, fy0+6.3, 0.35, "M_ACCENT_AMBER", "amen2")
box("AM_DOG_SHELTER", fx1-2.2, fy1-2.2, 0.03, fx1-0.8, fy1-0.8, 1.1, "M_WOOD_DARK", "amen2")
box("AM_DOG_SHELTER_ROOF", fx1-2.4, fy1-2.4, 1.1, fx1-0.6, fy1-0.6, 1.25, "M_TEAK", "amen2")

# ---------------------------------------------------------------- pavilions
def pavilion(rect, hgt, name, veranda=False):
    # R17 parity block - IDENTICAL in site_a_build.py; keep in sync
    x0, y0, x1, y1 = rect
    box("AM_%s_BODY" % name, x0, y0, 0.0, x1, y1, hgt, "M_STUCCO", "amen2")
    box("AM_%s_SLATW" % name, x0 - 0.05, y0 + 0.5, 0.10, x0 + 0.02, y1 - 0.5, hgt - 0.30, "M_TEAK", "amen2")
    for sx, sy in (("S", y0 - 0.03), ("N", y1 + 0.01)):  # glass spans sy..sy+0.02
        box("AM_%s_GLASS_%s" % (name, sx), x0 + 0.5, sy, 0.30, x1 - 0.5, sy + 0.02, hgt - 0.35, "M_GLASS", "amen2")
        mx = x0 + 1.5
        while mx < x1 - 1.0:
            box("AM_%s_MUL_%s_%.1f" % (name, sx, mx), mx - 0.04, sy - 0.01, 0.30, mx + 0.04, sy + 0.03, hgt - 0.35, "M_CONCRETE", "amen2")
            mx += 2.0
    dx = (x0 + x1) / 2
    box("AM_%s_DOORF" % name, dx - 0.55, y0 - 0.06, 0.0, dx + 0.55, y0 + 0.02, 2.20, "M_CONCRETE", "amen2")
    box("AM_%s_DOOR" % name, dx - 0.45, y0 - 0.08, 0.02, dx + 0.45, y0 - 0.02, 2.10, "M_TEAK", "amen2")
    box("AM_%s_STEP" % name, dx - 0.8, y0 - 1.2, 0.0, dx + 0.8, y0 - 0.05, 0.12, "M_CONCRETE", "amen2")
    box("AM_%s_ROOF" % name, x0 - 1.0, y0 - 1.0, hgt, x1 + 1.0, y1 + 1.0, hgt + 0.22, "M_CONC_DARK", "amen2")
    box("AM_%s_FASC_S" % name, x0 - 1.0, y0 - 1.05, hgt - 0.35, x1 + 1.0, y0 - 0.98, hgt + 0.05, "M_TEAK", "amen2")
    box("AM_%s_FASC_N" % name, x0 - 1.0, y1 + 0.98, hgt - 0.35, x1 + 1.0, y1 + 1.05, hgt + 0.05, "M_TEAK", "amen2")
    box("AM_%s_FASC_W" % name, x0 - 1.05, y0 - 1.0, hgt - 0.35, x0 - 0.98, y1 + 1.0, hgt + 0.05, "M_TEAK", "amen2")
    box("AM_%s_FASC_E" % name, x1 + 0.98, y0 - 1.0, hgt - 0.35, x1 + 1.05, y1 + 1.0, hgt + 0.05, "M_TEAK", "amen2")
    plane("AM_%s_SOFFIT" % name, x0 - 1.0, y0 - 1.0, x1 + 1.0, y0, hgt, "M_TEAK", "amen2")
    if veranda:
        plane("AM_%s_VERANDA" % name, x0, y0 - 2.0, x1, y0, 0.07, "M_TEAK", "amen2")
        for px in (x0 + 0.3, x1 - 0.3):
            box("AM_%s_VPOST_%.1f" % (name, px), px - 0.07, y0 - 1.87, 0.07, px + 0.07, y0 - 1.73, hgt, "M_WOOD_DARK", "amen2")
    reg_build(rect, "pavilion")

pavilion(PAVIL_GYM, 3.4, "GYM")
pavilion(PAVIL_COW, 3.6, "COWORK", veranda=True)

# R45: on-site wastewater treatment plant (PTAR) per Dossier Corrections Audit Â§2 item 1
# (package activated-sludge plant + discharge outfall): fenced plot in the rear strip,
# east of the coworking pavilion (user 28-Dec: both options get the plant)
# R59: plot moved south (-5.1) clear of the lane2 sidewalk (y 8.1..9.6)
reg_pave((150.0, -3.6, 166.0, 4.4))
box("PTAR_FENCE_S", 150.0, -3.6, 0.0, 166.0, -3.48, 1.8, "M_METAL_MID", "amen2")
box("PTAR_FENCE_N", 150.0, 4.28, 0.0, 166.0, 4.4, 1.8, "M_METAL_MID", "amen2")
box("PTAR_FENCE_W", 150.0, -3.6, 0.0, 150.12, 4.4, 1.8, "M_METAL_MID", "amen2")
box("PTAR_FENCE_E", 165.88, -3.6, 0.0, 166.0, 4.4, 1.8, "M_METAL_MID", "amen2")
box("PTAR_TANK_A", 152.0, -2.1, 0.0, 156.0, 0.9, 2.6, "M_CONCRETE", "amen2")
box("PTAR_TANK_B", 157.0, -2.1, 0.0, 160.0, 0.4, 2.2, "M_CONCRETE", "amen2")
box("PTAR_HUT", 151.0, 1.9, 0.0, 154.0, 3.9, 3.0, "M_STUCCO", "amen2")

# ---------------------------------------------------------------- landscape
for i, (x0, y0, x1, y1) in enumerate([(0.0, 0.0, 0.6, 72.0), (195.4, 0.0, 196.0, 72.0)]):
    box("HEDGE_%d" % i, x0, y0, 0.0, x1, y1, 1.1, "M_HEDGE", "site")
plane("WPATH_00", 0.6, 0.0, 1.175, 72.0, 0.03, "M_PAVING", "site"); reg_pave((0.6, 0.0, 1.175, 72.0))
plane("ESTRIP_00", 191.175, 0.0, 195.4, 72.0, 0.02, "M_CONC_DARK", "site")
reg_pave((191.175, 0.0, 195.4, 72.0))   # east side-strip garden gravel
import bmesh
from mathutils import Vector
trunk_me = bpy.data.meshes.new("TREE_TRUNK_PROTO")
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.14, radius2=0.09, depth=2.8)
bmesh.ops.translate(bm, verts=bm.verts, vec=(0.0, 0.0, 1.4))  # SB-01: base z0 -> top z2.8 (Site A grounded-trunk pattern)
bm.to_mesh(trunk_me); bm.free()
trunk = bpy.data.objects.new("TREE_TRUNK_PROTO", trunk_me)
trunk.data.materials.append(M("M_WOOD_DARK")); C["site"].objects.link(trunk)
trunk.hide_render = True; trunk.hide_viewport = True
can_me = bpy.data.meshes.new("TREE_CANOPY_PROTO")
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.6)
bm.to_mesh(can_me); bm.free()
canopy = bpy.data.objects.new("TREE_CANOPY_PROTO", can_me)
canopy.data.materials.append(M("M_FOLIAGE")); C["site"].objects.link(canopy)
canopy.location = (0, 0, 3.6); canopy.hide_render = True; canopy.hide_viewport = True
cone_me = bpy.data.meshes.new("TREE_CONE_PROTO")   # species B: conical canopy, distinct green
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=1.1, depth=2.8)
bmesh.ops.translate(bm, verts=bm.verts, vec=(0.0, 0.0, 1.4))  # base z0 -> top z2.8
bm.to_mesh(cone_me); bm.free()
cone = bpy.data.objects.new("TREE_CONE_PROTO", cone_me)
cone.data.materials.append(M("M_FOLIAGE2")); C["site"].objects.link(cone)
cone.hide_render = True; cone.hide_viewport = True
spots = [(193.5, 12.0), (193.5, 34.0), (193.5, 58.0)]   # east side-strip cluster; R48: connector-crossing pits at (96.175,18/64) removed - canopies blocked both ends of the central street
CAN_R = 1.95   # max canopy radius (sphere 1.6 x scale 1.21 = 1.94) + margin: clamp inside plot
spots = [(tx, ty) for (tx, ty) in spots
         if CAN_R <= tx <= PLOT_W - CAN_R and YS + CAN_R <= ty <= PLOT_D - CAN_R]
for i, (tx, ty) in enumerate(spots):
    s = 0.85 + (i % 5) * 0.09
    t = linked(trunk, "TREE_TRUNK_%02d" % i, (tx, ty, 0.0), "site"); t.scale = (s, s, s)
    if i % 2 == 1:
        c2 = linked(cone, "TREE_CANOPY_%02d" % i, (tx, ty, 2.2 * s), "site")
        c2.scale = (s, s, s * 1.15)
    else:
        c2 = linked(canopy, "TREE_CANOPY_%02d" % i, (tx, ty, 3.6*s), "site")
        c2.scale = (s, s, s * (1.0 + (i % 3) * 0.12))
bpy.data.objects.remove(trunk, do_unlink=True)
bpy.data.objects.remove(canopy, do_unlink=True)
bpy.data.objects.remove(cone, do_unlink=True)

# ---------------------------------------------------------------- light & cams
sun_data = bpy.data.lights.new("SUN_B", "SUN"); sun_data.energy = 3.5; sun_data.angle = math.radians(0.53)
sun = bpy.data.objects.new("SUN_B", sun_data)
sun.rotation_euler = (math.radians(35.0), 0.0, math.radians(-125.0))
C["light"].objects.link(sun)
world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
bpy.context.scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg is not None:
    bg.inputs[0].default_value = (*srgb("A8C8E0"), 1.0); bg.inputs[1].default_value = 0.6

def make_cam(name, loc, target, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    ob = bpy.data.objects.new(name, cd); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    C["light"].objects.link(ob)
    return ob

cams = {
    "CAM_B_AERIAL": make_cam("CAM_B_AERIAL", (305.0, -110.0, 150.0), (98, 38, 0), 35),   # 196x96.6 plot framing
    "CAM_B_STREET": make_cam("CAM_B_STREET", (98, 90, 6), (98, 56, 2), 30),
    "CAM_B_SPINE": make_cam("CAM_B_SPINE", (14.0, 41.05, 2.4), (107, 41.05, 1.5), 32),
    "CAM_B_AMENITY": make_cam("CAM_B_AMENITY", (78, -10, 10), (40, 6, 0.5), 24),
}

# ---------------------------------------------------------------- metrics & save
plot_area = PLOT_W * PLOT_D
UNITS_TOTAL = UNITS_PER_ROW * 4                        # 4 rows x 10 bays = 40 (hero slot counted)
res_foot = UNITS_TOTAL * BODY * MD                     # residential massing footprint (body only, hero bay incl.)
pav_foot = sum(rect_area(r) for r, c in BUILD_FOOT if c == "pavilion")
build_area = res_foot + pav_foot
pave_area = sum(rect_area(r) for r in PAVE_FOOT)
green_area = max(0.0, plot_area - build_area - pave_area)
homes_gross = UNITS_TOTAL * BODY * MD * 2
cov_pct = round(100.0 * res_foot / plot_area, 1)
grn_pct = round(100.0 * green_area / plot_area, 1)
out = {
    "option": "B",
    "plot": {"w_m": PLOT_W, "d_m": PLOT_D, "area_m2": plot_area, "ha": round(plot_area/10000, 2),
             "note": "[ASSUMPTION - VERIFY LOCALLY] 1.89 ha, flat terrain, entry from north; "
                     "expanded east 28-Dec (user: expand everything again) to true 9.2 m pitch"},
    "massing": {"rows": 4, "units_per_row": UNITS_PER_ROW, "units_total": UNITS_TOTAL,
                "module_m": [MW, MD], "body_width_m": BODY, "side_corridor_m": round(MW - BODY, 2),
                "row_length_m": ROW_L,
                "homes_footprint_m2": round(res_foot, 1),
                "residential_gross_m2": round(homes_gross, 1),
                "storeys": 2, "floor_to_floor_m": F2F, "height_m": round(ROOF_Z + 0.65, 2),
                "pending": "resolved 2026-12-28: hero B module 7.85x14.40, F2F 3.0, parapet 6.65"},
    "hero_b_slot": {"rect_m": list(HERO_SLOT), "band": "east", "row": "R2", "bay": 2,
                    "note": "fixed world slot; export script + viewer walk-map depend on it; "
                            "excluded from row massing at source (v03): no U_M/PARTY/PARA/ROOF overlap"},
    "program_flag": "[RESOLVED 2026-12-28] 40 units at TRUE 9.2 m pitch (body 7.85 + 1.35 side green corridor, "
                    "hero B schedule): plot expanded to 196x96.6 (user: expand everything again); "
                    "2 bands x 10 bays x 2 floors; hero B bay excluded from massing. Party walls deleted - "
                    "corridor is the seam; 6 m lanes/street meet brief lock; built zone (massing+paved) ~60%.",
    "parking": {"private_stalls_per_unit": 2, "garage_area_per_unit_m2_range": [30, 36],
                "visitor_stalls": 4, "ada_stalls": 2,
                "lane_width_m": 6.0, "note": "garages open onto 6.0 m lanes via 4 m private backyard strips; "
                                             "aprons + entry walks modeled"},
    "land_use": {"building_footprint_m2": round(res_foot, 1),
                 "pavilion_footprint_m2": round(pav_foot, 1),
                 "paved_m2": round(pave_area, 1),
                 "coverage_pct": cov_pct, "coverage_target_pct": 35.0,
                 "coverage_note": "coverage = residential massing (40 x 7.85 x 14.4) / plot; "
                                  "pavilion footprint reported separately",
                 "green_m2": round(green_area, 1), "green_pct": grn_pct,
                 "green_target_pct": 35.0,
                 "deviation": ("[FLAG] green %.1f%% below 35%% target at 1.31 ha with %.1f%% coverage + 5 m lanes; "
                               "options: +ha site, narrower lanes, or municipal variance [ASSUMPTION - VERIFY LOCALLY]"
                               % (grn_pct, cov_pct))
                 if green_area / plot_area < 0.35 else "within target"},
    "roads": {"lane_width_m": 6.0, "connector_road_m": 6.0, "front_street_m": 6.0,
              "turning_radius_m": ">=6.0 design intent",
              "loop": "front street + lanes + N-S connector road",
              "deviation": "resolved 28-Dec: 6 m lanes / 6 m connector / 6 m street meet brief lock"},
    "amenities": {"pool_m": [px1-px0, py1-py0], "ranchos": len(RANCHO_C),
                  "dog_park_m2": round(rect_area(DOG), 1),
                  "gym_m2": round(rect_area(PAVIL_GYM), 1), "coworking_m2": round(rect_area(PAVIL_COW), 1),
                  "scope": "hero-grade exteriors only per feasibility brief Â§0b"},
    "objects_total": len(bpy.data.objects),
}
mpath = os.path.join(ROOT, "docs", "site_b_metrics.json")
with open(mpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print("METRICS_B:", json.dumps(out["land_use"]))
print("COVERAGE: %.1f%% (target <= 35) | GREEN: %.1f%% | UNITS: %d | PLOT %.0fx%.0f"
      % (cov_pct, grn_pct, UNITS_TOTAL, PLOT_W, PLOT_D))
bpy.ops.wm.save_mainfile()
print("SAVED:", bpy.data.filepath)

if DO_RENDER:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.samples = 40; scene.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"; prefs.get_devices()
        gpu = False
        for d in prefs.devices:
            d.use = (d.type in ("OPTIX", "CUDA")); gpu = gpu or d.use
        if not gpu:
            for d in prefs.devices: d.use = True
            scene.cycles.device = "CPU"
        else:
            scene.cycles.device = "GPU"
    except Exception as e:
        print("GPU setup failed:", e); scene.cycles.device = "CPU"
    scene.render.resolution_x = 1280; scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    rdir = os.path.join(ROOT, "renders", "preview"); os.makedirs(rdir, exist_ok=True)
    for fname, cam in {"site_b_aerial": cams["CAM_B_AERIAL"], "site_b_street": cams["CAM_B_STREET"],
                       "site_b_spine": cams["CAM_B_SPINE"], "site_b_amenity": cams["CAM_B_AMENITY"]}.items():
        scene.camera = cam
        scene.render.filepath = os.path.join(rdir, fname + ".png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED:", fname)
print("SITE_B_BUILD_DONE objects=%d" % len(bpy.data.objects))
