# -*- coding: utf-8 -*-
"""site_a_build.py — Option A (apartments) site skeleton v02.

Run headless:
  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background ^
    "C:\\Users\\kenic\\Documents\\realestate\\blender\\master_opt_A_apartments.blend" ^
    --python "C:\\Users\\kenic\\Documents\\realestate\\blender\\orchestrator\\site_a_build.py"

Idempotent: clears collections 00_,01_,02_,03_,04_,06_,07_ and rebuilds.
Writes docs/site_a_metrics.json and renders renders/preview/site_a_*.png.
All dimensions in meters. Plot SW corner = (0,0,0). +X east, +Y north, +Z up.
See docs/feasibility_brief.md for locked design decisions.
"""
import bpy, json, math, os, sys

ROOT = r"C:\Users\kenic\Documents\realestate"
DO_RENDER = os.environ.get("SITE_QUICK", "0") != "1"

# ---------------------------------------------------------------- constants
PLOT_W, PLOT_D = 150.0, 80.0
# R18: module follows the hero A schedule SSOT (footprint_ext_m) so the blocks can
# never drift out of fit with the unit; fallback = locked 12.60 x 9.00.
MW, MD, FH = 12.60, 9.00, 3.0        # unit module width / depth / floor-to-floor
try:
    with open(os.path.join(ROOT, "blueprints", "opt_A", "hero_a_room_schedule.json")) as _sf:
        _fp = json.load(_sf).get("footprint_ext_m")
    if _fp and len(_fp) == 2:
        MW, MD = float(_fp[0]), float(_fp[1])
except Exception:
    pass
N_FL, UPF = 5, 4                      # 4 units/floor = 2 per side (double-loaded)
CORR = 1.8                            # central corridor
XCORR = 1.8                           # cross hall at the unit seam (28-Dec ruling: hero
BLK_L = MW * 2 + XCORR + 6.0          #  side entry -> N-S hall; 33.0 = 12.6+1.8+12.6+6.0
BLK_D = 2 * MD + CORR                 # 19.8
BLK_H = N_FL * FH                     # 15.0
BLK1 = (44.8, 12.0, 77.8, 12.0 + BLK_D)   # E end +1.8 for cross hall; 1.2 m gap to hero slot x79
BLK2 = (7.8, 12.0, 40.8, 12.0 + BLK_D)    # W end -1.8; 4.0 m court kept; west lane shifted W
DECK = (26.0, 42.0, 90.0, 66.0)       # parking deck footprint, 2 levels
DECK_LH = 3.0
CORE = (17.0, 52.0, 25.0, 60.0)       # lift/stair tower west of deck
PAVIL_GYM = (128.0, 26.0, 138.0, 33.0)
PAVIL_COW = (128.0, 38.0, 138.0, 46.0)
DOG = (10.0, 40.0, 20.0, 52.0)   # moved N 28-Dec: old rect sat inside BLK2's new footprint
# 28-Dec (user: poolside planters sat in the street over the sidewalk): pool, deck and
# ranchos shifted N 3 m so the deck clears the S sidewalk (y 4.0-5.5) with a 2 m lawn
# strip; deck W edge x=92 clears the PTAR east fence (x<=91.5). Mirror in viewer
# placeholders.js AMENITY_LAYOUTS.A (scene z = -master y).
POOL = (95.0, 8.5, 120.0, 16.5)
POOL_DECK = (92.0, 7.5, 124.0, 18.5)
RANCHO_C = [(97.5, 21.0), (107.5, 21.0), (117.5, 21.0), (128.0, 13.0)]  # centers, 3x3 each; SA-02 fix: moved N of pool deck (was y=13.7 -> south posts stood in water y5.6-13.4); R45: 4th rancho E of the pool (user)

# roads / paving rects (x0,y0,x1,y1)
ROADS = [
    (4.0, 68.0, 146.0, 74.0),    # north road
    (72.0, 74.0, 78.0, 80.0),    # entry drive
    (1.2, 0.0, 7.2, 68.0),       # west lane (28-Dec: shifted W 1.8 for BLK2 cross-hall growth)
    (140.0, 0.0, 146.0, 68.0),   # east lane
    (3.0, 0.0, 146.0, 4.0),      # south lane
    (108.0, 50.0, 140.0, 54.0),  # ramp court drive
    (60.0, 66.0, 66.0, 68.0),    # deck entry stub
]
SIDEWALKS = [
    (4.0, 66.3, 146.0, 67.9),
    (4.0, 74.1, 146.0, 75.7),
    # R60 parity with B (user: sidewalks on A too): W/E lanes + S lane
    (7.2, 4.0, 8.7, 66.0),
    (138.5, 4.0, 140.0, 66.0),
    (4.8, 4.0, 138.5, 5.5),
]
PATHS = [
    (13.3, 7.6, 78.3, 8.7),   # spine S of the bars (28-Dec: S of terrace edge y8.9, runs to new E end 77.8)
    (76.5, 8.7, 84.0, 9.8),   # spine -> pool-link connector
    (20.5, 34.9, 23.5, 52.0),   # core walkway: BLK2 N terrace edge (y34.9) -> CORE S face
    (46.0, 4.0, 48.0, 8.7),    # block 1 south entry path (stops at spine; terrace edge y8.9)
    (84.0, 9.0, 92.0, 10.5),    # pool link path (28-Dec: reaches deck W edge x=92)
    (84.0, 9.8, 85.5, 12.5),   # pool link north (R48: terminates at PTAR south fence on the old hero pad)
    (138.0, 26.0, 140.0, 46.0), # pavilions path
]

# ---------------------------------------------------------------- helpers
def srgb(hex6):
    h = hex6.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i+2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)

MAT_DEFS = {  # name: (hex, roughness, metallic, alpha)
    "M_STUCCO":   ("E8DCC8", 0.85, 0.0, 1.0),  # R18: walls off-white, distinct from ceilings
    "M_CONCRETE": ("CFC9BC", 0.80, 0.0, 1.0),
    "M_CONC_DARK":("C6C0B3", 0.80, 0.0, 1.0),
    "M_TEAK":     ("B08356", 0.55, 0.0, 1.0),
    "M_WOOD_DARK":("4F3A2A", 0.60, 0.0, 1.0),
    "M_GRASS":    ("4C7C4A", 0.95, 0.0, 1.0),
    "M_FOLIAGE":  ("2E5D3A", 0.90, 0.0, 1.0),
    "M_FOLIAGE2": ("3F7349", 0.90, 0.0, 1.0),
    "M_ASPHALT":  ("6E6A63", 0.90, 0.0, 1.0),
    "M_PAVING":   ("A8A296", 0.85, 0.0, 1.0),
    "M_WATER":    ("45B3A8", 0.08, 0.0, 0.85),
    "M_POOL_BASIN":("1E6E68", 0.40, 0.0, 1.0),
    "M_GLASS":    ("E8F1EC", 0.05, 0.0, 0.22),
    "M_REVEAL":   ("2A2E33", 0.70, 0.0, 1.0),
    "M_METAL_DARK":("3E3226", 0.40, 0.85, 1.0),
    "M_METAL_MID": ("8A8F94", 0.45, 0.60, 1.0),   # ramp rails: mid-grey, not a void slash (R7 F17)
    "M_WHITE_LINE":("F5F2EA", 0.70, 0.0, 1.0),
    "M_ACCENT_TEAL":("147D6F", 0.60, 0.0, 1.0),
    "M_ACCENT_AMBER":("D9903F", 0.60, 0.0, 1.0),
    "M_ROOF_GRAVEL":("9C968C", 0.95, 0.0, 1.0),
    "M_EARTH":    ("6B543F", 0.95, 0.0, 1.0),
    "M_HEDGE":    ("2E5D3A", 0.95, 0.0, 1.0),
}
_mats = {}
def M(name):
    if name in _mats:
        return _mats[name]
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        hx, r, m, a = MAT_DEFS[name]
        bsdf.inputs["Base Color"].default_value = (*srgb(hx), 1.0)
        bsdf.inputs["Roughness"].default_value = r
        bsdf.inputs["Metallic"].default_value = m
        if a < 1.0:
            bsdf.inputs["Alpha"].default_value = a
            try:
                mat.surface_render_method = "BLENDED"
            except Exception:
                try:
                    mat.blend_method = "BLEND"
                except Exception:
                    pass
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

metrics = {"paving": [], "building": [], "greenroof": []}
def rect_area(r):
    return (r[2] - r[0]) * (r[3] - r[1])

def box(name, x0, y0, z0, x1, y1, z1, mat, ckey, tag=None):
    me = bpy.data.meshes.new(name)
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
         (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me.from_pydata(v, [], f)
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(M(mat))
    C[ckey].objects.link(ob)
    if tag:
        ob["tag"] = tag
    return ob

def plane(name, x0, y0, x1, y1, z, mat, ckey):
    return box(name, x0, y0, z - 0.01, x1, y1, z, mat, ckey)

def linked(src, name, loc, ckey, rot_z=0.0):
    ob = src.copy()  # shares mesh data
    ob.name = name
    ob.location = loc
    ob.rotation_euler = (0.0, 0.0, rot_z)
    ob.hide_render = False
    ob.hide_viewport = False
    C[ckey].objects.link(ob)
    return ob

# ---------------------------------------------------------------- clear
PREFIXES = ("SITE_", "RD_", "SW_", "PTH_", "PK_", "BLK_", "FAC_", "AM_", "LAND_",
            "HEDGE_", "TREE_", "CORE_", "RAMPS_", "DECK_", "POOL_", "SUN_", "CAM_", "GVR_")
for ckey in ("site", "park", "amen1", "amen2", "bld", "light", "bp"):
    for ob in list(C[ckey].objects):
        bpy.data.objects.remove(ob, do_unlink=True)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)

# ---------------------------------------------------------------- terrain
# terrain as 4 rects leaving a hole for the pool basin (water sits below grade)
terr_rects = [(0, 0, PLOT_W, POOL[1]),
              (0, POOL[1], POOL[0], POOL[3]),
              (POOL[2], POOL[1], PLOT_W, POOL[3]),
              (0, POOL[3], PLOT_W, PLOT_D)]
for i, (x0, y0, x1, y1) in enumerate(terr_rects):
    box("SITE_TERRAIN_%d" % i, x0, y0, -0.5, x1, y1, 0.0, "M_GRASS", "site")
# pool basin: floor + walls
box("POOL_BASIN_FLOOR", POOL[0], POOL[1], -1.45, POOL[2], POOL[3], -1.30, "M_POOL_BASIN", "amen1")
for n, (x0, y0, x1, y1) in enumerate([(POOL[0] - 0.15, POOL[1] - 0.15, POOL[0], POOL[3] + 0.15),
                                      (POOL[2], POOL[1] - 0.15, POOL[2] + 0.15, POOL[3] + 0.15),
                                      (POOL[0], POOL[1] - 0.15, POOL[2], POOL[1]),
                                      (POOL[0], POOL[3], POOL[2], POOL[3] + 0.15)]):
    box("POOL_BASIN_WALL%d" % n, x0, y0, -1.45, x1, y1, 0.0, "M_POOL_BASIN", "amen1")
metrics["building"].append([])  # placeholder to keep structure; real rects below
BUILD_FOOT = []   # (rect, category)
PAVE_FOOT = []    # rects

def reg_build(rect, cat):
    BUILD_FOOT.append((rect, cat))

def reg_pave(rect):
    PAVE_FOOT.append(rect)

# ---------------------------------------------------------------- roads
for i, r in enumerate(ROADS):
    plane("RD_%02d" % i, *r, 0.02, "M_ASPHALT", "site"); reg_pave(r)
for i, r in enumerate(SIDEWALKS):
    plane("SW_%02d" % i, *r, 0.045, "M_PAVING", "site"); reg_pave(r)
for i, r in enumerate(PATHS):
    plane("PTH_%02d" % i, *r, 0.04, "M_PAVING", "site"); reg_pave(r)

# ---------------------------------------------------------------- parking deck
dx0, dy0, dx1, dy1 = DECK
# level slabs + roof
box("PK_DECK_L2SLAB", dx0, dy0, 2.80, dx1, dy1, 3.00, "M_CONCRETE", "park")
box("PK_DECK_ROOF", dx0, dy0, 5.80, dx1, dy1, 6.00, "M_CONCRETE", "park")
plane("PK_DECK_L1FLOOR", dx0, dy0, dx1, dy1, 0.05, "M_CONCRETE", "park")
plane("PK_DECK_L2FLOOR", dx0, dy0, dx1, dy1, 3.02, "M_CONCRETE", "park")
# parapets
par = [("PK_PARA_S", dx0, dy0, dx1, dy0 + 0.25), ("PK_PARA_N", dx0, dy1 - 0.25, dx1, dy1),
       ("PK_PARA_W", dx0, dy0, dx0 + 0.25, dy1), ("PK_PARA_E", dx1 - 0.25, dy0, dx1, dy1)]
for n, x0, y0, x1, y1 in par:
    box(n, x0, y0, 6.00, x1, y1, 6.90, "M_STUCCO", "park")
# columns (linked)
col_proto = box("PK_COL_PROTO", -0.225, -0.225, 0, 0.225, 0.225, 6.0, "M_CONC_DARK", "park")
col_proto.hide_render = True; col_proto.hide_viewport = True
col_x = [dx0 + 2.0 + i * 8.0 for i in range(int((dx1 - dx0 - 4.0) / 8.0) + 1)]
col_y = [dy0 + 0.4, 51.5, 57.5, dy1 - 0.4]
ncols = 0
for cx in col_x:
    for cy in col_y:
        if dx0 + 0.5 < cx < dx1 - 0.5:
            linked(col_proto, "PK_COL_%03d" % ncols, (cx, cy, 0.0), "park"); ncols += 1
bpy.data.objects.remove(col_proto, do_unlink=True)
# stall stripes: south row y[46.5,51.5], north row y[57.5,62.5], x[28,88] -> 24/row
stripe_len = 5.0
stall_w = 2.5
n_stalls_row = int((88.0 - 28.0) / stall_w)  # 24
stall_x0 = 28.0
rows = [("S", 46.5), ("N", 57.5)]
levels = [(0.06, 1), (3.06, 2)]
stall_count = 0
ada_made = vis_made = 0
for lx, lz in levels:
    for rname, ry in rows:
        for s in range(n_stalls_row + 1):
            sx = stall_x0 + s * stall_w
            if sx > 88.0 + 0.01:
                break
            box("PK_STRK_%s%d_%02d" % (rname, lz, s), sx - 0.04, ry, lx, sx + 0.04, ry + stripe_len, lx + 0.01,
                "M_WHITE_LINE", "park")
        for s in range(n_stalls_row):
            stall_count += 1
            cx = stall_x0 + s * stall_w + stall_w / 2
            cy = ry + stripe_len / 2
            painted = None
            if lz < 1 and rname == "S" and s < 2 and ada_made < 2:
                painted = "M_ACCENT_TEAL"; ada_made += 1
            elif lz < 1 and rname == "S" and 2 <= s < 8 and vis_made < 6:
                painted = "M_ACCENT_AMBER"; vis_made += 1
            if painted:
                plane("PK_STALL_%s%d_%02d" % (rname, lz, s), cx - 1.1, ry + 0.15, cx + 1.1, ry + stripe_len - 0.15,
                      lx + 0.005, painted, "park")
# green roof planters
for i, (gx0, gy0, gx1, gy1) in enumerate([(28, 43.5, 58, 45.5), (68, 43.5, 88, 45.5),
                                          (28, 63.0, 58, 65.0), (68, 63.0, 88, 65.0)]):
    box("GVR_PLANTER_%d" % i, gx0, gy0, 6.0, gx1, gy1, 6.55, "M_HEDGE", "park")
plane("PK_GROOF_WALK", 58.0, 42.5, 68.0, 65.5, 6.03, "M_PAVING", "park")
reg_build(DECK, "parking_deck")
# ramp: wedge x[90,108], y[50,54], z 3.0 at x=90 (top, meets deck L2) -> 0.05 at x=108
def wedge(name, x0, x1, y0, y1, z_top_x0, z_top_x1, thick, mat, ckey):
    zb0, zb1 = z_top_x0 - thick, z_top_x1 - thick
    me = bpy.data.meshes.new(name)
    v = [(x0,y0,z_top_x0),(x1,y0,z_top_x1),(x1,y1,z_top_x1),(x0,y1,z_top_x0),
         (x0,y0,zb0),(x1,y0,zb1),(x1,y1,zb1),(x0,y1,zb0)]
    f = [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    me.from_pydata(v, [], f); me.update()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(M(mat))
    C[ckey].objects.link(ob)
    return ob
wedge("RAMPS_DECK", 90.0, 108.0, 50.0, 54.0, 3.0, 0.05, 0.25, "M_CONCRETE", "park")
wedge("RAMPS_RAIL_S", 90.0, 108.0, 49.85, 50.0, 4.0, 1.05, 1.0, "M_METAL_MID", "park")
wedge("RAMPS_RAIL_N", 90.0, 108.0, 54.0, 54.15, 4.0, 1.05, 1.0, "M_METAL_MID", "park")
reg_pave((90.0, 50.0, 108.0, 54.0))
# lift/stair core tower + link
box("CORE_TOWER", CORE[0], CORE[1], 0, CORE[2], CORE[3], 7.6, "M_STUCCO", "park")
box("CORE_CAP", CORE[0] - 0.2, CORE[1] - 0.2, 7.6, CORE[2] + 0.2, CORE[3] + 0.2, 7.9, "M_CONC_DARK", "park")
box("CORE_LINK", 25.0, 55.0, 2.8, 26.0, 58.0, 3.0, "M_CONCRETE", "park")
reg_build(CORE, "core")

# ---------------------------------------------------------------- buildings
def facade_module_prototypes():
    """Build one set of prototype objects at local origin (module SW corner,
    facade line y=0, outward = -Y for south). Shared mesh data via linked copies."""
    protos = []
    def pbox(nm, x0, y0, z0, x1, y1, z1, mat):
        ob = box(nm, x0, y0, z0, x1, y1, z1, mat, "bld")
        ob.hide_render = True; ob.hide_viewport = True
        protos.append(ob)
        return ob
    # south face parts (outward -Y): hero A facade match (R34)
    # terrace = full module width x 3.10 deep (hero schedule: 39.0 m2 / 12.60 = 3.10)
    pbox("FAC_S_BALCONY", 0.0, -3.10, -0.15, MW, 0.05, 0.06, "M_CONCRETE")
    pbox("FAC_S_RAIL_GLASS", 0.0, -3.08, 0.05, MW, -3.06, 1.05, "M_GLASS")
    pbox("FAC_S_RAIL_TOP", 0.0, -3.10, 1.05, MW, -3.00, 1.11, "M_METAL_DARK")
    # sliders S1 x1.00-3.40, S2 x9.20-11.60 (hero schedule), head 2.40
    for i, (a0, a1) in enumerate(((1.0, 3.4), (9.2, 11.6))):
        pbox("FAC_S_SLIDER%d" % i, a0, -0.045, 0.05, a1, -0.015, 2.40, "M_GLASS")
        for j, mx in enumerate((a0, (a0 + a1) / 2 - 0.03, a1 - 0.06)):
            pbox("FAC_S_MULL%d%d" % (i, j), mx, -0.07, 0.0, mx + 0.06, -0.01, 2.45, "M_METAL_DARK")
    # windows W6 x5.05 w1.20, W7 x7.05 w0.90, sill 0.90 head 2.40
    for i, (wx, ww) in enumerate(((5.05, 1.2), (7.05, 0.9))):
        pbox("FAC_S_WREV%d" % i, wx - 0.06, -0.02, 0.84, wx + ww + 0.06, 0.0, 2.46, "M_REVEAL")
        pbox("FAC_S_WGLS%d" % i, wx, -0.045, 0.90, wx + ww, -0.015, 2.40, "M_GLASS")
    # north face parts (outward +Y): mirrored y
    # terrace mirrors the south face (28-Dec user ruling: N-facing apts get matching terraces)
    pbox("FAC_N_BALCONY", 0.0, -0.05, -0.15, MW, 3.10, 0.06, "M_CONCRETE")
    pbox("FAC_N_RAIL_GLASS", 0.0, 3.06, 0.05, MW, 3.08, 1.05, "M_GLASS")
    pbox("FAC_N_RAIL_TOP", 0.0, 3.00, 1.05, MW, 3.10, 1.11, "M_METAL_DARK")
    # 28-Dec user ruling overrides schedule EXT N for the row facade: N face carries the
    # same composition as S (sliders S1/S2 + windows W6/W7, same local x), outward +Y
    for i, (a0, a1) in enumerate(((1.0, 3.4), (9.2, 11.6))):
        pbox("FAC_N_SLIDER%d" % i, a0, 0.015, 0.05, a1, 0.045, 2.40, "M_GLASS")
        for j, mx in enumerate((a0, (a0 + a1) / 2 - 0.03, a1 - 0.06)):
            pbox("FAC_N_MULL%d%d" % (i, j), mx, 0.01, 0.0, mx + 0.06, 0.07, 2.45, "M_METAL_DARK")
    for i, (wx, ww) in enumerate(((5.05, 1.2), (7.05, 0.9))):
        pbox("FAC_N_WREV%d" % i, wx - 0.06, 0.0, 0.84, wx + ww + 0.06, 0.02, 2.46, "M_REVEAL")
        pbox("FAC_N_WGLS%d" % i, wx, 0.015, 0.90, wx + ww, 0.045, 2.40, "M_GLASS")
    # gable parts (outward -X at x=0; east end uses rot_z=pi)
    pbox("FAC_W_REV", -0.02, MD/2 - 0.96, 0.84, 0.0, MD/2 + 0.96, 2.36, "M_REVEAL")
    pbox("FAC_W_GLS", -0.045, MD/2 - 0.9, 0.90, -0.015, MD/2 + 0.9, 2.30, "M_GLASS")
    return protos

protos = facade_module_prototypes()
proto_by_name = {p.name: p for p in protos}

def place_module(bx0, by0, floor_z, u):
    """Linked-copy a facade module. Double-loaded bar (28-Dec): u 0,1 = south side
    (exterior facade on S wall, entry doors on the SIDE walls facing the cross hall
    at local x 12.6-14.4); u 2,3 = north side (exterior facade on N wall).
    (bx0,by0) = block SW corner; depth BLK_D."""
    if u < 2:
        ux = bx0 + u * (MW + XCORR)
        for p in protos:
            if p.name.startswith("FAC_S_"):
                linked(p, "FAC_S_%d%d_%s" % (u, floor_z, p.name[6:]), (ux, by0, floor_z), "bld")
    else:
        ux = bx0 + (u - 2) * (MW + XCORR)
        for p in protos:
            if p.name.startswith("FAC_N_"):
                linked(p, "FAC_N_%d%d_%s" % (u, floor_z, p.name[6:]), (ux, by0 + BLK_D, floor_z), "bld")

for bi, blk in enumerate((BLK1, BLK2), start=1):
    _pre = set(bpy.data.objects.keys()) if bi == 2 else None
    bx0, by0, bx1, by1 = blk
    if bi == 1:
        # R39: hero penthouse cell = SW bay top floor (x bx0..bx0+MW, y by0..by0+MD,
        # z 4*FH..BLK_H): mass notched so the hero volume is real space, not embedded
        box("BLK1_MASS", bx0, by0, 0, bx1, by1, 4 * FH, "M_STUCCO", "bld")
        box("BLK1_MASS_TOPA", bx0 + MW, by0, 4 * FH, bx1, by1, BLK_H, "M_STUCCO", "bld")
        box("BLK1_MASS_TOPB", bx0, by0 + MD, 4 * FH, bx0 + MW, by1, BLK_H, "M_STUCCO", "bld")
    else:
        box("BLK%d_MASS" % bi, bx0, by0, 0, bx1, by1, BLK_H, "M_STUCCO", "bld")
    # floor bands (slab edges) south + north
    for k in range(1, N_FL + 1):
        z = k * FH
        # 28-Dec: E end flush (bx1) - the +0.15 overhang intruded into the hero A slot margin
        # R39: top band breaks at the hero penthouse cell (open roof there)
        bx0s = bx0 + MW if (bi == 1 and k == N_FL) else bx0 - 0.15
        box("BLK%d_BAND_S%d" % (bi, k), bx0s, by0 - 0.18, z - 0.18, bx1, by0 + 0.12, z + 0.18,
            "M_CONCRETE", "bld")
        box("BLK%d_BAND_N%d" % (bi, k), bx0 - 0.15, by1 - 0.12, z - 0.18, bx1, by1 + 0.18, z + 0.18,
            "M_CONCRETE", "bld")
    # ground floor: units get facade modules like upper floors (entry recess in module);
    # full-width lobby glass band removed 28-Dec — it hid 8 of the 40 units (32 on facade).
    # parapet + roof
    for n, (x0, y0, x1, y1) in enumerate([(bx0, by0, bx1, by0 + 0.25), (bx0, by1 - 0.25, bx1, by1),
                                          (bx0, by0, bx0 + 0.25, by1), (bx1 - 0.25, by0, bx1, by1)]):
        # R39: parapet breaks at the hero penthouse cell (S and W runs)
        if bi == 1 and n == 0:
            x0 = bx0 + MW
        if bi == 1 and n == 2:
            y0 = by0 + MD
        box("BLK%d_PARA%d" % (bi, n), x0, y0, BLK_H, x1, y1, BLK_H + 0.9, "M_STUCCO", "bld")
    if bi == 1:
        plane("BLK1_ROOF", bx0 + 0.25, by0 + MD, bx1 - 0.25, by1 - 0.25, BLK_H + 0.02, "M_ROOF_GRAVEL", "bld")
        plane("BLK1_ROOF2", bx0 + MW, by0 + 0.25, bx1 - 0.25, by0 + MD, BLK_H + 0.02, "M_ROOF_GRAVEL", "bld")
        # R43: cut piece of the block roof used as the hero penthouse lid - ROOF token
        # in the name puts it on the viewer's roofs-layer toggle (dollhouse peek inside)
        plane("BLK1_ROOF_HERO", bx0, by0, bx0 + MW, by0 + MD, BLK_H + 0.02, "M_ROOF_GRAVEL", "bld")
    else:
        plane("BLK%d_ROOF" % bi, bx0 + 0.25, by0 + 0.25, bx1 - 0.25, by1 - 0.25, BLK_H + 0.02, "M_ROOF_GRAVEL", "bld")
    # roof pods over the redistributed core (28-Dec ruling): stair pod N end,
    # lift pod S end; lobby landing between them stays roof-level open (core is in-plate)
    tcx = bx1 - 3.0
    box("BLK%d_TOWER_STAIR" % bi, bx1 - 6.0, by0 + 13.8, BLK_H, bx1, by0 + 19.8, BLK_H + 2.3,
        "M_STUCCO", "bld")
    box("BLK%d_TOWERCAP_STAIR" % bi, bx1 - 6.0, by0 + 13.8, BLK_H + 2.3, bx1, by0 + 19.8,
        BLK_H + 2.6, "M_CONC_DARK", "bld")
    box("BLK%d_TOWER_LIFTP" % bi, bx1 - 5.8, by0 + 0.7, BLK_H, bx1 - 3.2, by0 + 3.0, BLK_H + 2.3,
        "M_STUCCO", "bld")
    box("BLK%d_TOWERCAP_LIFTP" % bi, bx1 - 5.8, by0 + 0.7, BLK_H + 2.3, bx1 - 3.2, by0 + 3.0,
        BLK_H + 2.6, "M_CONC_DARK", "bld")
    box("BLK%d_TOWER_LIFTS" % bi, bx1 - 3.3, by0, BLK_H, bx1 - 0.1, by0 + 3.0, BLK_H + 2.3,
        "M_STUCCO", "bld")
    box("BLK%d_TOWERCAP_LIFTS" % bi, bx1 - 3.3, by0, BLK_H + 2.3, bx1 - 0.1, by0 + 3.0,
        BLK_H + 2.6, "M_CONC_DARK", "bld")
    # facade modules: 4 units x 5 floors x 2 blocks = 40 (ground included: entries in module)
    for fl in range(N_FL):
        for u in range(UPF):
            # R39: hero penthouse cell replaces the SW top-floor mock module (BLK1 u0 fl4)
            if bi == 1 and fl == N_FL - 1 and u == 0:
                continue
            place_module(bx0, by0, fl * FH, u)
    # end-gable windows: one per unit band per end per floor (bands S 0-9, N 10.8-19.8)
    for fl in range(N_FL):
        z = fl * FH
        for b, gy in enumerate((by0, by0 + BLK_D - MD)):
            if bi == 1 and fl == N_FL - 1 and b == 0:
                continue  # R39: gable decal of the hero cell (hero west wall takes D1)
            for p in protos:
                if p.name.startswith("FAC_W_"):
                    linked(p, "FAC_WG_%d%d_%d_%s" % (bi, fl, b, p.name[6:]), (bx0, gy, z), "bld")
                    linked(p, "FAC_EG_%d%d_%d_%s" % (bi, fl, b, p.name[6:]),
                           (bx0 + BLK_L, gy + MD, z), "bld", rot_z=math.pi)
    reg_build(blk, "building")
    if bi == 2:
        # R40 ruling: mirror the west block about x=24.3 so its core/service stack
        # lands on the court-facing (east) end - utilities run together between the
        # blocks. Bake the reflection into mesh data (winding flipped) so exported
        # matrices stay right-handed.
        from mathutils import Matrix
        bpy.context.view_layer.update()
        R2 = Matrix.Translation((48.6, 0.0, 0.0)) @ Matrix.Diagonal((-1.0, 1.0, 1.0, 1.0))
        for nm in sorted(set(bpy.data.objects.keys()) - _pre):
            o = bpy.data.objects[nm]
            if o.type != "MESH":
                continue
            if o.data.users > 1:
                o.data = o.data.copy()
            _CM = o.matrix_world.inverted() @ R2 @ o.matrix_world
            o.data.transform(_CM)
            o.data.flip_normals()
        bpy.context.view_layer.update()

for p in protos:
    bpy.data.objects.remove(p, do_unlink=True)

# ---------------------------------------------------------------- pool + ranchos
px0, py0, px1, py1 = POOL
deckx0, decky0, deckx1, decky1 = POOL_DECK
# deck pieces around pool hole
plane("AM_POOLDECK_S", deckx0, decky0, deckx1, py0, 0.06, "M_PAVING", "amen1")
plane("AM_POOLDECK_W", deckx0, py0, px0, decky1, 0.06, "M_PAVING", "amen1")
plane("AM_POOLDECK_E", px1, py0, deckx1, decky1, 0.06, "M_PAVING", "amen1")
plane("AM_POOLDECK_N", deckx0, py1, deckx1, decky1, 0.06, "M_PAVING", "amen1")
reg_pave(POOL_DECK)
# basin + water + coping (basin floor/walls built with terrain)
plane("AM_POOL_WATER", px0 + 0.1, py0 + 0.1, px1 - 0.1, py1 - 0.1, -0.12, "M_WATER", "amen1")
for n, (x0, y0, x1, y1) in enumerate([(px0 - 0.25, py0 - 0.25, px1 + 0.25, py0),
                                      (px0 - 0.25, py1, px1 + 0.25, py1 + 0.25),
                                      (px0 - 0.25, py0, px0, py1),
                                      (px1, py0, px1 + 0.25, py1)]):
    box("AM_POOL_COPING%d" % n, x0, y0, 0.06, x1, y1, 0.14, "M_CONCRETE", "amen1")
# loungers (simple)
for i in range(6):
    lx = px0 + 2.0 + i * 3.6
    box("AM_LOUNGER%d" % i, lx, py1 + 0.2, 0.06, lx + 0.7, py1 + 1.3, 0.45, "M_WHITE_LINE", "amen1")   # on the N deck strip, not the S grass/coping seam (R7 F20)
# R45: east-side loungers on the E deck strip, facing the water (user)
for i in range(3):
    ly = 9.15 + i * 2.5   # 28-Dec: follows the pool shift N (centres y 9.5 / 12.0 / 14.5)
    box("AM_LOUNGER_E%d" % i, 120.6, ly, 0.06, 122.4, ly + 0.7, 0.45, "M_WHITE_LINE", "amen1")
# ranchos
proto_posts = []
for ri, (cx, cy) in enumerate(RANCHO_C):
    for pi, (ox, oy) in enumerate([(-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4), (1.4, 1.4)]):
        box("AM_RANCHO%d_POST%d" % (ri, pi), cx + ox - 0.075, cy + oy - 0.075, 0.06,
            cx + ox + 0.075, cy + oy + 0.075, 2.6, "M_WOOD_DARK", "amen1")
    box("AM_RANCHO%d_ROOF" % ri, cx - 1.9, cy - 1.9, 2.6, cx + 1.9, cy + 1.9, 2.78, "M_WOOD_DARK", "amen1")
    plane("AM_RANCHO%d_SOFFIT" % ri, cx - 1.85, cy - 1.85, cx + 1.85, cy + 1.85, 2.6, "M_TEAK", "amen1")
    box("AM_RANCHO%d_BENCH" % ri, cx - 1.2, cy + 0.9, 0.06, cx + 1.2, cy + 1.35, 0.5, "M_TEAK", "amen1")
    reg_pave((cx - 1.9, cy - 1.9, cx + 1.9, cy + 1.9))

# ---------------------------------------------------------------- dog park
fx0, fy0, fx1, fy1 = DOG
# R17: gate moved to WEST edge (was east, opening straight onto BLK1 west wall);
# apron links gate to west lane
fences = [(fx0, fy0, fx1, fy0 + 0.05), (fx0, fy1 - 0.05, fx1, fy1),
          (fx0, fy0, fx0 + 0.05, (fy0 + fy1) / 2 - 0.75),
          (fx0, (fy0 + fy1) / 2 + 0.75, fx0 + 0.05, fy1),
          (fx1 - 0.05, fy0, fx1, fy1)]
for i, (x0, y0, x1, y1) in enumerate(fences):
    box("AM_DOGFENCE_%d" % i, x0, y0, 0.0, x1, y1, 1.2, "M_WOOD_DARK", "amen2")
plane("AM_DOG_APRON", fx0 - 1.2, (fy0 + fy1) / 2 - 0.8, fx0, (fy0 + fy1) / 2 + 0.8, 0.06, "M_CONCRETE", "amen2")
plane("AM_DOGGROUND", fx0 + 0.05, fy0 + 0.05, fx1 - 0.05, fy1 - 0.05, 0.03, "M_GRASS", "amen2")
box("AM_DOG_AGIL1", fx0 + 2.0, fy0 + 3.0, 0.03, fx0 + 2.6, fy0 + 3.6, 0.5, "M_TEAK", "amen2")
box("AM_DOG_AGIL2", fx0 + 5.0, fy0 + 6.0, 0.03, fx0 + 6.5, fy0 + 6.3, 0.35, "M_ACCENT_AMBER", "amen2")
box("AM_DOG_SHELTER", fx1 - 2.5, fy1 - 2.5, 0.03, fx1 - 1.0, fy1 - 1.0, 1.1, "M_WOOD_DARK", "amen2")
box("AM_DOG_SHELTER_ROOF", fx1 - 2.7, fy1 - 2.7, 1.1, fx1 - 0.8, fy1 - 0.8, 1.25, "M_TEAK", "amen2")

# ---------------------------------------------------------------- gym + coworking pavilions
def pavilion(rect, hgt, name, veranda=False):
    # R17 parity block - IDENTICAL in site_b_build.py; keep in sync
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

# ---------------------------------------------------------------- landscape
# hedge prototypes (linked)
hedge_specs = [(0.0, 4.0, 0.6, 76.0), (149.4, 0.0, 150.0, 76.0),
               (0.0, 79.4, 72.0, 80.0), (78.0, 79.4, 150.0, 80.0)]
for i, (x0, y0, x1, y1) in enumerate(hedge_specs):
    box("HEDGE_%d" % i, x0, y0, 0.0, x1, y1, 1.1, "M_HEDGE", "site")
# trees: prototype trunk+canopy, linked copies
trunk = box("TREE_TRUNK_PROTO", -0.09, -0.09, 0, 0.09, 0.09, 2.8, "M_WOOD_DARK", "site")
canopy_me = bpy.data.meshes.new("TREE_CANOPY_PROTO")
import bmesh
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.6)
bm.to_mesh(canopy_me); bm.free()
canopy = bpy.data.objects.new("TREE_CANOPY_PROTO", canopy_me)
canopy.data.materials.append(M("M_FOLIAGE"))
C["site"].objects.link(canopy)
canopy.location = (0, 0, 3.6)
canopy.hide_render = True; canopy.hide_viewport = True
trunk.hide_render = True; trunk.hide_viewport = True
# 4 m court between bars: green + walk + tree (28-Dec; opens the gable-window faces)
plane("COURT_G", 40.8, 12.0, 44.8, 31.8, 0.02, "M_GRASS", "site")
plane("COURT_W", 42.3, 12.0, 43.3, 31.8, 0.03, "M_PAVING", "site"); reg_pave((42.3, 12.0, 43.3, 31.8))
tree_spots = []
for tx in range(8, 143, 12):
    tree_spots.append((tx, 67.1)); tree_spots.append((tx + 11, 74.9))   # row off the entry sightline (R7 F19)
for tx in range(24, 73, 12):
    tree_spots.append((tx, 35.5))   # 28-Dec: old y28.6 row fell inside the new bar footprints
for tx in range(12, 81, 12):
    tree_spots.append((tx, 5.6))
# R45: on-site wastewater treatment plant (PTAR) per Dossier Corrections Audit §2 item 1
# (package activated-sludge plant + discharge outfall). R48 user: sits on the old hero-A
# pad (x79 slot) the pool-link path still leads to; path terminates at the south fence.
reg_pave((79.5, 12.5, 91.5, 20.5))
box("PTAR_FENCE_S", 79.5, 12.5, 0.0, 91.5, 12.62, 1.8, "M_METAL_MID", "amen1")
box("PTAR_FENCE_N", 79.5, 20.38, 0.0, 91.5, 20.5, 1.8, "M_METAL_MID", "amen1")
box("PTAR_FENCE_W", 79.5, 12.5, 0.0, 79.62, 20.5, 1.8, "M_METAL_MID", "amen1")
box("PTAR_FENCE_E", 91.38, 12.5, 0.0, 91.5, 20.5, 1.8, "M_METAL_MID", "amen1")
box("PTAR_TANK_A", 81.0, 14.0, 0.0, 85.0, 17.0, 2.6, "M_CONCRETE", "amen1")
box("PTAR_TANK_B", 86.0, 14.0, 0.0, 89.0, 16.5, 2.2, "M_CONCRETE", "amen1")
box("PTAR_HUT", 80.0, 18.0, 0.0, 83.0, 20.0, 3.0, "M_STUCCO", "amen1")
# fenced yard is paved, not built: reg_pave only (BUILD_FOOT would inflate coverage)

tree_spots += [(93.2, 26.6), (124.0, 24.0), (122.0, 27.4), (42.8, 22.0)]  # R17: (84,30) removed - stood inside hero A slot; 28-Dec: court tree; R48: (87.5,16.8)/(126.5,16.8)/(122,20) relocated - 87.5 landed inside the PTAR yard on the old hero pad; 28-Dec: pool/ranchos moved N -> (94,24) sat under rancho 1 roof, (122,26) grazed rancho 3 roof
# R18: clamp the ring inside the plot (TREE_CANOPY_23 overflowed the east edge x=150)
# and keep any tree out of the hero A slot rect (envelope + west landing margin).
tree_spots = [(tx, ty) for (tx, ty) in tree_spots
              if 1.5 <= tx <= 148.0 and 1.5 <= ty <= 78.0
              and not (76.0 <= tx <= 92.5 and 23.0 <= ty <= 34.0)]
for i, (tx, ty) in enumerate(tree_spots):
    s = 0.85 + (i % 5) * 0.09
    t = linked(trunk, "TREE_TRUNK_%02d" % i, (tx, ty, 0.0), "site")
    t.scale = (s, s, s)
    c2 = linked(canopy, "TREE_CANOPY_%02d" % i, (tx, ty, 3.6 * s), "site")
    c2.scale = (s, s, s * (1.0 + (i % 3) * 0.12))
bpy.data.objects.remove(trunk, do_unlink=True)
bpy.data.objects.remove(canopy, do_unlink=True)

# ---------------------------------------------------------------- lighting & cameras
sun_data = bpy.data.lights.new("SUN_A", "SUN")
sun_data.energy = 3.5
sun_data.angle = math.radians(0.53)
sun = bpy.data.objects.new("SUN_A", sun_data)
sun.rotation_euler = (math.radians(35.0), 0.0, math.radians(-125.0))  # ~55 deg elevation
C["light"].objects.link(sun)
world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg is not None:
    bg.inputs[0].default_value = (*srgb("A8C8E0"), 1.0)
    bg.inputs[1].default_value = 0.6

def make_cam(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    ob = bpy.data.objects.new(name, cd)
    ob.location = loc
    d = (Vector(target) - Vector(loc))
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    C["light"].objects.link(ob)
    return ob

from mathutils import Vector
cams = {
    "CAM_A_AERIAL": make_cam("CAM_A_AERIAL", (231.9, -92.9, 109.8), (70, 38, 0), 35),     # +14% pullback about look-at: south vertex >=20px inside bottom (R14 F1)
    "CAM_A_ENTRY": make_cam("CAM_A_ENTRY", (75, 95, 9.5), (73, 52, 2), 26),              # raised + wider (R7 F19)
    "CAM_A_POOL": make_cam("CAM_A_POOL", (84, 27, 6), (108, 12, -1.5), 35),              # tilted down: less empty sky (R8 F13); 28-Dec target y +3 follows pool shift
}

# ---------------------------------------------------------------- metrics
plot_area = PLOT_W * PLOT_D
build_area = sum(rect_area(r) for r, c in BUILD_FOOT)
pave_area = sum(rect_area(r) for r in PAVE_FOOT)
greenroof_area = rect_area(DECK)
green_area = max(0.0, plot_area - build_area - pave_area)
res_gross = 2 * N_FL * UPF * MW * MD   # unit areas only: circulation/core live outside the module
metrics_out = {
    "option": "A",
    "plot": {"w_m": PLOT_W, "d_m": PLOT_D, "area_m2": plot_area, "ha": round(plot_area / 10000, 2),
             "note": "[ASSUMPTION - VERIFY LOCALLY] 1.2 ha, flat terrain, entry from north"},
    "massing": {
        "blocks": 2, "storeys": N_FL, "units_per_floor_per_block": UPF, "units_total": N_FL * UPF * 2,
        "module_m": [MW, MD], "block_footprint_m": [BLK_L, BLK_D],
        "bar_type": "double-loaded: 2 bays/side + 1.8 m central corridor + 6 m end core",
        "residential_gross_m2": round(res_gross, 1),
        "net_to_gross_efficiency": round(4000.0 / res_gross, 3),
        "height_m": round(BLK_H + 0.9, 2),
        "pending": "resolved 2026-12-28: hero A module 12.60x9.00, FH 3.0",
    },
    "parking": {
        "type": "2-level structured deck (locked base case per cost dossier)",
        "striped_stalls": stall_count, "required_min": 88,
        "ada_stalls": ada_made, "visitor_stalls": vis_made,
        "stall_m": [stall_w, stripe_len], "aisle_m": 6.0, "level_height_m": DECK_LH,
        "ramp": {"run_m": 18.0, "rise_m": 3.0, "slope": "1:6 (15%)"},
        "deck_footprint_m2": round(rect_area(DECK), 1),
        "note": "entry/exit stubs on north edge; detailed circulation audit at QA gate",
    },
    "land_use": {
        "building_footprint_m2": round(build_area, 1),
        "paved_m2": round(pave_area, 1),
        "coverage_pct": round(100.0 * build_area / plot_area, 1),
        "coverage_target_pct": 35.0,
        "green_plus_paths_m2": round(green_area, 1),
        "green_pct": round(100.0 * green_area / plot_area, 1),
        "green_target_pct": 35.0,
        "green_roof_m2_extra": round(greenroof_area, 1),
    },
    "roads": {"lane_width_m": 6.0, "turning_radius_m": ">=6.0 design intent (fillets not modeled in v02)",
              "sidewalk_m": 1.5, "note": "loop: north road + W/E lanes + south lane"},
    "amenities": {
        "pool_m": [px1 - px0, py1 - py0], "pool_area_m2": round((px1 - px0) * (py1 - py0), 1),
        "pool_deck_m2": round(rect_area(POOL_DECK) - (px1 - px0) * (py1 - py0), 1),
        "ranchos": len(RANCHO_C), "rancho_m": [3.0, 3.0],
        "dog_park_m2": round(rect_area(DOG), 1),
        "gym_m2": round(rect_area(PAVIL_GYM), 1), "coworking_m2": round(rect_area(PAVIL_COW), 1),
        "scope": "hero-grade exteriors only per feasibility brief §0b",
    },
    "objects_total": len(bpy.data.objects),
}
mpath = os.path.join(ROOT, "docs", "site_a_metrics.json")
os.makedirs(os.path.dirname(mpath), exist_ok=True)
with open(mpath, "w", encoding="utf-8") as f:
    json.dump(metrics_out, f, indent=2)
print("METRICS:", json.dumps(metrics_out["land_use"]), "stalls:", stall_count)

# ---------------------------------------------------------------- save
bpy.ops.wm.save_mainfile()
print("SAVED:", bpy.data.filepath)

# ---------------------------------------------------------------- renders
if DO_RENDER:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        gpu = False
        for d in prefs.devices:
            d.use = (d.type in ("OPTIX", "CUDA", "RTX"))
            gpu = gpu or d.use
        if not gpu:
            for d in prefs.devices:
                d.use = True
            scene.cycles.device = "CPU"
        else:
            scene.cycles.device = "GPU"
    except Exception as e:
        print("GPU setup failed, CPU fallback:", e)
        scene.cycles.device = "CPU"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    rdir = os.path.join(ROOT, "renders", "preview")
    os.makedirs(rdir, exist_ok=True)
    shot_map = {"site_a_aerial": cams["CAM_A_AERIAL"], "site_a_entry": cams["CAM_A_ENTRY"],
                "site_a_pool": cams["CAM_A_POOL"]}
    for fname, cam in shot_map.items():
        scene.camera = cam
        scene.render.filepath = os.path.join(rdir, fname + ".png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED:", scene.render.filepath)

print("SITE_A_BUILD_DONE objects=%d" % len(bpy.data.objects))
