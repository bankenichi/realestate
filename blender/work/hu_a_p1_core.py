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
    ("Stucco Warm White",             "#F2EDE4", 0.0, 0.90),
    ("Concrete Light",                "#D8D3C8", 0.0, 0.75),
    ("Concrete Board-Formed",         "#C6C0B3", 0.0, 0.80),
    ("Wood Teak Warm",                "#B08356", 0.0, 0.50),
    ("Wood Ipe Dark Accent",          "#4F3A2A", 0.0, 0.55),
    ("Glass Clear Green",             "#E8F1EC", 0.0, 0.04),
    ("Glass Bronze Tint",             "#D9C9AE", 0.0, 0.08),
    ("Pool Water",                    "#45B3A8", 0.0, 0.05),
    ("Terrazzo Deck",                 "#E8E1D3", 0.0, 0.30),
    ("Pavers",                        "#A89F91", 0.0, 0.85),
    ("Asphalt",                       "#6E6A63", 0.0, 0.95),
    ("Soil / Mulch",                  "#5A4632", 0.0, 1.00),
    ("Grass Lawn",                    "#4C7C4A", 0.0, 0.85),
    ("Foliage Canopy Deep",           "#2E5D3A", 0.0, 0.65),
    ("Foliage Light Sage",            "#8FA96B", 0.0, 0.70),
    ("Metal Dark Bronze",             "#3E3226", 1.0, 0.35),
    ("Metal Matte Black Powder-Coat", "#26241F", 0.1, 0.50),
    ("Interior Oak Floor",            "#C2996B", 0.0, 0.40),
    ("Quartz Countertop",             "#EDEAE3", 0.0, 0.20),
    ("Cabinetry Matte Lacquer",       "#F0EBE1", 0.0, 0.50),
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
B2_W = 4.20      # bedroom-2 width (north band; R18: old foyer 1.40 + T + 2.70)
B3_W = 2.30      # bed3/study width (north band; R18 -0.20 feeds bath2)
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
assert LIV_W >= 4.00 and MSZ_W >= 3.50 and B2_W >= 3.50, "layout sanity failed"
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

# site context ground (for exterior renders).  Top z=-0.24 overlaps the slab
# bottom (-0.25) so there is no floating 1 cm shadow gap at the plinth line.
box("HUA_SITE_GROUND", -30, W + 30, -40, D + 30, -0.30, -0.24, MAT["Ground Context"],
    coll=C_HERO)

print("[HUA][P1] structure done. objects:", len(C_HERO.objects))