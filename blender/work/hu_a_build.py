# =====================================================================
# HUA PART 1 — core: scene, collections, materials, helpers, solver,
#               room data, structure (slabs/floors/ceilings/roof/walls)
# Hero Unit A : 100 m2 net apartment, Costa Rica 40-unit dev (Option A)
# Modern tropical-minimalist. 1 BU = 1 m. Standalone unit.
# Origin: apartment interior SW corner (0,0,0); +X east, +Y north, +Z up.
# =====================================================================
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix

ROOT = r"C:\Users\kenic\Documents\realestate"
BLEND_OUT = os.path.join(ROOT, "blender", "work", "hu_a.blend")
SCHED_OUT = os.path.join(ROOT, "blueprints", "opt_A", "hero_a_room_schedule.json")

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'
scn.unit_settings.scale_length = 1.0
scn.unit_settings.length_unit = 'METERS'

# ---------------------------------------------------------- collections
COL_NAMES = ["00_Site_Terrain_Roads", "01_Parking_Allocation",
             "02_Amenities_Pool_Ranchos", "03_Amenities_Gym_Cowork_DogPark",
             "04_Buildings_Shells_Instanced", "05_Hero_Unit_100m2_Interior",
             "06_Lighting_Cameras", "07_Blueprint_Helpers"]
COL = {}
for n in COL_NAMES:
    c = bpy.data.collections.new(n)
    scn.collection.children.link(c)
    COL[n] = c
C_HERO = COL["05_Hero_Unit_100m2_Interior"]
C_LC = COL["06_Lighting_Cameras"]
C_BP = COL["07_Blueprint_Helpers"]

# ------------------------------------------------------------ materials
def lin(hexstr):
    h = hexstr.lstrip('#')
    def s2c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (s2c(int(h[0:2], 16)), s2c(int(h[2:4], 16)), s2c(int(h[4:6], 16)), 1.0)

MAT_DEF = [
    ("Stucco Warm White",             "#E8DCC8", 0.0, 0.90),  # R18: walls off-white, distinct from ceilings
    ("Concrete Light",                "#D8D3C8", 0.0, 0.75),
    ("Concrete Board-Formed",         "#C6C0B3", 0.0, 0.80),
    ("Wood Teak Warm",                "#B08356", 0.0, 0.50),
    ("Wood Ipe Dark Accent",          "#4F3A2A", 0.0, 0.55),
    ("Glass Clear Green",             "#E8F1EC", 0.0, 0.04),
    ("Glass Bronze Tint",             "#D9C9AE", 0.0, 0.08),
    ("Pool Water",                    "#45B3A8", 0.0, 0.05),
    ("Terrazzo Deck",                 "#DFD2BC", 0.0, 0.30),
    ("Pavers",                        "#A89F91", 0.0, 0.85),
    ("Asphalt",                       "#6E6A63", 0.0, 0.95),
    ("Soil / Mulch",                  "#5A4632", 0.0, 1.00),
    ("Grass Lawn",                    "#4C7C4A", 0.0, 0.85),
    ("Foliage Canopy Deep",           "#2E5D3A", 0.0, 0.65),
    ("Foliage Light Sage",            "#8FA96B", 0.0, 0.70),
    ("Metal Dark Bronze",             "#3E3226", 1.0, 0.35),
    ("Metal Matte Black Powder-Coat", "#26241F", 0.1, 0.50),
    ("Interior Oak Floor",            "#C2996B", 0.0, 0.40),
    ("Quartz Countertop",             "#E3E0D6", 0.0, 0.20),
    ("Cabinetry Matte Lacquer",       "#AEB6A6", 0.0, 0.50),  # R18: sage lacquer, breaks the white run
    ("Upholstery Weave",              "#D8CFC2", 0.0, 0.95),
]
MAT = {}
for name, hx, met, rough in MAT_DEF:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = lin(hx)
    b.inputs["Metallic"].default_value = met
    b.inputs["Roughness"].default_value = rough
    if name.startswith("Glass"):
        for key in ("Transmission Weight", "Transmission"):
            if key in b.inputs:
                b.inputs[key].default_value = 1.0
                break
        b.inputs["IOR"].default_value = 1.45
    MAT[name] = m

def extra_mat(name, hx, rough=0.6, met=0.0, alpha=1.0, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = lin(hx)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = met
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        if hasattr(m, "blend_method"):
            m.blend_method = 'BLEND'
    if emit:
        for key in ("Emission Color", "Emission"):
            if key in b.inputs:
                b.inputs[key].default_value = lin(emit)
                break
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = emit_str
    MAT[name] = m
    return m

extra_mat("Privacy Frosted Glass", "#E8F1EC", 0.5, alpha=0.55)
extra_mat("Shade Screen Dark", "#2A2620", 0.7, alpha=0.92)
extra_mat("Art Canvas Sand", "#D8CFC2", 0.8)
extra_mat("Art Canvas Teal", "#147D6F", 0.7)
extra_mat("Linen White", "#EFEAE0", 0.9)
extra_mat("Rug Sand", "#CBBBA2", 0.95)
extra_mat("Fixture Porcelain", "#F4F2EC", 0.15)
extra_mat("Mirror Silver", "#DDE3E6", 0.05, 1.0)
extra_mat("Appliance Steel", "#B9BDC1", 0.35, 0.85)
extra_mat("Dark Glass Cooktop", "#17181A", 0.15)
extra_mat("Ground Context", "#9AA77E", 0.9)

# ------------------------------------------------------- mesh helpers
def box(name, x0, x1, y0, y1, z0, z1, mat, coll=None, bevel=0.0):
    coll = coll or C_HERO
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(Matrix.Diagonal((max(x1 - x0, 1e-6), max(y1 - y0, 1e-6),
                                  max(z1 - z0, 1e-6), 1.0)))
    bm.transform(Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    if bevel > 0:
        mod = ob.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel; mod.segments = 2; mod.limit_method = 'ANGLE'
    return ob

def cyl(name, cx, cy, z0, z1, r, mat, coll=None, verts=24, r2=None):
    coll = coll or C_HERO
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r,
                          radius2=(r if r2 is None else r2), depth=max(z1 - z0, 1e-6))
    bm.transform(Matrix.Translation((cx, cy, (z0 + z1) / 2)))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    return ob

def ico(name, cx, cy, cz, r, mat, coll=None, scale=(1, 1, 1), smooth=True):
    coll = coll or C_HERO
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    bm.transform(Matrix.Diagonal((*scale, 1.0)))
    bm.transform(Matrix.Translation((cx, cy, cz)))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    coll.objects.link(ob)
    return ob

# -------------------------------------------------------------- solver
T = 0.10            # partition thickness
TW = 0.20           # exterior wall thickness
DS = 4.20           # south band clear depth (terrace side)
DC = 1.30           # CORRIDOR clear width (R16 rule >= 1.10; addendum NET>=100.0)
DN = 2.90           # north band clear depth
D = DS + T + DC + T + DN   # 8.60 interior depth (N-S): 4.20+0.10+1.30+0.10+2.90
CH = 2.70           # clear ceiling height

# ---------------- FINAL LAYOUT (R18 LOCK: foyer deleted, entry on corridor) --
# R16: no room entered through another bedroom; every private room opens off
# a proper corridor.  R18 (binding): foyer DELETED - the front door opens
# DIRECTLY onto the corridor; freed foyer footprint -> Bedroom 2; living
# trimmed modestly for kitchen + laundry.  Topology:
#   SOUTH BAND (y 0..4.20, terrace side, x 0..8.40):
#     Living/Dining [0,4.10] | Kitchen [4.20,6.60] | Laundry [6.70,8.40]
#   CORRIDOR SPINE (y 4.30..5.60, clear 1.30, x 0..8.40) - touches the west
#     exterior wall; ENTRY D1 sits on the WEST face inside the corridor span
#     (y 4.40..5.30) so the front door opens straight onto the corridor.
#   NORTH BAND (y 5.70..8.60, x 0..8.40):
#     Bedroom2 [0,4.20] (absorbed the old foyer footprint) | Bed3/Study
#     [4.30,6.60] | Bath2 [6.70,8.40].  D2 retired with the foyer.
#   MASTER-SUITE ZONE (x 8.50..12.20, FULL depth y 0..8.60, separated from
#     the corridor by MST_W partition x 8.40..8.50):
#     Master Bedroom y 0..5.60 (door D9 on MST_W into the corridor; slider S2
#     south; window W10 east) + north strip y 5.70..8.60 split WIC [8.50,10.20]
#     (D10) / Master Bath [10.30,12.20] (D11) - BOTH open off the MASTER ONLY
#     (conventional en-suite pair, doors on BAND_N strip; no enfilade: each
#     has its own door from the master bedroom).
#   Every bedroom/bath/laundry door opens DIRECTLY off the corridor (D5..D8);
#   living/dining open via cased opening D3 >= 1.50 (2.40); kitchen cased D4.
#   Door graph: EXT -D1-> Corridor -{D3,D4,D5,D6,D7,D8,D9}->
#   Living/Kitchen/Laundry/Bed2/Bed3/Bath2/Master; Master -{D10,D11}-> WIC/
#   Master Bath.  No bedroom is reached through another bedroom; the only
#   through-room paths are en-suite (master -> its own WIC/bath).
#   NET = 100.30 -> reported 100.3 (R16 addendum: usable NET >= 100.0 BINDING).
LIV_W = 4.10     # living/dining width (south band; R18 trim -0.30)
KIT_W = 2.40     # kitchen width (south band; R18 +0.10)
LND_W = 1.70     # laundry width (south band; R18 +0.20)
B2_W = 3.25      # bedroom-2 width (north band; R51 user: equalized w/ bed3 so both fit a closet)
B3_W = 3.25      # bed3/study width (north band; R51 user: equalized w/ bed2, closet on east wall)
BA2_W = 1.70     # bath-2 width (north band; R18 +0.20)
MSZ_W = 3.70     # master-suite zone width (x 8.50..12.20)
WIC_W = 1.70     # WIC width (master-suite north strip)
MB_W = 1.90      # master bath width (master-suite north strip)
# MS_D (master depth) derived below from the y-layout: MS_D = Y_BS1 + DC.

# y-layout (locked): south band 0..DS | BAND_S part DS..DS+T | corridor
# DS+T..DS+T+DC | BAND_N part ..+T | north band ..+T..D
Y_BS0 = DS                 # 4.20 BAND_S south face
Y_BS1 = DS + T             # 4.30 corridor south face
Y_BN0 = Y_BS1 + DC         # 5.60 BAND_N south face
Y_BN1 = Y_BN0 + T          # 5.70 north band south face
assert abs(Y_BN1 + DN - D) < 1e-9
MS_D = Y_BS1 + DC          # 5.60 master depth (up to BAND_N south face)
assert abs(MS_D + T + DN - D) < 1e-9, "master strip does not close on D"

def layout():
    """Room rects + key x-coords (R18 topology; widths LOCKED above)."""
    x_liv1 = LIV_W                       # 4.10 living east edge
    x_kit0 = x_liv1 + T                  # 4.20 kitchen west
    x_kit1 = x_kit0 + KIT_W              # 6.60 kitchen east
    x_lnd0 = x_kit1 + T                  # 6.70 laundry west
    x_lnd1 = x_lnd0 + LND_W              # 8.40 laundry east = corridor east end
    x_m0 = x_lnd1                        # 8.40 MST_W partition west face
    x_mz0 = x_m0 + T                     # 8.50 master-zone west (master/WIC/bath)
    x_wic1 = x_mz0 + WIC_W               # 10.20 WIC east
    x_mb0 = x_wic1 + T                   # 10.30 master bath west
    x_mb1 = x_mb0 + MB_W                 # 12.20 = W (zone closes exactly)
    # north band (y 5.70..8.60), west -> east (R18: no foyer; bed2 from x=0):
    x_b21 = B2_W                         # 4.20 bed2 east
    x_b30 = x_b21 + T                    # 4.30 bed3 west
    x_b31 = x_b30 + B3_W                 # 6.60 bed3 east
    x_ba20 = x_b31 + T                   # 6.70 bath2 west
    x_ba21 = x_ba20 + BA2_W              # 8.40 = x_lnd1 (north band closes)
    rooms = [
        ("Living / Dining",   0.0,    0.0,    LIV_W, DS,    "Interior Oak Floor"),
        ("Kitchen",           x_kit0, 0.0,    KIT_W, DS,    "Terrazzo Deck"),
        ("Laundry",           x_lnd0, 0.0,    LND_W, DS,    "Terrazzo Deck"),
        ("Bedroom 2",         0.0,    Y_BN1,  B2_W,  DN,    "Interior Oak Floor"),
        ("Bedroom 3 / Study", x_b30,  Y_BN1,  B3_W,  DN,    "Interior Oak Floor"),
        ("Bath 2",            x_ba20, Y_BN1,  BA2_W, DN,    "Terrazzo Deck"),
        ("Corridor",          0.0,    Y_BS1,  x_lnd1, DC,   "Interior Oak Floor"),
        ("Master Bedroom",    x_mz0,  0.0,    MSZ_W, MS_D,  "Interior Oak Floor"),
        ("WIC",               x_mz0,  Y_BN1,  WIC_W, DN,    "Interior Oak Floor"),
        ("Master Bath",       x_mb0,  Y_BN1,  MB_W,  DN,    "Terrazzo Deck"),
    ]
    return {"W": x_mb1, "rooms": rooms,
            "x": dict(liv1=x_liv1, kit0=x_kit0, kit1=x_kit1, lnd0=x_lnd0,
                      lnd1=x_lnd1, m0=x_m0, mz0=x_mz0, wic1=x_wic1, mb0=x_mb0,
                      mb1=x_mb1, b21=x_b21, b30=x_b30,
                      b31=x_b31, ba20=x_ba20, ba21=x_ba21)}

def net_of():
    return sum(w * d for (_, _, _, w, d, _) in layout()["rooms"])

# ---------------------------------------------------------------- solve
# Widths LOCKED (R18): south band 4.10+2.40+1.70 + 2 walls = 8.40; north band
# 4.20+2.30+1.70 + 2 walls = 8.40; master-suite zone 3.70.  8.40+T+3.70
# = 12.20 = W exactly.  Depth 4.20+T+1.30+T+2.90 = 8.60.
# NET = 100.30 -> reported 100.3.  R16 addendum BINDING: usable NET >= 100.0
# (sum of usable rects, walls outside per D20); corridor 1.30 >= 1.10.
LY = layout()
W = LY["W"]
assert abs(W - 12.20) < 1e-9, "plan does not close on 12.20 interior width"
NET = sum(w * d for (_, _, _, w, d, _) in LY["rooms"])
assert abs(NET - 100.0) <= 0.5, "NET outside 100.0 +/-0.5 tolerance"
assert NET >= 100.0 - 1e-9, "NET below 100.0 (R16 addendum: >= 100.0 BINDING)"
assert DC >= 1.10, "corridor clear width below 1.10 (R16 rule)"
assert abs(LY["x"]["ba21"] - LY["x"]["lnd1"]) < 1e-9, \
    "north band does not close on south band at x=8.40"
assert LIV_W >= 4.00 and MSZ_W >= 3.50 and B2_W >= 3.20, "layout sanity failed"
ROOMS = LY["rooms"]
XS = LY["x"]
TERRACE_W = W + 2 * TW - 0.40     # clear terrace width between parapet returns
TERRACE_D = 3.20                  # clear terrace depth (south of facade)
TERRACE_AREA = TERRACE_W * TERRACE_D
GROSS = W * D + TERRACE_AREA      # interior envelope (incl partitions) + terrace

print(f"[HUA][SOLVER] W={W:.4f}  D={D:.2f}  corridor clear={DC:.2f}")
print(f"[HUA][SOLVER] NET={NET:.4f}  TERRACE={TERRACE_AREA:.2f}  GROSS={GROSS:.2f}")
for r in ROOMS:
    print(f"[HUA][ROOM] {r[0]:<20s} x0={r[1]:7.3f} y0={r[2]:6.3f} "
          f"w={r[3]:6.3f} d={r[4]:5.3f} A={r[3]*r[4]:7.3f}")

# ============================================================ structure
M_STUCCO = MAT["Stucco Warm White"]
M_CONC = MAT["Concrete Light"]
M_OAK = MAT["Interior Oak Floor"]
M_TERRZ = MAT["Terrazzo Deck"]
M_IPE = MAT["Wood Ipe Dark Accent"]
M_TEAK = MAT["Wood Teak Warm"]
M_BRONZE = MAT["Metal Dark Bronze"]
M_GLASS = MAT["Glass Clear Green"]
M_QUARTZ = MAT["Quartz Countertop"]
M_LACQ = MAT["Cabinetry Matte Lacquer"]
M_UPH = MAT["Upholstery Weave"]
M_PORT = MAT["Fixture Porcelain"]

# floor slab (structural; finishes sit on top, top of finish z=0)
box("HUA_SLAB_ROOF_FLOOR_SLAB", -TW - 0.30, W + TW + 0.30,
    -TW - TERRACE_D - 0.30, D + TW + 0.30, -0.25, -0.02, M_CONC)

# room floor finishes (top z = 0)
for i, (nm, x0, y0, w, d, fm) in enumerate(ROOMS):
    safe = nm.replace(" ", "_").replace("/", "-")
    box(f"HUA_FLOOR_R{i:02d}_{safe}", x0, x0 + w, y0, y0 + d, -0.02, 0.0, MAT[fm])

# terrace floor finish + fascia
box("HUA_TERRACE_FLOOR_FINISH", -TW - 0.10, W + TW + 0.10, -TW - TERRACE_D, -TW,
    -0.02, 0.0, M_TERRZ)
box("HUA_TERRACE_SLAB_FASCIA_S", -TW - 0.30, W + TW + 0.30,
    -TW - TERRACE_D - 0.30, -TW - TERRACE_D, -0.25, 0.05, M_CONC)
box("HUA_TERRACE_SLAB_FASCIA_E", W + TW + 0.10, W + TW + 0.30,
    -TW - TERRACE_D, -TW, -0.25, 0.05, M_CONC)
box("HUA_TERRACE_SLAB_FASCIA_W", -TW - 0.30, -TW - 0.10,
    -TW - TERRACE_D, -TW, -0.25, 0.05, M_CONC)

# ceilings (ROOF/CEILING in name => dollhouse-hideable).  Spans interior only
# (0..W, 0..D) so no face is coplanar with the exterior wall faces (z-fight).
box("HUA_CEILING_MAIN", 0.0, W, 0.0, D, CH, CH + 0.12, M_STUCCO)

# roof slab + deep eaves + teak soffits + parapet
EAVE_S = 1.50   # south projection beyond terrace edge (>=1.2 required)
EAVE_N = 0.60
EAVE_E = 0.60
RZ0, RZ1 = CH + 0.12, CH + 0.34
RX0, RX1 = -TW - EAVE_E, W + TW + EAVE_E
RY0, RY1 = -TW - TERRACE_D - EAVE_S, D + TW + EAVE_N
box("HUA_SLAB_ROOF_MAIN", RX0, RX1, RY0, RY1, RZ0, RZ1, M_CONC)
box("HUA_SLAB_ROOF_SOFFIT_S", RX0, RX1, RY0, RY0 + 0.06, RZ0 - 0.03, RZ0, M_TEAK)
box("HUA_SLAB_ROOF_SOFFIT_E", W + TW, RX1, -TW - TERRACE_D, D + TW,
    RZ0 - 0.03, RZ0, M_TEAK)
box("HUA_SLAB_ROOF_SOFFIT_W", RX0, -TW, -TW - TERRACE_D, D + TW,
    RZ0 - 0.03, RZ0, M_TEAK)
box("HUA_SLAB_ROOF_PARAPET_S", RX0, RX1, RY0, RY0 + 0.12, RZ1, RZ1 + 0.45, M_STUCCO)
box("HUA_SLAB_ROOF_PARAPET_N", RX0, RX1, RY1 - 0.12, RY1, RZ1, RZ1 + 0.45, M_STUCCO)
box("HUA_SLAB_ROOF_PARAPET_E", RX1 - 0.12, RX1, RY0, RY1, RZ1, RZ1 + 0.45, M_STUCCO)
box("HUA_SLAB_ROOF_PARAPET_W", RX0, RX0 + 0.12, RY0, RY1, RZ1, RZ1 + 0.45, M_STUCCO)

# ---------------------------------------------------------------- walls
WALL_H = CH + 0.12
box("HUA_WALL_EXT_SOUTH", -TW, W + TW, -TW, 0.0, 0.0, WALL_H, M_STUCCO)
box("HUA_WALL_EXT_NORTH", -TW, W + TW, D, D + TW, 0.0, WALL_H, M_STUCCO)
box("HUA_WALL_EXT_WEST", -TW, 0.0, -TW, D + TW, 0.0, WALL_H, M_STUCCO)
box("HUA_WALL_EXT_EAST", W, W + TW, -TW, D + TW, 0.0, WALL_H, M_STUCCO)

# partitions (R18 topology; 8 pieces, all OUTSIDE room rects per D20)
box("HUA_PARTITION_BAND_S", 0.0, XS["lnd1"], Y_BS0, Y_BS1, 0.0, CH, M_STUCCO)   # south band | corridor (x 0..8.40)
box("HUA_PARTITION_BAND_N", 0.0, W, Y_BN0, Y_BN1, 0.0, CH, M_STUCCO)            # corridor/north | band + master strip (x 0..12.20)
box("HUA_PARTITION_LIV_KIT", LIV_W, LIV_W + T, 0.0, DS, 0.0, CH, M_STUCCO)      # living | kitchen
box("HUA_PARTITION_KIT_LND", XS["kit1"], XS["lnd0"], 0.0, DS, 0.0, CH, M_STUCCO) # kitchen | laundry
box("HUA_PARTITION_B2_B3", XS["b21"], XS["b30"], Y_BN1, D, 0.0, CH, M_STUCCO)   # bed2 | bed3
box("HUA_PARTITION_B3_BA2", XS["b31"], XS["ba20"], Y_BN1, D, 0.0, CH, M_STUCCO) # bed3 | bath2
box("HUA_PARTITION_MST_W", XS["m0"], XS["mz0"], 0.0, D, 0.0, CH, M_STUCCO)      # corridor/laundry | master suite (full depth)
box("HUA_PARTITION_WIC_MB", XS["wic1"], XS["mb0"], Y_BN1, D, 0.0, CH, M_STUCCO) # WIC | master bath (strip)
# R18: partitions get a darker greige so wall joins read in walk mode
M_INT_A = bpy.data.materials.new("Stucco Interior Greige")
M_INT_A.use_nodes = True
_bia = M_INT_A.node_tree.nodes.get("Principled BSDF")
_bia.inputs["Base Color"].default_value = lin("#C9BFAE")
_bia.inputs["Roughness"].default_value = 0.9
for _ob in bpy.data.objects:
    if _ob.name.startswith("HUA_PARTITION"):
        _ob.data.materials[0] = M_INT_A

# site context ground (for exterior renders).  Top z=-0.24 overlaps the slab
# bottom (-0.25) so there is no floating 1 cm shadow gap at the plinth line.
box("HUA_SITE_GROUND", -30, W + 30, -40, D + 30, -0.30, -0.24, MAT["Ground Context"],
    coll=C_HERO)

print("[HUA][P1] structure done. objects:", len(C_HERO.objects))# ============================================================================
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

def _frame_x(name, a0, a1, t0, t1, hei, leaf, op=''):
    """E-W wall frame ring (jambs 0..hei-FW-DLI, head above) + optional leaf.
    Handle always on the MIN-y leaf face (interior side for every door here).
    R60: leaf name carries hinge side + open direction (<h><op>_LEAF) so the
    viewer pivots/swings on the authored jamb instead of a fixed min edge."""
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
    hn = 'r' if leaf == 'r' else 'l'
    box(f"HUA_{name}_{hn}{op}_LEAF", la, lb, ya, yb, lz0, lz1,
        M_LACQ if leaf == 'entry' else M_TEAK, C_HERO, 0.004)
    hx = (lb - 0.10) if leaf != 'r' else (la + 0.10)
    box(f"HUA_{name}_HND", hx - 0.06, hx + 0.06, ya - 0.025, ya,
        1.00, 1.03, M_BRONZE, C_HERO, 0.003)

def _frame_y(name, a0, a1, t0, t1, hei, leaf, op=''):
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
    hn = 'r' if leaf == 'r' else 'l'
    box(f"HUA_{name}_{hn}{op}_LEAF", xa, xb, la, lb, lz0, lz1,
        M_LACQ if leaf == 'entry' else M_TEAK, C_HERO, 0.004)
    hy = (lb - 0.10) if leaf != 'r' else (la + 0.10)
    box(f"HUA_{name}_HND", xa - 0.025, xa, hy - 0.06, hy + 0.06,
        1.00, 1.03, M_BRONZE, C_HERO, 0.003)

def door(name, wall_name, ax, a0, a1, t0, t1, hinge='l', entry=False, op=''):
    """Framed door assembly.  ax='x': opening a0..a1 along x, wall y t0..t1.
       ax='y': opening a0..a1 along y, wall x t0..t1.
       hinge 'l'/'r' = min/max jamb; only affects handle side (leaf closed)."""
    cut_opening(wall_name,
                a0, a1, t0 - 0.02, t1 + 0.02, -0.01, WHT) if ax == 'x' else \
        cut_opening(wall_name,
                    t0 - 0.02, t1 + 0.02, a0, a1, -0.01, WHT)
    lf = 'entry' if entry else hinge
    if ax == 'x':
        _frame_x(name, a0, a1, t0, t1, WHT, lf, op='E' if entry else op)
    else:
        _frame_y(name, a0, a1, t0, t1, WHT, lf, op='E' if entry else op)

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
    ("D6_BED2COR", "door",  "HUA_PARTITION_BAND_N",   'x', 1.55, 2.35, Y_BN0, Y_BN1, 'l', 'N', "Bedroom 2", "Corridor"),
    # bedroom 3 -> corridor (door 0.80, hinged EAST, opens north into bed3)
    ("D7_BED3COR", "door",  "HUA_PARTITION_BAND_N",   'x', 4.55, 5.35, Y_BN0, Y_BN1, 'r', 'N', "Bedroom 3 / Study", "Corridor"),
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
             entry=(_kind == "entry"), op=(_op if _kind != "entry" else 'E'))
    OPENINGS.append(dict(tag=_tag, kind=_kind, wall=_wall, ax=_ax,
                         a0=round(_a0, 3), a1=round(_a1, 3),
                         t0=round(_t0, 3), t1=round(_t1, 3),
                         hinge=_hg, opens=_op, frm=_frm, to=_to,
                         width=round(_a1 - _a0, 3), head_z=WHT))

print("[HUA][P2A] doors done. objects:", len(C_HERO.objects))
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
    # R44 ruling: hero north face looks into BLK1's central hall after the penthouse-cell
    # move + mirror - no windows there; wall stays solid (schedule EXT N superseded).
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
# ============================================================================
# hu_a_p3_fitout.py : STRUCTURE-ONLY fit-out (R18 lock).  Built-in
# millwork + fixtures + terrace railing/planters ONLY.  NO furniture, NO
# staging props, NO decor (beds/sofas/tables/rugs/art are p3b scope).
# Every placement below was checked against the locked door swing arcs (p2a):
#   D1 entry sweep  WEST face x 0..0.90, y 4.40..5.30 (corridor: NO built-ins)
#   D5 laundry      x 7.25..8.05, y 3.50..4.30  (W/D south y<=0.65, shelf y<=2.50)
#   D6 bed2         x 1.55..2.35, y 5.60..6.40  (bed2: closet CLO_B2 x<=1.45 south wall)
#   D7 bed3         x 4.55..5.35, y 5.60..6.40  (bed3: desk x<=3.95 west, closet east wall)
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
    box(f"{name}_TANK", x_tank0, x_tank1, y0, y1, 0.0, 0.72, M_PORT,
        C_HERO, 0.006)
    bx0, bx1 = (bowl_west, x_tank0) if bowl_west < x_tank0 else (x_tank1, bowl_west)
    ym = (y0 + y1) / 2.0
    box(f"{name}_BOWL", bx0, bx1, ym - 0.25, ym + 0.25, 0.0, 0.40, M_PORT,
        C_HERO, 0.006)
    box(f"{name}_SEAT", bx0 + 0.03, bx1 - 0.03, ym - 0.22, ym + 0.22,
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
# R56 (user): the free-standing green wardrobe (HUA_B2_WARD, lacquer) is DELETED;
# bedroom storage is the built-in wall casework in bed2/bed3 (CLO_B2 / CLO_B3).

# ---------------------------------------------------------------- bath 2
# 28-Dec rebuild (user: cramped / wrong scale). Realistic 1.7 x 2.9 m layout:
# back = full-width 0.95 m deep walk-in shower (y 7.65..8.60) with a glass screen
# x 6.70..7.60 (+ rail/post) and the 0.80 m entry gap on the x 7.60..8.40 side,
# straight ahead of D8. Vanity 0.50 deep x 0.76 on the x 6.70 wall beside the
# door (front 5.39 scene; D8 sweep reaches 5.25). WC on the same wall facing the
# room: tank x 6.72..6.94, bowl to x 7.38 -> 1.02 m clear aisle to the far wall.
box("HUA_B2_SH_TRAY", 6.70, 8.40, 7.65, 8.60, 0.0, 0.04, M_PORT, C_HERO, 0.005)
box("HUA_B2_SH_GL_S", 6.70, 7.60, 7.65, 7.67, 0.04, 2.00, M_GLASS, C_HERO)
box("HUA_B2_SH_RAIL", 6.70, 7.62, 7.64, 7.68, 2.00, 2.04, M_BRONZE, C_HERO)
box("HUA_B2_SH_POST", 7.585, 7.615, 7.645, 7.685, 0.04, 2.04, M_BRONZE, C_HERO)
cyl("HUA_B2_SH_HEADARM", 7.20, 8.12, 2.04, CH, 0.015, M_BRONZE, C_HERO, 12)
cyl("HUA_B2_SH_HEAD", 7.20, 8.12, 2.00, 2.04, 0.11, M_BRONZE, C_HERO, 20)
box("HUA_B2_SH_MIX", 8.36, 8.40, 8.05, 8.25, 1.00, 1.12, M_BRONZE, C_HERO, 0.004)
box("HUA_B2V_BASE", 6.70, 7.18, 5.82, 6.58, 0.0, 0.82, M_LACQ, C_HERO, 0.004)
box("HUA_B2V_TOP", 6.70, 7.21, 5.79, 6.61, 0.82, 0.86, M_QUARTZ, C_HERO)
basin("HUA_B2V_BASIN", 6.80, 7.10, 6.02, 6.38, 0.86, 0.98)
cyl("HUA_B2V_TAPPOST", 6.76, 6.20, 0.86, 1.13, 0.018, M_BRONZE, C_HERO, 12)
box("HUA_B2V_TAPSPOUT", 6.76, 7.00, 6.185, 6.215, 1.10, 1.13, M_BRONZE, C_HERO)
box("HUA_B2V_MIRROR", 6.70, 6.72, 5.85, 6.55, 1.20, 1.85, M_MIRR, C_HERO)
wc("HUA_B2_WC", 6.72, 6.94, 6.82, 7.42, 7.38)

# ---------------------------------------------------------------- master bath
# 28-Dec rebuild, mirrored scheme: full-width walk-in shower y 7.65..8.60 with
# glass screen x 10.30..11.25 on the WC/vanity side and the entry gap at
# x 11.25..12.20 (west aisle). Vanity 0.50 x 0.76 beside D11; WC on the x 10.30
# wall facing the room -> 1.22 m clear aisle (was a 0.62 m pinch).
box("HUA_MB_SH_TRAY", 10.30, 12.20, 7.65, 8.60, 0.0, 0.04, M_PORT, C_HERO, 0.005)
box("HUA_MB_SH_GL_S", 10.30, 11.25, 7.65, 7.67, 0.04, 2.00, M_GLASS, C_HERO)
box("HUA_MB_SH_RAIL", 10.28, 11.27, 7.64, 7.68, 2.00, 2.04, M_BRONZE, C_HERO)
box("HUA_MB_SH_POST", 11.235, 11.265, 7.645, 7.685, 0.04, 2.04, M_BRONZE, C_HERO)
cyl("HUA_MB_SH_HEADARM", 11.72, 8.12, 2.04, CH, 0.015, M_BRONZE, C_HERO, 12)
cyl("HUA_MB_SH_HEAD", 11.72, 8.12, 2.00, 2.04, 0.11, M_BRONZE, C_HERO, 20)
box("HUA_MB_SH_MIX", 12.16, 12.20, 8.05, 8.25, 1.00, 1.12, M_BRONZE, C_HERO, 0.004)
box("HUA_MBV_BASE", 10.32, 10.82, 5.82, 6.58, 0.0, 0.82, M_LACQ, C_HERO, 0.004)
box("HUA_MBV_TOP", 10.30, 10.85, 5.79, 6.61, 0.82, 0.86, M_QUARTZ, C_HERO)
basin("HUA_MBV_BASIN", 10.42, 10.74, 6.02, 6.38, 0.86, 0.98)
cyl("HUA_MBV_TAPPOST", 10.37, 6.20, 0.86, 1.13, 0.018, M_BRONZE, C_HERO, 12)
box("HUA_MBV_TAPSPOUT", 10.37, 10.64, 6.185, 6.215, 1.10, 1.13, M_BRONZE, C_HERO)
box("HUA_MBV_MIRROR", 10.30, 10.32, 5.85, 6.55, 1.20, 1.85, M_MIRR, C_HERO)
wc("HUA_MB_WC", 10.32, 10.54, 6.82, 7.42, 10.98)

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
# hu_a_p3b_decor.py : HERO A interior decoration pass (R16 redo lock; additive,
# before p4 render rig).  Placement inside room rects, clear of door swings /
# window bands / sliders (arcs per notes R16-1).  Built-ins stay p3 scope:
# NO decor wardrobe in bed2 (p3 owns HUA_B2_WARD x3.62..4.20 y5.70..7.30).
# box(name, x0, x1, y0, y1, z0, z1, mat, coll, bevel)  [p1 convention]
import os

C = C_HERO
def extra(name, hx, rough=0.9):
    try:
        extra_mat(name, hx, rough)
    except Exception:
        pass
    return MAT[name]

M_SLATE = extra("Fabric Slate", "#5A6672", 0.95)
M_SAND = extra("Fabric Sand", "#C9BBA8", 0.95)
M_RUG = extra("Rug Warm", "#B98D6F", 1.0)
M_PLANT = extra("Plant Green", "#3F7349", 0.8)
M_RATTAN = extra("Rattan Warm", "#8A6F4D", 0.8)
M_SCREEN = extra("Screen Black", "#141414", 0.4)
M_POT = extra("Pot Clay", "#9C6B4F", 0.8)
M_MIRR = MAT["Mirror Silver"]
LIN = MAT["Linen White"]

def b(name, x0, x1, y0, y1, z0, z1, m):
    box(name, x0, x1, y0, y1, z0, z1, m, C)
def plant(name, cx, cy, z0=0.0):
    cyl(name + "_POT", cx, cy, z0, z0 + 0.35, 0.16, M_POT, C)
    cyl(name + "_CNOPY", cx, cy, z0 + 0.35, z0 + 1.15, 0.28, M_PLANT, C, r2=0.10)

# ---- Living / Dining [0,0,4.1,4.2] (S1 slider x1.00..3.40; W8 west y1.20..2.80;
#      D3 cased x1.00..3.40 north; east wall P_KIT at 4.10 per R18).
#      Walk line from D3 kept x1.75..3.40. ----
# 28-Dec: TV was on the south wall facing north while the sofa faces east (+x).
# Move the console + wall-mounted TV to the WEST wall (scene east, x 12.6) south
# of W8 (window y 1.20..2.80), so the screen faces the sofa; shift the seating
# group 0.60 south to centre it on the TV (rug/sofa/coffee stay clear of dining).
b("HUA_DEC_TV_C", 0.10, 0.50, 0.15, 1.05, 0.0, 0.45, M_IPE)          # console, below W8 sill
b("HUA_DEC_TV_S", 0.01, 0.06, 0.20, 1.00, 0.80, 1.30, M_SCREEN)      # wall-mounted, faces +x
b("HUA_DEC_SOFA_B", 3.35, 4.10, 0.30, 2.10, 0.10, 0.42, M_SLATE)
b("HUA_DEC_SOFA_K", 4.00, 4.10, 0.30, 2.10, 0.42, 0.85, M_SLATE)     # back east
b("HUA_DEC_SOFA_A1", 3.35, 4.00, 0.30, 0.45, 0.42, 0.62, M_SLATE)
b("HUA_DEC_SOFA_A2", 3.35, 4.00, 1.95, 2.10, 0.42, 0.62, M_SLATE)
b("HUA_DEC_COFFEE_P", 2.60, 2.80, 1.20, 1.40, 0.0, 0.35, M_BRONZE)
b("HUA_DEC_COFFEE_T", 2.35, 3.05, 0.90, 1.70, 0.35, 0.40, M_TEAK)
b("HUA_DEC_RUG_L", 2.05, 4.10, 0.30, 2.30, 0.0, 0.02, M_RUG)
b("HUA_DEC_DT_P", 0.95, 1.25, 3.15, 3.45, 0.0, 0.70, M_IPE)
b("HUA_DEC_DT_T", 0.50, 1.70, 2.90, 3.70, 0.70, 0.75, M_TEAK)
for i, (cx, cy, by) in enumerate([(1.10, 3.95, 4.13), (1.10, 2.65, 2.47),
                                  (0.25, 3.30, 0.07), (1.95, 3.30, 2.13)]):
    b("HUA_DEC_CH%d_S" % i, cx - 0.20, cx + 0.20, cy - 0.20, cy + 0.20,
      0.42, 0.46, M_IPE)
    if i < 2:      # N/S chairs: back on +/-y side
        b("HUA_DEC_CH%d_B" % i, cx - 0.20, cx + 0.20, by - 0.04, by,
          0.46, 0.85, M_IPE)
    else:          # W/E chairs: back on -x/+x side
        bx0, bx1 = (by - 0.04, by) if i == 2 else (by, by + 0.04)
        b("HUA_DEC_CH%d_B" % i, bx0, bx1, cy - 0.20, cy + 0.20,
          0.46, 0.85, M_IPE)
    cyl("HUA_DEC_CH%d_L" % i, cx, cy, 0.0, 0.42, 0.05, M_BRONZE, C)
cyl("HUA_DEC_PEND_R", 1.10, 3.30, 2.30, 2.70, 0.012, M_BRONZE, C)
cyl("HUA_DEC_PEND_S", 1.10, 3.30, 2.00, 2.30, 0.16, M_POT, C, r2=0.10)
plant("HUA_DEC_PL_L", 0.45, 3.90)

# ---- Foyer DELETED (R18): its footprint was absorbed by Bedroom 2 (x 0..4.20);
#      the west end of bed2 carries the plant at (1.80,6.05) below.  No decor
#      in the corridor (kept completely clear; D1 entry swings there). ----

# ---- Bedroom 2 [0,5.7,3.25,2.9] (R51 equalized; D6 arc x1.55..2.35 y5.70..6.50;
#      closet CLO_B2 south wall west of D6).  Bed head NORTH, head z<=0.88. ----
b("HUA_DEC_BED2_B", 0.60, 2.20, 6.60, 8.50, 0.10, 0.45, M_SAND)
b("HUA_DEC_BED2_M", 0.65, 2.15, 6.65, 8.45, 0.45, 0.60, LIN)
b("HUA_DEC_BED2_H", 0.60, 2.20, 8.50, 8.58, 0.45, 0.88, M_IPE)
b("HUA_DEC_BED2_P1", 0.75, 1.15, 8.00, 8.40, 0.60, 0.72, LIN)
b("HUA_DEC_BED2_P2", 1.60, 2.00, 8.00, 8.40, 0.60, 0.72, LIN)
b("HUA_DEC_NS2", 2.30, 2.67, 8.05, 8.45, 0.0, 0.50, M_LACQ)
plant("HUA_DEC_PL_2", 2.80, 6.10)
# R56 (user): cabinets must read as architecture, not furniture - built-in
# casework flush to the south partition, floor-to-ceiling (CH 2.70), stucco body
# + flush door fronts + recessed shadow seam; clear of the D6 sweep (x>=1.55).
b("HUA_DEC_CLO_B2", 0.10, 1.45, 5.70, 6.24, 0.0, CH, M_STUCCO)
b("HUA_DEC_CLO_B2_SEAM", 0.771, 0.779, 6.23, 6.24, 0.0, CH, M_BRONZE)
for i, (xa, xb) in enumerate(((0.12, 0.771), (0.779, 1.43))):
    b(f"HUA_DEC_CLO_B2_DR{i}", xa, xb, 6.24, 6.252, 0.02, CH - 0.02, M_STUCCO)

# ---- Bedroom 3 / Study [3.35,5.7,3.25,2.9] (R51 equalized; D7 arc x4.55..5.35
#      y5.70..6.50; desk west of bed, closet CLO_B3 on east wall). ----
b("HUA_DEC_BED3_B", 3.95, 5.55, 6.60, 8.50, 0.10, 0.45, M_SAND)
b("HUA_DEC_BED3_M", 4.00, 5.50, 6.65, 8.45, 0.45, 0.60, LIN)
b("HUA_DEC_BED3_H", 3.95, 5.55, 8.50, 8.58, 0.45, 0.88, M_IPE)
b("HUA_DEC_BED3_P", 4.35, 4.75, 8.00, 8.40, 0.60, 0.72, LIN)
b("HUA_DEC_DSK3_T", 3.45, 3.95, 6.60, 8.10, 0.70, 0.75, M_TEAK)
b("HUA_DEC_DSK3_L1", 3.47, 3.55, 6.65, 8.05, 0.0, 0.70, M_IPE)
b("HUA_DEC_DSK3_L2", 3.85, 3.93, 6.65, 8.05, 0.0, 0.70, M_IPE)
b("HUA_DEC_CH3", 3.50, 3.90, 8.15, 8.55, 0.42, 0.46, M_IPE)
# R56: built-in on the east partition, flush + full height, doors face west
# into bed3; seam recessed one step behind the door fronts.
b("HUA_DEC_CLO_B3", 6.06, 6.60, 6.90, 8.50, 0.0, CH, M_STUCCO)
b("HUA_DEC_CLO_B3_SEAM", 6.05, 6.06, 7.696, 7.704, 0.0, CH, M_BRONZE)
for i, (ya, yb) in enumerate(((6.92, 7.696), (7.704, 8.48))):
    b(f"HUA_DEC_CLO_B3_DR{i}", 6.048, 6.06, ya, yb, 0.02, CH - 0.02, M_STUCCO)
plant("HUA_DEC_PL_3", 6.30, 6.05)

# ---- Master Bedroom [8.5,0,3.7,5.6] (S2 slider x9.20..11.60 south; W10 east
#      y1.20..2.60; D9 arc x8.45..9.35 y4.50..5.40; D10/D11 approach y>=4.70
#      x8.95..11.60).  Bed head WEST wall; dresser SE clear of S2 (x>=11.70). ----
b("HUA_DEC_BEDM_H", 8.52, 8.62, 1.40, 3.20, 0.45, 1.10, M_IPE)
b("HUA_DEC_BEDM_B", 8.62, 10.62, 1.40, 3.20, 0.10, 0.45, M_SAND)
b("HUA_DEC_BEDM_M", 8.62, 10.62, 1.45, 3.15, 0.45, 0.60, LIN)
b("HUA_DEC_BEDM_P1", 8.67, 9.07, 1.55, 1.95, 0.60, 0.72, LIN)
b("HUA_DEC_BEDM_P2", 8.67, 9.07, 2.65, 3.05, 0.60, 0.72, LIN)
b("HUA_DEC_NSM1", 8.55, 8.95, 0.95, 1.35, 0.0, 0.50, M_LACQ)
b("HUA_DEC_NSM2", 8.55, 8.95, 3.25, 3.65, 0.0, 0.50, M_LACQ)
b("HUA_DEC_DRS_M", 11.70, 12.18, 0.10, 0.70, 0.0, 0.80, M_LACQ)
b("HUA_DEC_RUG_M", 9.00, 11.40, 1.40, 3.20, 0.0, 0.02, M_RUG)
plant("HUA_DEC_PL_M", 11.90, 4.95)

# ---- Terrace (clear of S1 x1.00..3.40 / S2 x9.20..11.60 approach bands
#      y>=-1.20 and of p3 planters x0.30..0.90 / x11.50..12.10) ----
for i, lx in enumerate((4.60, 5.60)):
    b("HUA_DEC_LOU%d_B" % i, lx, lx + 0.70, -2.60, -1.50, 0.25, 0.45, M_RATTAN)
    b("HUA_DEC_LOU%d_K" % i, lx, lx + 0.70, -2.60, -2.45, 0.45, 0.80, M_RATTAN)
    b("HUA_DEC_LOU%d_L1" % i, lx + 0.05, lx + 0.12, -2.55, -2.48, 0.0, 0.25,
      M_BRONZE)
    b("HUA_DEC_LOU%d_L2" % i, lx + 0.58, lx + 0.65, -2.55, -2.48, 0.0, 0.25,
      M_BRONZE)
b("HUA_DEC_TT_P", 7.22, 7.38, -1.98, -1.82, 0.0, 0.30, M_BRONZE)
b("HUA_DEC_TT_T", 7.00, 7.60, -2.20, -1.60, 0.30, 0.35, M_RATTAN)
b("HUA_DEC_TC1", 6.65, 6.95, -2.05, -1.75, 0.25, 0.45, M_RATTAN)
b("HUA_DEC_TC2", 7.75, 8.05, -2.05, -1.75, 0.25, 0.45, M_RATTAN)

print("[DECOR_A] objects added: %d" % sum(1 for o in bpy.data.objects if o.name.startswith("HUA_DEC_")))
# ---------------- R18: ceiling lamp discs (single-floor unit; GF ceiling 3.0)
_lamp = bpy.data.materials.new("Lamp Emit Warm")
_lamp.use_nodes = True
_lb = _lamp.node_tree.nodes.get("Principled BSDF")
_lb.inputs["Base Color"].default_value = lin("#FFF3E0")
_lb.inputs["Roughness"].default_value = 0.4
_lb.inputs["Emission Color"].default_value = lin("#FFD9A0")
_lb.inputs["Emission Strength"].default_value = 14.0
for _lx, _ly in ((2.05, 2.1), (5.4, 2.1), (7.55, 2.1), (2.1, 7.15), (5.45, 7.15),
                 (7.55, 7.15), (4.2, 4.95), (10.35, 2.8), (9.35, 7.15), (11.25, 7.15)):
    cyl("HUA_LMP_%.1f_%.1f" % (_lx, _ly), _lx, _ly, 2.56, 2.60, 0.16, _lamp)

# =====================================================================
# [HUA][P4] lights / cameras / dollhouse+plan cut / save / JSON / renders.
# Minimal section by REPLACEMENT #2 (2026-12-27, PRODUCE-NOW order 21:21).
# Locked recipes: notes §4 (lighting/cams/renders) + §5 round 4 (cut set).
# Globals relied on from p1: C_HERO, M_IPE, ROOMS, W, NET, TERRACE_AREA, GROSS.
# AgX view transform: DO NOT TOUCH view_settings (notes §1 probe).
# =====================================================================
import os
import json
import math
import bpy
from mathutils import Vector

_P4_DIR = os.path.dirname(os.path.abspath(__file__))   # ...\realestate\blender\work
# Round 10 fix: script lives in blender\work -> project root is TWO levels up.
# Old dirname(_P4_DIR) resolved to ...\realestate\blender and misplaced
# renders/blueprints. BLEND_PATH stays in _P4_DIR (deliverable: blender\work).
_P4_PROJ = os.path.dirname(os.path.dirname(_P4_DIR))   # ...\realestate (project root)
RENDER_DIR = os.path.join(_P4_PROJ, "renders", "preview")
BP_DIR = os.path.join(_P4_PROJ, "blueprints", "opt_A")
BLEND_PATH = os.path.join(_P4_DIR, "hu_a.blend")
os.makedirs(RENDER_DIR, exist_ok=True)

scn = bpy.context.scene

# ---- startup-file hygiene: --background may load default startup objects ----
_hero_names = {o.name for o in C_HERO.objects}
_removed = 0
for _ob in list(bpy.context.scene.objects):
    if _ob.name not in _hero_names and _ob.name.split(".")[0] in ("Cube", "Camera", "Light"):
        bpy.data.objects.remove(_ob, do_unlink=True)
        _removed += 1
if _removed:
    print("[HUA][P4] startup cleanup removed", _removed, "object(s)")

# ---- render engine: OPTIX GPU preferred, CPU fallback <=32 samples @960px ----
GPU_OK = False
try:
    _prefs = bpy.context.preferences.addons["cycles"].preferences
    for _ctype in ("OPTIX", "CUDA"):   # hero-B recipe: type probe + refresh_devices
        try:
            _prefs.compute_device_type = _ctype
        except TypeError:
            continue
        _prefs.refresh_devices()
        for _d in _prefs.devices:
            _d.use = (_d.type == _ctype)
        GPU_OK = any(_d.use for _d in _prefs.devices)
        if GPU_OK:
            break
except Exception as _e:
    print("[HUA][P4] GPU setup failed:", _e)
scn.render.engine = "CYCLES"
scn.cycles.device = "GPU" if GPU_OK else "CPU"
scn.cycles.samples = 64 if GPU_OK else 32
scn.cycles.use_denoising = True
try:
    scn.cycles.denoiser = "OPENIMAGEDENOISE"
    scn.cycles.denoising_use_gpu = GPU_OK
except Exception as _e:
    print("[HUA][P4] denoiser config failed:", _e)
print("[HUA][P4] engine:", scn.cycles.device, "samples:", scn.cycles.samples,
      "GPU_OK:", GPU_OK)

# ---- world: sky dome (MULTIPLE_SCATTERING per probe §1), sun disc OFF ----
world = bpy.data.worlds.get("World")
if world is None:
    world = bpy.data.worlds.new("World")
scn.world = world
world.use_nodes = True  # DeprecationWarning expected in 5.3 (notes §1)
_nt = world.node_tree
_nt.nodes.clear()
_n_sky = _nt.nodes.new("ShaderNodeTexSky")
_n_bg = _nt.nodes.new("ShaderNodeBackground")
_n_out = _nt.nodes.new("ShaderNodeOutputWorld")
_n_sky.sky_type = "MULTIPLE_SCATTERING"
_n_sky.sun_disc = False
_n_sky.sun_elevation = math.radians(58.0)
_n_sky.sun_rotation = 0.0
_n_sky.air_density = 1.0
_n_sky.aerosol_density = 0.5
_n_sky.ozone_density = 1.0
SKY_BG = _n_bg
SKY_BG.inputs["Strength"].default_value = 1.0
_nt.links.new(_n_sky.outputs["Color"], SKY_BG.inputs["Color"])
_nt.links.new(SKY_BG.outputs["Background"], _n_out.inputs["Surface"])
print("[HUA][P4] world/sky done")

# ---- lights: sun elev 58 az 40 camera-relative (per-shot) + fill + bounce ----
def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def _hexrgb(h):
    h = h.lstrip("#")
    return tuple(_srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))

def _mk_light(name, ltype, energy, color, size=0.0):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "AREA" and size:
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    C_HERO.objects.link(ob)
    return ob

LIGHT_SUN = _mk_light("HUA_LIGHT_SUN", "SUN", 4.0, _hexrgb("FFF3E0"))
LIGHT_FILL = _mk_light("HUA_LIGHT_FILL", "AREA", 1.2, _hexrgb("E9F0F4"), size=6.0)
LIGHT_BOUNCE = _mk_light("HUA_LIGHT_BOUNCE", "AREA", 0.6, _hexrgb("F5EFE4"), size=3.0)

# ---- cameras (notes §4 locked recipes) ----
def look_at(ob, target):
    d = Vector(target) - Vector(ob.location)
    d.normalize()
    ob.rotation_euler = (
        math.acos(max(-1.0, min(1.0, -d.z))),
        0.0,
        math.atan2(-d.x, d.y),
    )

def _mk_cam(name, loc, target=None, lens=50.0, ortho=None):
    cd = bpy.data.cameras.new(name)
    ob = bpy.data.objects.new(name, cd)
    C_HERO.objects.link(ob)
    ob.location = loc
    if ortho is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
        ob.rotation_euler = (0.0, 0.0, 0.0)  # top-down: local -Z = world -Z
    else:
        cd.lens = lens
        look_at(ob, target)
    return ob

CAM_PLAN = _mk_cam("HUA_CAM_PLAN", (6.10, 2.40, 30.0), ortho=16.5)
CAM_S = _mk_cam("HUA_CAM_SOUTH", (6.10, -40.0, 1.60), target=(6.10, 2.60, 1.60), lens=85.0)
CAM_N = _mk_cam("HUA_CAM_NORTH", (6.10, 45.0, 1.60), target=(6.10, 2.60, 1.60), lens=85.0)
CAM_INT = _mk_cam("HUA_CAM_INTERIOR", (3.85, 3.80, 1.50), target=(1.00, 0.70, 1.10), lens=24.0)
CAM_DOLL = _mk_cam("HUA_CAM_DOLL", (-17.94, -21.44, 26.0), target=(6.10, 2.60, 0.0), lens=50.0)
print("[HUA][P4] lights+cams done. objects:", len(C_HERO.objects))

# ================= chunk C1: save clean blend + JSON schedule =================
# Save BEFORE any cut modifiers exist (notes §5 round 4: blend saved pre-cut).
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("[HUA][P4] blend saved (pre-cut):", BLEND_PATH, os.path.getsize(BLEND_PATH), "bytes")

# ---- room schedule JSON (§2 lock; §7 rounding half-up 0.1; must parse) ----
from decimal import Decimal, ROUND_HALF_UP

def _r1(x):
    return float(Decimal(repr(round(x, 6))).quantize(Decimal("0.1"),
                                                     rounding=ROUND_HALF_UP))

_rooms = []
_sum_rep = 0.0
for (_nm, _x, _y, _w, _d, _mat) in ROOMS:
    _a = _w * _d
    _ar = _r1(_a)
    _sum_rep += _ar
    _rooms.append({"name": _nm, "x": round(_x, 2), "y": round(_y, 2),
                   "w": round(_w, 2), "d": round(_d, 2),
                   "area_exact_m2": round(_a, 3), "area_reported_m2": _ar,
                   "material": _mat})
_net_rep = _r1(NET)
_terr_rep = _r1(TERRACE_AREA)
_gross_rep = _r1(GROSS)
_resid = round(_sum_rep - _net_rep, 6)
_net_pass = abs(NET - 100.0) <= 0.5
_sched = {
    "unit": "hero_a",
    "source": "hu_a_build.py p1 solver (LY/ROOMS); R16 redo geometry lock 2026-12-28",
    "rounding_rule": "dims 0.1 m, areas 0.1 m2, round half up (spec §7)",
    "width_m": round(W, 2),
    "net_target_m2": 100.0,
    "net_tolerance_m2": 0.5,
    "net_exact_m2": round(NET, 3),
    "net_reported_m2": _net_rep,
    "net_within_tolerance": _net_pass,
    "terrace_reported_m2": _terr_rep,
    "gross_reported_m2": _gross_rep,
    "rooms": _rooms,
    "sum_room_reported_m2": round(_sum_rep, 1),
    "rounding_residual_m2": _resid,
    "residual_note": "sum of rounded rooms (%s) vs rounded NET (%s) => residual %s; spec §7.3 allows"
                     % (round(_sum_rep, 1), _net_rep, _resid),
}

# ---- R16 addendum: measured-basis extras (openings, door-graph proof,
#      exterior footprint incl walls, wall counts, NET >= 100.0 check). ----
_walls_n = sum(1 for o in C_HERO.objects if o.name.startswith("HUA_WALL_"))
_parts_n = sum(1 for o in C_HERO.objects if o.name.startswith("HUA_PARTITION_"))
_fp_w = W + 2 * TW
_fp_d = D + 2 * TW
_edges = [{"from": _dt[10], "to": _dt[11], "tag": _dt[0], "kind": _dt[1],
           "width_m": round(_dt[5] - _dt[4], 3)} for _dt in DOOR_TABLE]
_COR = "Corridor"
_MST = "Master Bedroom"
_priv = ("Bedroom 2", "Bedroom 3 / Study", "Bath 2", "Laundry")
_on_cor = {r: [e["tag"] for e in _edges
               if r in (e["from"], e["to"]) and _COR in (e["from"], e["to"])]
           for r in _priv}
_ensuite = {r: [e["tag"] for e in _edges
                if r in (e["from"], e["to"]) and _MST in (e["from"], e["to"])]
            for r in ("WIC", "Master Bath")}
_mst_cor = [e["tag"] for e in _edges
            if _MST in (e["from"], e["to"]) and _COR in (e["from"], e["to"])]
_bedrooms = ("Bedroom 2", "Bedroom 3 / Study", _MST)
_enfilade = [e["tag"] for e in _edges
             if e["from"] in _bedrooms and e["to"] in _bedrooms]
_d3w = next(e["width_m"] for e in _edges if e["tag"] == "D3_LIVCOR")
_ext = [e for e in _edges if e["from"] == "Exterior"]
_entry_direct = bool(_ext) and all(e["to"] == _COR for e in _ext)
_proof = {
    "corridor_clear_m": DC,
    "corridor_min_m": 1.10,
    "entry_path": "Exterior -D1_ENTRY-> Corridor (R18: foyer deleted, direct)",
    "entry_direct_to_corridor": _entry_direct,
    "private_doors_direct_to_corridor": _on_cor,
    "master_door_to_corridor": _mst_cor,
    "ensuite_doors_master_only": _ensuite,
    "enfilade_through_bedrooms": _enfilade,
    "living_cased_opening_m": _d3w,
    "living_cased_min_m": 1.50,
    "rules_passed": bool(all(_on_cor.values()) and all(_ensuite.values())
                         and _mst_cor and not _enfilade and _entry_direct
                         and _d3w >= 1.50 and DC >= 1.10),
}
_sched["openings"] = OPENINGS
_sched["door_graph"] = {"edges": _edges, "proof": _proof}
_sched["footprint_ext_m"] = {"w": round(_fp_w, 2), "d": round(_fp_d, 2),
                             "area_m2": round(_fp_w * _fp_d, 2)}
_sched["wall_counts"] = {"exterior": _walls_n, "partitions": _parts_n,
                         "total": _walls_n + _parts_n}
_sched["corridor_clear_m"] = DC
_sched["net_ge_100"] = bool(NET >= 100.0 - 1e-9)
os.makedirs(BP_DIR, exist_ok=True)
_jp = os.path.join(BP_DIR, "hero_a_room_schedule.json")
with open(_jp, "w", encoding="utf-8") as _f:
    json.dump(_sched, _f, indent=2)
with open(_jp, "r", encoding="utf-8") as _f:
    json.load(_f)  # parse check (deliverable requirement)
print("[HUA][P4] schedule:", _jp, "| NET", _sched["net_exact_m2"], "->", _net_rep,
      "| pass:", _net_pass, "| residual:", _resid, "| rooms:", len(_rooms))


# ============================ [C2] PLAN SVG ============================
def _svg_plan():
    S = 70.0; TOP = 90.0; X0 = 126.0
    def px(x): return X0 + x * S
    def py(y): return TOP + (10.4 - y) * S
    def _fmt(v): return ("%.1f" % v).rstrip("0").rstrip(".")
    def _esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o = []
    o.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 1150" font-family="Arial, Helvetica, sans-serif">')
    o.append('<rect width="1120" height="1150" fill="#ffffff"/>')
    o.append('<text x="%d" y="52" font-size="30" font-weight="bold" fill="#111">HERO UNIT A - GROUND FLOOR PLAN</text>' % px(0))
    o.append('<text x="%d" y="76" font-size="16" fill="#555">TOTAL PRIVATE %s m2 = %s interior net + %s terrace / N+E PARTY WALLS INSIDE BLOCK (no openings)</text>' % (px(0), _r1(_net_rep + _terr_rep), _net_rep, _terr_rep))
    o.append('<g stroke="#111" stroke-width="2"><line x1="1040" y1="150" x2="1040" y2="96"/><polygon points="1040,88 1032,108 1048,108" fill="#111" stroke="none"/></g>')
    o.append('<text x="1040" y="172" font-size="18" text-anchor="middle" font-weight="bold">N</text>')
    o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#111" stroke-width="4"/>' % (px(-TW), py(D + TW), (W + 2 * TW) * S, (D + 2 * TW) * S))
    o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="#e6dccb" stroke="#8a7a5c" stroke-width="1.5"/>' % (px(-TW - 0.10), py(-TW), (W + 2 * TW + 0.20) * S, py(-TW - TERRACE_D) - py(-TW)))
    o.append('<text x="%s" y="%s" font-size="17" text-anchor="middle" fill="#5c4f38">TERRACE - %.1f m2</text>' % (px(W / 2), py(-1.6) + 6, TERRACE_AREA))
    for (nm, rx, ry, rw, rd, mt) in ROOMS:
        col = MAT[mt].diffuse_color if mt in MAT else (0.8, 0.75, 0.68, 1.0)
        fill = "#%02x%02x%02x" % tuple(int(255 * min(1.0, c * 0.55 + 0.42)) for c in col[:3])
        o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="#333" stroke-width="1.4"/>' % (px(rx), py(ry + rd), rw * S, rd * S, fill))
        cx = px(rx + rw / 2); cy = py(ry + rd / 2)
        sz = min(17.0, rw * S * 1.7 / max(6, len(nm)))
        o.append('<text x="%s" y="%s" font-size="%.1f" font-weight="bold" text-anchor="middle" fill="#111">%s</text>' % (cx, cy - 2, sz, _esc(nm)))
        o.append('<text x="%s" y="%s" font-size="12.5" text-anchor="middle" fill="#444">%s x %s m</text>' % (cx, cy + 16, _fmt(rw), _fmt(rd)))
    dy = py(-3.9)
    o.append('<g stroke="#111" stroke-width="1.5"><line x1="%s" y1="%s" x2="%s" y2="%s"/><line x1="%s" y1="%s" x2="%s" y2="%s"/><line x1="%s" y1="%s" x2="%s" y2="%s"/></g>' % (px(0), dy, px(W), dy, px(0), dy - 7, px(0), dy + 7, px(W), dy - 7, px(W), dy + 7))
    o.append('<text x="%s" y="%s" font-size="18" text-anchor="middle" font-weight="bold">%.1f m</text>' % (px(W / 2), dy - 8, W))
    dx = px(-0.8)
    o.append('<g stroke="#111" stroke-width="1.5"><line x1="%s" y1="%s" x2="%s" y2="%s"/><line x1="%s" y1="%s" x2="%s" y2="%s"/><line x1="%s" y1="%s" x2="%s" y2="%s"/></g>' % (dx, py(D), dx, py(0), dx - 7, py(D), dx + 7, py(D), dx - 7, py(0), dx + 7, py(0)))
    o.append('<text x="%s" y="%s" font-size="18" text-anchor="middle" font-weight="bold" transform="rotate(-90 %s %s)">%.1f m</text>' % (dx - 8, py(D / 2), dx - 8, py(D / 2), D))
    _big = max(ROOMS, key=lambda r: r[3] * r[4])
    o.append('<text x="%d" y="1130" font-size="13" fill="#777">Walls on 0.05 m grid / %s %s x %s m = primary living space / Loose furniture: decorator scope</text>' % (px(0), _big[0], _fmt(_big[3]), _fmt(_big[4])))
    o.append('</svg>')
    return "\n".join(o)

_svg_path = os.path.join(BP_DIR, "hero_a_plan.svg")
with open(_svg_path, "w", encoding="utf-8") as _f:
    _f.write(_svg_plan())
print("[HUA][P4] svg written:", _svg_path, os.path.getsize(_svg_path), "bytes")

# ===================== [C3a] DOLLHOUSE/PLAN CUT TOOL =====================
import re
import bmesh

def _box_mesh(name, mn, mx):
    x0, y0, z0 = mn
    x1, y1, z1 = mx
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
         (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.validate()
    # Round 10 fix: hand-wound face list gives INWARD normals (bottom face
    # (0,1,2,3) winds to +Z). Inward cutter broke the DIFFERENCE booleans
    # (CUTQA: ext walls uncut, zmax 2.82). Recalc outward before use.
    _bm = bmesh.new()
    _bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(_bm, faces=_bm.faces)
    _bm.to_mesh(me)
    _bm.free()
    ob = bpy.data.objects.new(name, me)
    C_HERO.objects.link(ob)
    return ob

_CUT = _box_mesh("HUA_CUT_TOOL", (-2.0, -6.0, 1.30), (15.0, 11.0, 6.0))
_CUT.data.materials.append(M_IPE)
_CUT.hide_render = True
_CUT.hide_viewport = True

_CUT_RE = re.compile(r"^HUA_(W\d|D\d|S1_|S2_)")
_cut_targets = []
for _ob in C_HERO.objects:
    if _ob.type != "MESH":
        continue
    _n = _ob.name
    if (_n.startswith("HUA_WALL_") or _n.startswith("HUA_PARTITION_")
            or _CUT_RE.match(_n)):
        _cut_targets.append(_ob)
for _ob in _cut_targets:
    _md = _ob.modifiers.new(name="HUA_CUT", type="BOOLEAN")
    _md.object = _CUT
    _md.operation = "DIFFERENCE"
    _md.material_mode = "TRANSFER"
    _md.show_viewport = True
    _md.show_render = True

# ---- CUTQA: evaluated wall zmax must sit at cutter floor 1.30 +-0.05 ----
bpy.context.view_layer.update()
_dg = bpy.context.evaluated_depsgraph_get()
_qa_bad = []
for _ob in _cut_targets:
    if not _ob.name.startswith("HUA_WALL_"):
        continue
    _ev = _ob.evaluated_get(_dg)
    _me = _ev.to_mesh()
    if len(_me.vertices):
        _zmax = max((_ev.matrix_world @ _vx.co).z for _vx in _me.vertices)
        if abs(_zmax - 1.30) > 0.05:
            _qa_bad.append((_ob.name, round(_zmax, 3)))
    _ev.to_mesh_clear()
CUT_OK = not _qa_bad
print("[HUA][P4][CUTQA] targets:", len(_cut_targets), "| ok:", CUT_OK,
      "| bad:", _qa_bad[:6])
for _ob in _cut_targets:
    _ob.modifiers["HUA_CUT"].show_render = False

# ========================= [C3b] PLAN ANNOTATION LAYER =========================
_ANNOS = []

# Round 10: dark EMISSION material for annotations - white-on-pale gave weak
# contrast in the plan render (STD 2/3 legibility). Emission is lighting-
# independent, so labels stay legible under any sun/sky balance.
_ma = bpy.data.materials.new("HUA_M_ANNO")
_ma.use_nodes = True
_nta = _ma.node_tree
_nta.nodes.clear()
_ne = _nta.nodes.new("ShaderNodeEmission")
_ne.inputs["Color"].default_value = (0.02, 0.02, 0.025, 1.0)
_ne.inputs["Strength"].default_value = 1.0
_noa = _nta.nodes.new("ShaderNodeOutputMaterial")
_nta.links.new(_ne.outputs["Emission"], _noa.inputs["Surface"])
M_ANNO = _ma

def _anno_reg(ob):
    ob.visible_shadow = False
    ob.hide_render = True
    ob.hide_viewport = True
    if hasattr(ob.data, "materials"):
        ob.data.materials.append(M_ANNO)
    _ANNOS.append(ob)
    return ob

def _anno_text(name, body, loc, size, align_x="CENTER", rot_z=0.0):
    cu = bpy.data.curves.new(name, type="FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align_x
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = (0.0, 0.0, rot_z)
    C_HERO.objects.link(ob)
    return _anno_reg(ob)

def _fmt1(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")

for (nm, rx, ry, rw, rd, mt) in ROOMS:
    _safe = nm.replace(" ", "_").replace("/", "-")
    _sz = min(0.28, 0.85 * rw / (0.55 * max(6, len(nm))))
    _anno_text("HUA_ANNO_" + _safe,
               nm + "\n" + _fmt1(rw) + " x " + _fmt1(rd) + " m",
               (rx + rw / 2.0, ry + rd / 2.0, 3.0), _sz)

# overall dims (locked): 12.2 m south, 8.6 m west
_anno_reg(_box_mesh("HUA_ANNO_DIM_S", (0.0, -3.82, 2.99), (W, -3.78, 3.01)))
_anno_text("HUA_ANNO_DIM_ST", "%.1f m" % W, (W / 2.0, -3.55, 3.0), 0.26)
_anno_reg(_box_mesh("HUA_ANNO_DIM_W", (-0.97, 0.0, 2.99), (-0.93, D, 3.01)))
_anno_text("HUA_ANNO_DIM_WT", "%.1f m" % D, (-1.30, D / 2.0, 3.0), 0.26,
           rot_z=math.pi / 2.0)
# terrace label + north arrow + title
_anno_text("HUA_ANNO_TERRACE", "TERRACE %.1f m2" % TERRACE_AREA,
           (W / 2.0, -1.6, 3.0), 0.24)
_am = bpy.data.meshes.new("HUA_ANNO_ARROW_M")
_am.from_pydata([(13.2, 9.15, 3.0), (13.0, 8.65, 3.0), (13.4, 8.65, 3.0)],
                [], [(0, 1, 2)])
_am.validate()
_arw = bpy.data.objects.new("HUA_ANNO_ARROW", _am)
C_HERO.objects.link(_arw)   # round 10 fix: was unlinked -> triangle missing in plan
_anno_reg(_arw)
_anno_text("HUA_ANNO_NT", "N", (13.65, 8.8, 3.0), 0.30)
_anno_text("HUA_ANNO_TITLE",
           "HERO UNIT A - %.1f m2 NET / TERRACE %.1f m2" % (_net_rep, TERRACE_AREA),
           (-5.9, 9.30, 3.0), 0.45, align_x="LEFT")
print("[HUA][P4] anno objects:", len(_ANNOS))

# ============================ [C3c] PER-SHOT RIG ============================
_CAMS = {"hu_a_plan": CAM_PLAN, "hu_a_south_elevation": CAM_S,
         "hu_a_north_elevation": CAM_N, "hu_a_interior_living": CAM_INT,
         "hu_a_dollhouse": CAM_DOLL}
_CUT_SHOTS = {"hu_a_plan", "hu_a_dollhouse"}
_ROOF_HIDE = [o for o in C_HERO.objects
              if o.name.startswith("HUA_SLAB_ROOF_")
              and o.name != "HUA_SLAB_ROOF_FLOOR_SLAB"]
_cm = C_HERO.objects.get("HUA_CEILING_MAIN")
if _cm is not None:
    _ROOF_HIDE.append(_cm)

def _rig(shot, sun_e=None, sky_s=None, fill_k=1.0, bounce_e=None):
    cam = _CAMS[shot]
    scn.camera = cam
    if shot == "hu_a_plan":
        # framing-only fix (notes round 8/9): annotation margin
        cam.data.ortho_scale = 24.5
        cam.location = (cam.location.x, 2.75, cam.location.z)
    bpy.context.view_layer.update()
    vd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    if math.hypot(vd.x, vd.y) < 1e-6:
        sigma = 0.0                      # plan: degenerate top-down
    elif shot == "hu_a_interior_living":
        sigma = 225.0                    # override: SW sun enters S1/W1 (round 9)
    else:
        sigma = (math.degrees(math.atan2(vd.x, vd.y)) + 140.0) % 360.0
    el = math.radians(58.0)
    b = math.radians(sigma + 180.0)
    v = Vector((math.cos(el) * math.sin(b), math.cos(el) * math.cos(b),
                -math.sin(el)))
    LIGHT_SUN.rotation_euler = (math.acos(max(-1.0, min(1.0, -v.z))), 0.0,
                                math.atan2(-v.x, v.y))
    LIGHT_SUN.data.energy = 4.0 if sun_e is None else float(sun_e)
    SKY_BG.inputs["Strength"].default_value = 1.0 if sky_s is None else float(sky_s)
    LIGHT_FILL.data.energy = 1.2 * float(fill_k)
    LIGHT_BOUNCE.data.energy = 0.6 if bounce_e is None else float(bounce_e)
    right = vd.cross(Vector((0, 0, 1)))
    if right.length < 1e-6:
        right = Vector((1.0, 0.0, 0.0))
    right.normalize()
    tgt = Vector((W / 2.0, D / 2.0, 1.2))
    cl = Vector(cam.location)
    LIGHT_FILL.location = cl - right * 5.0 + Vector((0, 0, 2.0))
    LIGHT_BOUNCE.location = cl + right * 4.0 + Vector((0, 0, 1.0))
    look_at(LIGHT_FILL, tgt)
    look_at(LIGHT_BOUNCE, tgt)
    cut_on = CUT_OK and (shot in _CUT_SHOTS)
    for _ob in _cut_targets:
        _ob.modifiers["HUA_CUT"].show_render = cut_on
    for _ob in _ROOF_HIDE:
        _ob.hide_render = cut_on
    for _ob in _ANNOS:
        _ob.hide_render = (shot != "hu_a_plan")
    print("[HUA][P4][RIG]", shot, "| cam:", cam.name, "| sigma:", round(sigma, 1),
          "| cut:", cut_on, "| sun:", LIGHT_SUN.data.energy,
          "| sky:", SKY_BG.inputs["Strength"].default_value)

# ========================= [C4] GRID QA + RENDER LOOP + DONE =========================
# STD 4 grid QA: wall/partition bbox corners (matrix_world) vs 0.05 m grid,
# tol 0.01 m, x/y only (z carries CH/WALL_H offsets by design). Informational.
_grid_bad = []
for _ob in C_HERO.objects:
    if _ob.type != "MESH":
        continue
    if not (_ob.name.startswith("HUA_WALL_") or _ob.name.startswith("HUA_PARTITION_")):
        continue
    _mw = _ob.matrix_world
    for _c in _ob.bound_box:
        _w = _mw @ Vector(_c)
        for _v in (_w.x, _w.y):
            if abs(_v / 0.05 - round(_v / 0.05)) * 0.05 > 0.01:
                _grid_bad.append((_ob.name, round(_v, 3)))
                break
print("[HUA][P4][GRID] off-grid entries:", len(_grid_bad), _grid_bad[:8])

# STD 3 test-first: env HUA_RENDER_SHOTS = comma-separated shot names; empty = all 5.
_env = os.environ.get("HUA_RENDER_SHOTS", "").strip()
_shots = [s.strip() for s in _env.split(",") if s.strip()] if _env else list(_CAMS.keys())
_unknown = [s for s in _shots if s not in _CAMS]
if _unknown:
    print("[HUA][P4] unknown HUA_RENDER_SHOTS entries ignored:", _unknown)
    _shots = [s for s in _shots if s in _CAMS]
# Non-cut shots first (round 9 reorder rule; harmless when CUT_OK).
_shots = [s for s in _shots if s not in _CUT_SHOTS] + [s for s in _shots if s in _CUT_SHOTS]

# Resolution ruling (round 10): GPU 1920x1080 @64 (engine set above); CPU fallback
# 1280x720 @32 = deliverable floor >=1280x720 (hero_a_state L108), NOT 960x540.
scn.render.resolution_x = 1920 if GPU_OK else 1280
scn.render.resolution_y = 1080 if GPU_OK else 720
scn.render.resolution_percentage = 100
scn.render.image_settings.file_format = "PNG"

# Round 10 lighting knobs (STD 3): sky texture at strength 1.0 dominated the 4.0 W
# sun lamp (shadowless washed renders, no sun patches). Per-shot rebalance;
# STD 3 allows max 6 lighting iterations - this is iteration 1.
_KNOBS = {
    # Iteration 3: 3-run evidence says sky ambient at 0.30 ~= sun 15-20 W on
    # horizontals (terrace luminance matched sun-only debug) -> shadow contrast
    # ~1.5:1 then AgX-compressed. Real clear-sky ratio ~5-10:1: sky down to
    # ~0.10, sun carries the light, fill/bounce supply interior ambient.
    "hu_a_interior_living": {"sun_e": 40.0, "sky_s": 0.05, "fill_k": 0.5, "bounce_e": 0.25},
    "hu_a_south_elevation": {"sun_e": 40.0, "sky_s": 0.05, "fill_k": 0.4, "bounce_e": 0.25},
    "hu_a_north_elevation": {"sun_e": 40.0, "sky_s": 0.05, "fill_k": 0.4, "bounce_e": 0.25},
    "hu_a_plan": {"sun_e": 10.0, "sky_s": 0.25, "fill_k": 0.5, "bounce_e": 0.3},
    "hu_a_dollhouse": {"sun_e": 30.0, "sky_s": 0.06, "fill_k": 0.3, "bounce_e": 0.2},
}
_results = []
for _s in _shots:
    _rig(_s, **_KNOBS.get(_s, {}))
    _fp = os.path.join(RENDER_DIR, _s + ".png")
    scn.render.filepath = _fp
    bpy.ops.render.render(write_still=True)
    _ok = os.path.exists(_fp) and os.path.getsize(_fp) >= 10000
    if not _ok:
        import glob as _glob  # fallback: blender may suffix frame numbers
        _cand = [p for p in _glob.glob(os.path.join(RENDER_DIR, _s + "*.png"))
                 if os.path.getsize(p) >= 10000]
        if _cand:
            _fp = _cand[0]
            _ok = True
    _sz = os.path.getsize(_fp) if os.path.exists(_fp) else 0
    _results.append((_s, _ok, _sz))
    print("[HUA][P4][RENDER]", _s, "| ok:", _ok, "| bytes:", _sz, "|", _fp)

# Restore clean: cut off, roof visible, annotations hidden. Deliverable blend was
# saved pre-cut at C1 and is NOT re-saved (round 7 order).
for _ob in _cut_targets:
    _ob.modifiers["HUA_CUT"].show_render = False
for _ob in _ROOF_HIDE:
    _ob.hide_render = False
for _ob in _ANNOS:
    _ob.hide_render = True
    _ob.hide_viewport = True

print("[HUA][P4] renders ok:", sum(1 for r in _results if r[1]), "/", len(_results))
print("[HUA][P4] DONE")
