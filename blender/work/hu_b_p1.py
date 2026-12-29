# =====================================================================
# HUB - Hero Unit B builder (Costa Rica 40-unit showcase, Option B)
# D20 footprint: plot 9.50 x 18.40 m. Garage usable 7.45x9.10 + house band +
# green corridor 1.35 + backyard 9.50x4.0. CONVENTION (user ruling D20):
# room rects = USABLE clear space; walls stand OUTSIDE them (partitions 0.10
# between usable faces, exterior 0.20 outside perimeter); plot enlarged to fit.
# Net cap ABOLISHED (round 11 ruling). Tiling LOCKED via hb_tile_check5.py.
# Headless: blender.exe --background --python hu_b_build.py
# PART 1: scene, materials, helpers, design data, structure
# =====================================================================
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

ROOT = r"C:\Users\kenic\Documents\realestate"
BLEND_OUT = os.path.join(ROOT, "blender", "work", "hu_b.blend")
SCHED_OUT = os.path.join(ROOT, "blueprints", "opt_B", "hero_b_room_schedule.json")
SVG_G = os.path.join(ROOT, "blueprints", "opt_B", "hero_b_plan_ground.svg")
SVG_U = os.path.join(ROOT, "blueprints", "opt_B", "hero_b_plan_upper.svg")

QA = []
def qa(ok, msg):
    QA.append((bool(ok), msg))
    print(("QA PASS | " if ok else "QA FAIL | ") + msg)

# ---------------- scene reset ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.name = "HUB_HeroUnitB"
scn.unit_settings.system = 'METRIC'
scn.unit_settings.scale_length = 1.0
scn.unit_settings.length_unit = 'METERS'

# ---------------- collections (master merge contract; "100m2" name is legacy) ---
COL_NAMES = ["00_Site_Terrain_Roads", "01_Parking_Allocation", "02_Amenities_Pool_Ranchos",
             "03_Amenities_Gym_Cowork_DogPark", "04_Buildings_Shells_Instanced",
             "05_Hero_Unit_100m2_Interior", "06_Lighting_Cameras", "07_Blueprint_Helpers"]
COL = {}
for n in COL_NAMES:
    c = bpy.data.collections.new(n)
    scn.collection.children.link(c)
    COL[n] = c
C_HERO = COL["05_Hero_Unit_100m2_Interior"]
C_LC = COL["06_Lighting_Cameras"]
C_BLUE = COL["07_Blueprint_Helpers"]

# ---------------- materials (flat Principled per art_direction_spec) ----------------
def _hex(h):
    h = h.lstrip("#")

    def _lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(_lin(int(h[i:i+2], 16) / 255.0) for i in (0, 2, 4)) + (1.0,)

def mkmat(name, hx, rough=0.5, metal=0.0, trans=0.0, ior=1.45, alpha=1.0,
          emit=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = _hex(hx)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Transmission Weight" in b.inputs:
        b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = _hex(emit)
        b.inputs["Emission Strength"].default_value = estr
    if trans <= 0.0 and metal < 1.0 and emit is None:
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noi = nt.nodes.new("ShaderNodeTexNoise")
        noi.inputs["Scale"].default_value = 9.0
        noi.inputs["Detail"].default_value = 6.0
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.10
        nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
        nt.links.new(noi.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        rr = nt.nodes.new("ShaderNodeMapRange")
        rr.inputs["To Min"].default_value = max(0.0, rough - 0.08)
        rr.inputs["To Max"].default_value = min(1.0, rough + 0.08)
        nt.links.new(noi.outputs["Fac"], rr.inputs["Value"])
        nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m

M = {}
M["stucco"]    = mkmat("Stucco Warm White", "#F2EDE4", 0.9)
M["conc_l"]    = mkmat("Concrete Light", "#D8D3C8", 0.75)
M["conc_bf"]   = mkmat("Concrete Board-Formed", "#C6C0B3", 0.8)
M["teak"]      = mkmat("Wood Teak Warm", "#B08356", 0.5)
M["ipe"]       = mkmat("Wood Ipe Dark Accent", "#4F3A2A", 0.55)
M["glass"]     = mkmat("Glass Clear Green", "#E8F1EC", 0.04, trans=1.0, ior=1.45)
M["glass_br"]  = mkmat("Glass Bronze Tint", "#D9C9AE", 0.08, trans=0.85, ior=1.45)
M["terr"]      = mkmat("Terrazzo Deck Warm", "#E8E1D3", 0.3)
M["paver"]     = mkmat("Pavers Sand Grey", "#9C9284", 0.85)
M["asphalt"]   = mkmat("Asphalt Warm Grey", "#6E6A63", 0.95)
M["soil"]      = mkmat("Soil Mulch", "#5A4632", 1.0)
M["grass"]     = mkmat("Grass Lawn", "#3E6B3C", 0.85)
M["foliage_d"] = mkmat("Foliage Canopy Deep", "#24502E", 0.95)
M["foliage_m"] = mkmat("Foliage Mid Green", "#3E6B3C", 0.8)
M["foliage_s"] = mkmat("Foliage Light Sage", "#8FA96B", 0.7)
M["metal_b"]   = mkmat("Metal Dark Bronze", "#3E3226", 0.35, metal=1.0)
M["metal_k"]   = mkmat("Metal Matte Black", "#26241F", 0.5, metal=0.1)
M["oak"]       = mkmat("Interior Oak Floor", "#A87E50", 0.4)
M["quartz"]    = mkmat("Quartz Countertop", "#EDEAE3", 0.2)
M["cabinet"]   = mkmat("Cabinetry Matte Lacquer", "#F0EBE1", 0.5)
M["uph"]       = mkmat("Upholstery Weave", "#D8CFC2", 0.95)
M["uph2"]      = mkmat("Upholstery Weave Alt", "#B8AC9C", 0.95)
M["teal"]      = mkmat("Accent Teal Brand", "#147D6F", 0.6)
M["white_p"]   = mkmat("Paint White Ceilings", "#F5F2EA", 0.85)
M["mirror"]    = mkmat("Mirror", "#DDE4E4", 0.02, metal=1.0)
M["porcel"]    = mkmat("Porcelain Tile Wet", "#DDD8CC", 0.35)
M["epoxy"]     = mkmat("Garage Floor Epoxy", "#9A958A", 0.5)
M["lamp"]      = mkmat("Lamp Emit Warm", "#FFF3E0", 0.4, emit="#FFD9A0", estr=14.0)
M["screen"]    = mkmat("TV Screen Off", "#101010", 0.3)
M["appl"]      = mkmat("Appliance Steel", "#C9C9C9", 0.35, metal=0.8)
M["linen"]     = mkmat("Bed Linen", "#E9E4D8", 0.9)
M["car"]       = mkmat("Car Body Neutral", "#4A5058", 0.35, metal=0.6)

# quality pass: grain / tint variation so flat boxes stop reading CG-flat
def _wood(nm, hx):
    m = M[nm]; nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 6.0, 1.0)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 1.6
    wv.inputs["Distortion"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    c0 = _hex(hx)
    cr.color_ramp.elements[0].color = c0
    cr.color_ramp.elements[1].color = tuple(c * 0.78 for c in c0[:3]) + (1.0,)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])

def _tint(nm, hx):
    m = M[nm]; nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 2.5
    cr = nt.nodes.new("ShaderNodeValToRGB")
    c0 = _hex(hx)
    cr.color_ramp.elements[0].color = tuple(c * 0.80 for c in c0[:3]) + (1.0,)
    cr.color_ramp.elements[1].color = tuple(min(1.0, c * 1.15) for c in c0[:3]) + (1.0,)
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    nt.links.new(noi.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])

_wood("teak", "#B08356")
_wood("ipe", "#4F3A2A")
_wood("oak", "#A87E50")
_tint("stucco", "#F2EDE4")
_tint("conc_l", "#D8D3C8")
_tint("conc_bf", "#C6C0B3")
_tint("grass", "#3E6B3C")
_tint("foliage_d", "#24502E")
_tint("foliage_m", "#3E6B3C")
_tint("foliage_s", "#8FA96B")
_tint("asphalt", "#6E6A63")
_tint("paver", "#9C9284")
_tint("epoxy", "#9A958A")

for _nm in ("stucco", "conc_l", "conc_bf"):
    _nt = M[_nm].node_tree
    for _n in _nt.nodes:
        if _n.type == 'TEX_NOISE':
            _n.inputs["Scale"].default_value = 30.0
        if _n.type == 'BUMP':
            _n.inputs["Strength"].default_value = 0.18

def _tile(nm, hx, s):
    m = M[nm]; nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = s
    br.inputs["Mortar Size"].default_value = 0.006
    cr = nt.nodes.new("ShaderNodeValToRGB")
    c0 = _hex(hx)
    cr.color_ramp.elements[0].color = c0
    cr.color_ramp.elements[1].color = tuple(c * 0.75 for c in c0[:3]) + (1.0,)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.15
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])

_tile("porcel", "#DDD8CC", 1.67)
_tile("paver", "#9C9284", 1.4)
M["stucco_int"] = mkmat("Stucco Interior Warm Greige", "#DCD3C4", 0.9)

def _ao(nm, f=0.45, d=0.4):
    m = M[nm]
    if not m.use_nodes or nm == "Lamp Emit Warm":
        return
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    mx = nt.nodes.new("ShaderNodeMixRGB")
    mx.blend_type = 'MULTIPLY'
    mx.inputs["Fac"].default_value = f
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = d
    nt.links.new(ao.outputs["Color"], mx.inputs["Color2"])
    if b.inputs["Base Color"].links:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs["Color1"])
    nt.links.new(mx.outputs["Color"], b.inputs["Base Color"])

for _nm in list(M.keys()):
    _ao(_nm)

# ---------------- mesh helpers ----------------
def box(name, x0, y0, z0, x1, y1, z1, mat, coll=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(max(x1-x0, 1e-4), max(y1-y0, 1e-4), max(z1-z0, 1e-4)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), verts=bm.verts)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    (coll or C_HERO).objects.link(obj)
    return obj

def cyl(name, cx, cy, z0, z1, r, mat, coll=None, seg=20):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1-z0)
    bmesh.ops.translate(bm, vec=(cx, cy, (z0+z1)/2), verts=bm.verts)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    (coll or C_HERO).objects.link(obj)
    return obj

def cut(target, cutter):
    mod = target.modifiers.new("cut", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    mod.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

def wall(name, x0, y0, x1, y1, z0, z1, mat, openings=(), coll=None):
    w = box(name, x0, y0, z0, x1, y1, z1, mat, coll)
    for i, o in enumerate(openings):
        c = box(name + "_CUT%d" % i, o[0], o[1], o[2], o[3], o[4], o[5], M["conc_l"], coll)
        cut(w, c)
    return w

# =====================================================================
# DESIGN DATA - single source of truth (geometry + schedule + SVG)
# =====================================================================
# Origin (0,0,0) = PLOT SW corner at grade (z=0 = GF FFL). +X east, +Y REAR
# (street front at Y<0), +Z up. 1 unit = 1 m.
# D20: usable rects; west party wall x[0,0.20]; north wall y[0,0.20];
# south wall y[14.20,14.40]; east stepped: garage band x[7.65,7.85],
# house band x[7.85,8.05], UF x[7.95,8.15]; corridor x[8.15,9.50];
# backyard y[14.40,18.40]. Partition bands sit fully outside both rooms.
F2F = 3.00; CLR = 2.70
# slab top 2.98 (not 3.00): the 20 mm UF finishes (2.98-3.00) seat ON the slab
# with face contact only (z-fight guard). GF slab/finish contact at -0.02 ok.
SLAB2 = (2.70, 2.98); ROOF = (5.70, 5.90); PAR_TOP = 6.65; EAVE = 0.40

R = {}
def room(key, fl, name, x0, y0, x1, y1, mat, net, cat):
    R[key] = dict(floor=fl, name=name, x0=x0, y0=y0, x1=x1, y1=y1, mat=mat, net=net, cat=cat)

# ---- GROUND (z 0..2.70) ---- usable rects; garage 67.795 (net F) + house NET1
room("parking",   1, "Garage Parking (2-car)",   0.20, 0.20, 7.65, 9.30,  "epoxy",   False, "garage")
room("stair",     1, "Stair (footprint)",        0.20, 9.40, 1.40, 14.20, "oak",     True,  "stair")
room("great",     1, "Great Room + Kitchen",     1.40, 9.40, 5.50, 14.20, "oak",     True,  "living")
room("bath_g",    1, "Bathroom GF (full 3-pc)",  5.60, 9.40, 7.65, 11.00, "porcel",  True,  "bath")
room("entry",     1, "Entry Hall",               5.60, 11.10, 7.65, 12.50, "oak",    True,  "circ")
room("laundry",   1, "Laundry / Clothesline",    5.60, 12.60, 7.65, 14.20, "porcel", True,  "utility")
# ---- UPPER (z 3.00..5.70) ---- usable rects; NET2
room("hall_w",    2, "Hall (west arm)",          0.20, 8.40, 1.30, 9.40,  "oak",     True,  "circ")
room("hall_ew",   2, "Hall",                     1.30, 8.40, 7.65, 9.90, "oak",     True,  "circ")
room("master",    2, "Master Bedroom",           3.80, 10.00, 7.65, 14.20, "oak",    True,  "bed")
room("wic",       2, "Walk-in Closet",           1.30, 10.00, 3.70, 11.90, "oak",    True,  "closet")
room("mbath",     2, "Master Bathroom",          1.30, 12.00, 3.70, 14.20, "porcel", True,  "bath")
room("hall_ns",   2, "Hall (stem)",              3.80, 0.20, 4.90, 8.30,  "oak",     True,  "circ")
room("bed3",      2, "Bedroom 3",                0.20, 0.20, 3.70, 4.80,  "oak",     True,  "bed")
room("closet3",   2, "Closet 3",                 0.20, 4.90, 3.70, 6.10,  "oak",     True,  "closet")
room("office",    2, "Office / Studio",          0.20, 6.20, 3.70, 8.30,  "oak",     True,  "office")
room("bed2",      2, "Bedroom 2",                5.00, 4.90, 7.65, 8.30,  "oak",     True,  "bed")
room("wic2",      2, "Storage",                  5.00, 2.30, 7.65, 4.10,  "oak",     True,  "closet")
room("closet4",   2, "Closet 4 (bed 2)",          5.00, 4.20, 7.65, 4.80,  "oak",     True,  "closet")
room("bath_f",    2, "Family Bathroom",          5.00, 0.20, 7.65, 2.20,  "porcel",  True,  "bath")
# ---- outdoor (excluded from net) ----
room("corridor",  1, "Green Corridor",           7.85, 0.00, 9.20, 14.40, "paver",   False, "outdoor")
room("backyard",  1, "Backyard",                 0.00, 14.40, 9.20, 18.40, "grass",  False, "outdoor")

def rarea(k):
    r = R[k]; return round((r["x1"]-r["x0"]) * (r["y1"]-r["y0"]), 4)

NET1 = sum(rarea(k) for k in R if R[k]["floor"] == 1 and R[k]["net"])
NET2 = sum(rarea(k) for k in R if R[k]["floor"] == 2 and R[k]["net"])

# structural void in 2F slab: stair opening over the FULL run (double height;
# no headroom constraint). V1/V4 of the old module are retired.
STAIR_OPEN = (0.20, 9.40, 1.20, 12.90)           # 3.50 slab cut (clear stair width)
VOIDS2F = [STAIR_OPEN]

# stair geometry (straight run along WEST wall, band x[0,1.20] = 0.20 wall +
# 1.00 clear). Bottom at SOUTH end (y=12.60; 0.50 open floor approach
# y[12.60,13.10] = step-on from great room), climbs NORTH (y decreasing):
# tread i (1..14) spans y[12.60-0.25i, 12.60-0.25(i-1)], top z=ST_TOPS[i-1];
# tread 14 top 2.800; riser 15 onto UF floor at y=9.10 z=3.00. Run shifted
# 0.50 toward garage wall (user ruling); west arm trimmed to y=9.10.
# 15x200 = 3000 mm exactly (floor-to-floor).
ST_RISER_MS = [200]*15
ST = dict(x0=0.20, x1=1.20, y0=9.40, y1=12.90, risers=15, treads=14,
          riser_ms=ST_RISER_MS, tread_d=0.25, width=1.00)
ST_TOPS = []            # cumulative tread-top heights [m] after risers 1..i
_a_mm = 0
for _m in ST_RISER_MS:
    _a_mm += _m
    ST_TOPS.append(_a_mm / 1000.0)   # [0]=0.200 ... [13]=2.800, [14]=3.000 (FFL)

# doors: wall key -> axis; a,b = along-wall coords; z0,z1 = head/sill.
# wall keys: N (street face y=0, a=x), S (yard face y=13.6, a=x), E (corridor
# face x=7.45, a=y), Y910/Y1210/Y1010/Y1130/Y450/Y790 (a=x), X540/X360/X450/
# X340 (a=y). Open connections (no leaf): landing<->hall_m / landing<->hall_k.
DOORS = [
    dict(name="HUB_DOOR_ENTRY_MAIN",  kind="entry", wall="E",    a=11.40, b=12.30, z0=0.00, z1=2.10, mat="ipe"),
    dict(name="HUB_DOOR_GARAGE_HOUSE", kind="int",  wall="Y930", a=4.50,  b=5.40,  z0=0.00, z1=2.10, mat="teak"),
    dict(name="HUB_DOOR_BATH_G",      kind="int",   wall="X570", a=9.50,  b=10.30, z0=0.00, z1=2.10, mat="teak"),
    dict(name="HUB_DOOR_ENTRY", kind="int", wall="X570", a=11.30, b=12.10, z0=0.00, z1=2.10, mat="teak"),
    dict(name="HUB_DOOR_LAUNDRY",      kind="int",   wall="X570", a=12.90, b=13.70, z0=0.00, z1=2.10, mat="teak"),
    dict(name="HUB_DOOR_LAUNDRY_YARD", kind="ext",  wall="S",    a=5.90,  b=6.80,  z0=0.00, z1=2.10, mat="teak"),
    dict(name="HUB_DOOR_MASTER",      kind="int",   wall="Y990", a=5.40, b=6.20,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_WIC",         kind="slide", wall="X260", a=10.30, b=11.10, z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_MBATH",       kind="int",   wall="Y1190", a=1.60, b=2.40,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_MBATH2",      kind="int",   wall="X260",  a=12.70, b=13.50, z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_BED2",        kind="int",   wall="X490",  a=5.90, b=6.70,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_WIC2",        kind="int",   wall="X490",  a=3.00, b=3.80,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_CLOSET4",     kind="slide", wall="Y480",  a=5.60, b=6.40,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_BATH_F",      kind="int",   wall="X490",  a=0.60, b=1.40,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_BED3",        kind="int",   wall="X370",  a=3.60, b=4.40,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_CLOSET3",     kind="slide", wall="Y480",  a=1.80, b=2.60,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_OFFICE",      kind="int",   wall="Y830",  a=1.80, b=2.60,  z0=3.00, z1=5.10, mat="teak"),
]
GARAGE_OPEN = dict(a=0.85, b=6.60, z0=0.00, z1=2.30)   # street-face sectional 5.75 x 2.30

# windows: wall key as DOORS; a0,a1 along-wall; kind fixed|slider.
WINDOWS = [
    dict(name="HUB_WINDOW_E_BATH_G",   wall="E", a0=9.50,  a1=10.10, z0=1.50, z1=2.10, kind="fixed"),
    dict(name="HUB_WINDOW_S_STAIR",    wall="S", a0=0.30,  a1=0.90,  z0=0.90, z1=2.40, kind="fixed"),
    dict(name="HUB_SLIDER_S_GREAT",    wall="S", a0=2.00,  a1=3.80,  z0=0.00, z1=2.40, kind="slider"),
    dict(name="HUB_WINDOW_E_MASTER",   wall="E", a0=10.90, a1=12.50, z0=3.90, z1=5.40, kind="fixed"),
    dict(name="HUB_WINDOW_S_MASTER",   wall="S", a0=4.40,  a1=6.40,  z0=3.90, z1=5.40, kind="fixed"),
    dict(name="HUB_WINDOW_S_MBATH",    wall="S", a0=1.60,  a1=2.80,  z0=4.60, z1=5.40, kind="fixed"),
    dict(name="HUB_WINDOW_E_BED2",     wall="E", a0=5.40,  a1=7.00,  z0=3.90, z1=5.40, kind="fixed"),
    dict(name="HUB_WINDOW_N_BED3",     wall="N", a0=1.20,  a1=2.80,  z0=3.90, z1=5.40, kind="fixed"),
    dict(name="HUB_WINDOW_N_BATH_F",   wall="N", a0=5.20,  a1=6.80,  z0=4.60, z1=5.40, kind="fixed"),
]

qa(abs(NET1 - 34.87) < 1e-6, "NET1 GF house band = %.3f (locked 34.870 D21)" % NET1)
qa(abs(NET2 - 93.865) < 1e-6, "NET2 UF plate = %.3f (locked 93.865 D24)" % NET2)
qa(ST_TOPS[-1] == 3.0 and abs(sum(ST_RISER_MS) - 3000) < 1e-9,
   "stair: 15 risers (15x200) sum 3000 mm, top tread+1 = FFL 3.000")

# =====================================================================
# STRUCTURE
# =====================================================================
# ground slab (built plate only; corridor/yard surfaces are p2a site work)
box("HUB_SLAB_GROUND", 0.00, 0.00, -0.25, 7.85, 14.40, -0.02, M["conc_l"])
# GF floor finishes per room: usable rect +0.05 each side so the finish runs
# under the 0.10 partition bands (walls stand on the finish edge, no gap).
for k, r in R.items():
    if r["floor"] == 1 and r["cat"] != "outdoor":
        box("HUB_FLOOR_G_" + k.upper(), r["x0"]-0.05, r["y0"]-0.05, -0.02,
            r["x1"]+0.05, r["y1"]+0.05, 0.0, M[r["mat"]])

# intermediate slab with the single stair void (cutter overshoots the void
# south edge by 0.10 to avoid a coplanar boolean face)
slab = box("HUB_SLAB_MID", 0.00, 0.00, SLAB2[0], 7.85, 14.40, SLAB2[1], M["conc_l"])
for i, V in enumerate(VOIDS2F):
    cut(slab, box("HUB_SLAB_MID_CUT%d" % i, V[0], V[1], 2.60, V[2], V[3] + 0.10, 3.10, M["conc_l"]))

# UF finishes per room (all cats except outdoor; no 'living' special case now)
for k, r in R.items():
    if r["floor"] == 2 and r["cat"] != "outdoor":
        box("HUB_FLOOR_U_" + k.upper(), r["x0"]-0.05, r["y0"]-0.05, 2.98,
            r["x1"]+0.05, r["y1"]+0.05, 3.00, M[r["mat"]])

# ceilings (dollhouse-hideable: contain CEILING). Interior faces of ext walls:
# GF ceiling cut over the stair void (tread 14 top 2.800 passes the slab
# plane); strip y[12.60,13.60] stays solid (2.68 headroom below UF).
_cg = box("HUB_CEILING_G", 0.20, 0.20, 2.68, 7.65, 14.20, 2.70, M["white_p"])
for i, V in enumerate(VOIDS2F):
    cut(_cg, box("HUB_CEILING_G_CUT%d" % i, V[0], V[1], 2.60, V[2], V[3] + 0.10, 2.80, M["conc_l"]))
box("HUB_CEILING_U", 0.20, 0.20, 5.68, 7.65, 14.20, 5.70, M["white_p"])

# roof slab (0.40 eave all round) + teak soffit bands + parapet ring (ROOF token)
box("HUB_SLAB_ROOF", -EAVE, -EAVE, ROOF[0], 7.85 + EAVE, 14.40 + EAVE, ROOF[1], M["stucco"])
box("HUB_SLAB_ROOF_SOFFIT_TEAK_N", -EAVE, -EAVE, ROOF[0]-0.06, 7.85+EAVE, 0.00, ROOF[0], M["teak"])
box("HUB_SLAB_ROOF_SOFFIT_TEAK_S", -EAVE, 14.40, ROOF[0]-0.06, 7.85+EAVE, 14.40+EAVE, ROOF[0], M["teak"])
box("HUB_SLAB_ROOF_SOFFIT_TEAK_W", -EAVE, 0.00, ROOF[0]-0.06, 0.00, 14.40, ROOF[0], M["teak"])
box("HUB_SLAB_ROOF_SOFFIT_TEAK_E", 7.85, 0.00, ROOF[0]-0.06, 7.85+EAVE, 14.40, ROOF[0], M["teak"])
box("HUB_SLAB_ROOF_PARAPET_N", -EAVE, -EAVE, ROOF[1], 7.85+EAVE, -EAVE+0.15, PAR_TOP, M["stucco"])
box("HUB_SLAB_ROOF_PARAPET_S", -EAVE, 14.40+EAVE-0.15, ROOF[1], 7.85+EAVE, 14.40+EAVE, PAR_TOP, M["stucco"])
box("HUB_SLAB_ROOF_PARAPET_W", -EAVE, -EAVE+0.15, ROOF[1], -EAVE+0.15, 14.40+EAVE-0.15, PAR_TOP, M["stucco"])
box("HUB_SLAB_ROOF_PARAPET_E", 7.85+EAVE-0.15, -EAVE+0.15, ROOF[1], 7.85+EAVE, 14.40+EAVE-0.15, PAR_TOP, M["stucco"])

# party wall WEST (x[0,0.20], row-unit side, solid full height to roof underside).
# East stepped walls (garage 7.65-7.85 / house 7.85-8.05 / UF 7.95-8.15) -> p2a.
wall("HUB_PARTY_WALL_WEST", 0.00, 0.00, 0.20, 14.40, 0.0, 5.90, M["stucco"])
