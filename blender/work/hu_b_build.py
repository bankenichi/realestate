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
M["stucco"]    = mkmat("Stucco Warm White", "#E8DCC8", 0.9)  # R18: walls off-white, distinct from ceilings
M["conc_l"]    = mkmat("Concrete Light", "#CFC9BC", 0.75)
M["conc_bf"]   = mkmat("Concrete Board-Formed", "#C6C0B3", 0.8)
M["teak"]      = mkmat("Wood Teak Warm", "#B08356", 0.5)
M["ipe"]       = mkmat("Wood Ipe Dark Accent", "#4F3A2A", 0.55)
M["glass"]     = mkmat("Glass Clear Green", "#E8F1EC", 0.04, trans=1.0, ior=1.45)
M["glass_br"]  = mkmat("Glass Bronze Tint", "#D9C9AE", 0.08, trans=0.85, ior=1.45)
M["terr"]      = mkmat("Terrazzo Deck Warm", "#DFD2BC", 0.3)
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
M["quartz"]    = mkmat("Quartz Countertop", "#E3E0D6", 0.2)
M["cabinet"]   = mkmat("Cabinetry Matte Lacquer", "#AEB6A6", 0.5)  # R18: sage lacquer, breaks the white run
M["uph"]       = mkmat("Upholstery Weave", "#D8CFC2", 0.95)
M["uph2"]      = mkmat("Upholstery Weave Alt", "#A9705B", 0.95)  # R18: rust accent
M["teal"]      = mkmat("Accent Teal Brand", "#147D6F", 0.6)
M["white_p"]   = mkmat("Paint White Ceilings", "#F5F2EA", 0.85)
M["mirror"]    = mkmat("Mirror", "#DDE4E4", 0.02, metal=1.0)
M["porcel"]    = mkmat("Porcelain Tile Wet", "#D3DCD4", 0.35)  # R18: pale sea tint
M["epoxy"]     = mkmat("Garage Floor Epoxy", "#9A958A", 0.5)
M["lamp"]      = mkmat("Lamp Emit Warm", "#FFF3E0", 0.4, emit="#FFD9A0", estr=14.0)
M["screen"]    = mkmat("TV Screen Off", "#101010", 0.3)
M["appl"]      = mkmat("Appliance Steel", "#C9C9C9", 0.35, metal=0.8)
M["linen"]     = mkmat("Bed Linen", "#E4DCC8", 0.9)
M["car"]       = mkmat("Car Body Neutral", "#4A5058", 0.35, metal=0.6)
M["car_suv"]   = mkmat("Car Body Deep Blue", "#2C3E52", 0.45, metal=0.15)
M["car_pck"]   = mkmat("Car Body Silver", "#AEB4B9", 0.40, metal=0.20)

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
_tint("stucco", "#E8DCC8")
_tint("conc_l", "#CFC9BC")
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
M["stucco_int"] = mkmat("Stucco Interior Warm Greige", "#C9BFAE", 0.9)  # R18: darker greige so wall joins read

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
    else:
        # R17: plain-color mats left the Mix Color1 at white, so every un-ramped
        # material (car paint, metal, wheels) shaded/exported WHITE. Carry the
        # Principled default into Color1.
        mx.inputs["Color1"].default_value = b.inputs["Base Color"].default_value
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
    # 28-Dec: HUB_DOOR_MBATH (Y1190, WIC pass-through) removed - master bath is
    # entered only from the master via HUB_DOOR_MBATH2 (X260); Y1190 is solid.
    dict(name="HUB_DOOR_MBATH2",      kind="int",   wall="X260",  a=12.70, b=13.50, z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_BED2",        kind="int",   wall="X490",  a=5.02, b=5.82,  z0=3.00, z1=5.10, mat="teak"),  # 28-Dec: moved S of bed foot (was 5.90-6.70, swing hit the bed)
    dict(name="HUB_DOOR_WIC2",        kind="int",   wall="X490",  a=3.00, b=3.80,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_CLOSET4",     kind="slide", wall="Y480",  a=5.60, b=6.40,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_BATH_F",      kind="int",   wall="X490",  a=0.60, b=1.40,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_BED3",        kind="int",   wall="X370",  a=3.60, b=4.40,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_CLOSET3",     kind="slide", wall="Y480",  a=1.80, b=2.60,  z0=3.00, z1=5.10, mat="teak"),
    dict(name="HUB_DOOR_OFFICE",      kind="int",   wall="Y830",  a=1.80, b=2.60,  z0=3.00, z1=5.10, mat="teak"),
]
GARAGE_OPEN = dict(a=0.70, b=6.90, z0=0.00, z1=2.30)   # street-face sectional 6.20 x 2.30 (R17: widened for SUV/pickup pair)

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
# ground slab (built plate only; corridor/yard surfaces are p2a site work).
# 28-Dec: inset 6 cm behind the exterior wall faces - the old full-plate slab
# edges were coplanar with the walls (z-fight band along the base).
box("HUB_SLAB_GROUND", 0.06, 0.06, -0.25, 7.79, 14.34, -0.02, M["conc_l"])
# GF floor finishes per room: usable rect +0.05 each side so the finish runs
# under the 0.10 partition bands (walls stand on the finish edge, no gap).
for k, r in R.items():
    if r["floor"] == 1 and r["cat"] != "outdoor":
        box("HUB_FLOOR_G_" + k.upper(), r["x0"]-0.05, r["y0"]-0.05, -0.02,
            r["x1"]+0.05, r["y1"]+0.05, 0.0, M[r["mat"]])

# intermediate slab with the single stair void (cutter overshoots the void
# south edge by 0.10 to avoid a coplanar boolean face). 28-Dec: inset 5 cm
# behind the wall faces (x[0.05,7.80] y[0.05,14.35]) - the old plate flush with
# HUB_PARTY_WALL_WEST (x=0) / ext walls z-fought as a slab-edge stripe.
slab = box("HUB_SLAB_MID", 0.05, 0.05, SLAB2[0], 7.80, 14.35, SLAB2[1], M["conc_l"])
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
    (0.70, -0.05, 0.00, 6.90, 0.25, 2.30),    # garage sectional door (R17 widened)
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
    # 28-Dec: great-room pair was buried in the solid slab (leaf/jamb/head inside the
    # 0.10 band; only handle tips showed). Openings at the leaf spans:
    (5.45, 11.30, 0.00, 5.65, 12.10, 2.10),   # entry door (great room -> hall)
    (5.45, 12.90, 0.00, 5.65, 13.70, 2.10),   # laundry door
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
# 28-Dec: solid wall (the WIC->mbath door opening was removed with HUB_DOOR_MBATH)
wall("HUB_PARTITION_U_Y1190", 1.30, 11.90, 3.70, 12.00, 3.00, 5.70, M["stucco"])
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
    (4.85, 5.02, 3.00, 5.05, 5.82, 5.10),     # bed2 door (moved S of bed foot)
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
            # R18: spindle handle both faces (identifiable door), bronze vs teak leaf
            box(name + "_HND_A", (x0+x1)/2-0.055, b-0.20, z0+1.00, (x0+x1)/2-0.02, b-0.08, z0+1.04, M["metal_b"], c)
            box(name + "_HND_B", (x0+x1)/2+0.02, b-0.20, z0+1.00, (x0+x1)/2+0.055, b-0.08, z0+1.04, M["metal_b"], c)
    else:
        y0, y1 = fixed, fixed + t_wall
        yf0, yf1 = (y0 + y1) / 2 - fd/2, (y0 + y1) / 2 + fd/2
        box(name + "_JAMB1", a, yf0, z0, a+ft, yf1, z1, M["metal_b"], c)
        box(name + "_JAMB2", b-ft, yf0, z0, b, yf1, z1, M["metal_b"], c)
        box(name + "_HEAD", a, yf0, z1-ft, b, yf1, z1, M["metal_b"], c)
        if kind != "slide":
            box(name + "_LEAF", a+0.03, (y0+y1)/2-0.02, z0+0.01, b-0.03, (y0+y1)/2+0.02, z1-0.03, M[mat_leaf], c)
            # R18: spindle handle both faces (identifiable door), bronze vs teak leaf
            box(name + "_HND_A", b-0.20, (y0+y1)/2-0.055, z0+1.00, b-0.08, (y0+y1)/2-0.02, z0+1.04, M["metal_b"], c)
            box(name + "_HND_B", b-0.20, (y0+y1)/2+0.02, z0+1.00, b-0.08, (y0+y1)/2+0.055, z0+1.04, M["metal_b"], c)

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
# R19: counter/top stopped clear of the GARAGE_HOUSE door jamb (local x 4.505) -
# was overshooting into the doorframe (user-flagged)
# 28-Dec: north run now starts at x=2.30; the fridge column (0.85 w, 0.72 d)
# takes the west end bay x[1.42,2.27] flush with the wall run (was a free-standing
# monolith mid-aisle between counter and island, blocking the kitchen).
box("HUB_FIX_KIT_COUNTER", 2.30, 9.40, 0.00, 4.46, 10.00, 0.86, M["cabinet"])
box("HUB_FIX_KIT_TOP", 2.28, 9.38, 0.86, 4.48, 10.02, 0.90, M["quartz"])
box("HUB_FIX_ISLAND", 2.00, 11.20, 0.00, 3.60, 12.10, 0.86, M["cabinet"])
box("HUB_FIX_ISLAND_TOP", 1.96, 11.16, 0.86, 3.64, 12.14, 0.90, M["teak"])

# ---------------- site: plot 9.2 x 18.4, street at -Y ----------------
box("HUB_SITE_GROUND", -6.0, -7.0, -0.40, 15.5, 26.0, -0.25, M["grass"], C_HERO)
box("HUB_SITE_CORRIDOR", 7.85, 0.00, -0.30, 9.20, 14.40, -0.24, M["paver"])
box("HUB_SITE_YARD", 0.00, 14.40, -0.30, 9.20, 18.40, -0.24, M["grass"])
box("HUB_SITE_STREET", -6.0, -4.00, -0.30, 15.5, -1.50, -0.12, M["asphalt"])
box("HUB_SITE_CURB", -6.0, -1.50, -0.30, 15.5, -1.35, -0.05, M["conc_l"])
box("HUB_SITE_WALK_ENTRY", 7.85, -1.35, -0.30, 9.20, 0.00, -0.05, M["paver"])
box("HUB_SITE_APRON", 0.60, -1.35, -0.30, 6.85, 0.00, -0.05, M["paver"])
# yard tree (context; stays whole in dollhouse - TREE exempt)
cyl("HUB_SITE_TREE_TRUNK", 2.0, 17.6, -0.30, 1.6, 0.07, M["ipe"], seg=16)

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
# great room: coffee table, dining stools at island
# 28-Dec user ruling: SOFA REMOVED - seat intersected the island top (clip in renders).
box("HUB_FIX_COFFEE_TOP", 3.90, 12.30, 0.30, 4.40, 13.20, 0.35, M["teak"])
box("HUB_FIX_COFFEE_PED", 4.05, 12.50, 0.00, 4.25, 13.00, 0.30, M["metal_k"])
cyl("HUB_FIX_STOOL_1", 3.85, 11.45, 0.00, 0.45, 0.17, M["ipe"])
cyl("HUB_FIX_STOOL_2", 3.85, 11.95, 0.00, 0.45, 0.17, M["ipe"])
# R16 lived-in props: island pendants + bowl + board + kettle
cyl("HUB_DEC_PEND1_ROD", 2.40, 11.65, 2.10, 2.58, 0.012, M["metal_k"])
cyl("HUB_DEC_PEND1_SHADE", 2.40, 11.65, 1.98, 2.12, 0.13, M["lamp"])
cyl("HUB_DEC_PEND2_ROD", 3.20, 11.65, 2.10, 2.58, 0.012, M["metal_k"])
cyl("HUB_DEC_PEND2_SHADE", 3.20, 11.65, 1.98, 2.12, 0.13, M["lamp"])
cyl("HUB_DEC_BOWL", 2.80, 11.65, 0.90, 0.97, 0.12, M["porcel"])
b2 = None  # (no-op keeps block tidy)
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

# R17 user ruling: cars parked CLOSE (real bay spacing, door room between),
# full-size SUV + pickup, wall shelves + workbench along living-side (south)
# wall. Garage usable x[0.20,7.65] y[0.20,9.30]; house door x[4.50,5.40] on
# y=9.30 -> keep-out x[4.40,5.50] for the leaf swing. Sectional door
# x[0.85,6.60] on y=0 (rolls up, no floor swing).
# --- Car 1: SUV 1.95 w x 4.85 l, x[1.05,3.00] y[1.45,6.30] ---
_bx0, _bx1 = 1.05, 3.00
box("HUB_FIX_CAR_BODY_1", _bx0, 1.45, 0.42, _bx1, 6.30, 0.95, M["car_suv"])
box("HUB_FIX_CAR_HOOD_1", _bx0+0.04, 1.45, 0.95, _bx1-0.04, 2.55, 1.06, M["car_suv"])
box("HUB_FIX_CAR_TRUNK_1", _bx0+0.04, 5.05, 0.95, _bx1-0.04, 6.30, 1.06, M["car_suv"])
box("HUB_FIX_CAR_CAB_1", _bx0+0.10, 2.55, 0.95, _bx1-0.10, 5.05, 1.46, M["glass_br"])
box("HUB_FIX_CAR_TOP_1", _bx0+0.06, 2.80, 1.46, _bx1-0.06, 4.90, 1.56, M["car_suv"])
box("HUB_FIX_CAR_MIR_1L", _bx0-0.14, 2.62, 1.18, _bx0, 2.82, 1.34, M["car_suv"])
box("HUB_FIX_CAR_MIR_1R", _bx1, 2.62, 1.18, _bx1+0.14, 2.82, 1.34, M["car_suv"])
for _wx in (_bx0+0.10, _bx1-0.10):
    for _wy in (2.55, 5.35):
        _wheel("HUB_FIX_CAR_W1_%.2f_%.2f" % (_wx, _wy), _wx, _wy, 0.40, 0.40, 0.26, M["metal_k"])
# --- Car 2: pickup 2.00 w x 5.30 l, x[4.70,6.70] y[1.30,6.60] ---
_bx0, _bx1 = 4.70, 6.70
box("HUB_FIX_CAR_BODY_2", _bx0, 1.30, 0.48, _bx1, 6.60, 0.98, M["car_pck"])
box("HUB_FIX_CAR_HOOD_2", _bx0+0.04, 1.30, 0.98, _bx1-0.04, 2.45, 1.10, M["car_pck"])
box("HUB_FIX_CAR_CAB_2", _bx0+0.10, 2.45, 0.98, _bx1-0.10, 4.15, 1.48, M["glass_br"])
box("HUB_FIX_CAR_TOP_2", _bx0+0.06, 2.70, 1.48, _bx1-0.06, 4.15, 1.58, M["car_pck"])
box("HUB_FIX_CAR_BEDL_2", _bx0, 4.15, 0.98, _bx0+0.10, 6.60, 1.22, M["car_pck"])
box("HUB_FIX_CAR_BEDR_2", _bx1-0.10, 4.15, 0.98, _bx1, 6.60, 1.22, M["car_pck"])
box("HUB_FIX_CAR_TAIL_2", _bx0, 6.50, 0.98, _bx1, 6.60, 1.22, M["car_pck"])
box("HUB_FIX_CAR_MIR_2L", _bx0-0.14, 2.52, 1.14, _bx0, 2.72, 1.30, M["car_pck"])
box("HUB_FIX_CAR_MIR_2R", _bx1, 2.52, 1.14, _bx1+0.14, 2.72, 1.30, M["car_pck"])
for _wx in (_bx0+0.10, _bx1-0.10):
    for _wy in (2.30, 5.60):
        _wheel("HUB_FIX_CAR_W2_%.2f_%.2f" % (_wx, _wy), _wx, _wy, 0.42, 0.42, 0.26, M["metal_k"])
# --- wall storage: W front low shelves / W rear tall / E front tall / E rear tall ---
box("HUB_STO_WFR", 0.20, 0.35, 0.00, 0.60, 1.30, 1.10, M["cabinet"])
box("HUB_STO_WRE", 0.20, 6.90, 0.00, 0.62, 8.60, 2.20, M["cabinet"])
box("HUB_STO_EFR", 7.23, 0.35, 0.00, 7.65, 1.25, 2.20, M["cabinet"])
box("HUB_STO_ERE", 7.23, 6.75, 0.00, 7.65, 8.68, 2.20, M["cabinet"])
# --- workbench + upper shelves along south (living-side) wall; door keep-out ---
box("HUB_STO_BEN_A", 0.30, 8.70, 0.00, 4.40, 9.30, 0.85, M["cabinet"])
box("HUB_STO_BEN_A_TOP", 0.28, 8.68, 0.85, 4.40, 9.30, 0.90, M["quartz"])
box("HUB_STO_BEN_B", 5.50, 8.70, 0.00, 7.65, 9.30, 0.85, M["cabinet"])
box("HUB_STO_BEN_B_TOP", 5.50, 8.68, 0.85, 7.65, 9.30, 0.90, M["quartz"])
box("HUB_STO_SHF_A", 0.40, 9.00, 1.50, 4.30, 9.30, 1.55, M["teak"])
box("HUB_STO_SHF_B", 5.60, 9.00, 1.50, 7.55, 9.30, 1.55, M["teak"])
# lived-in garage clutter: bins on bench tops, toolbox, boxes on shelves
box("HUB_STO_BIN1", 0.60, 8.85, 0.90, 1.00, 9.20, 1.15, M["teal"])
box("HUB_STO_BIN2", 1.10, 8.85, 0.90, 1.45, 9.20, 1.10, M["ipe"])
box("HUB_STO_BIN3", 3.60, 8.85, 0.90, 4.00, 9.20, 1.20, M["metal_k"])
box("HUB_STO_TBOX", 6.00, 8.85, 0.90, 6.55, 9.20, 1.12, M["metal_b"])
box("HUB_STO_BOX1", 0.80, 9.05, 1.55, 1.20, 9.28, 1.78, M["cabinet"])
box("HUB_STO_BOX2", 2.60, 9.05, 1.55, 3.10, 9.28, 1.72, M["uph2"])
# laundry machines + yard clothesline
box("HUB_FIX_WASHER", 7.10, 12.70, 0.00, 7.65, 13.25, 0.85, M["appl"])
box("HUB_FIX_DRYER", 7.10, 13.35, 0.00, 7.65, 13.90, 0.85, M["appl"])
cyl("HUB_FIX_LINE_POST_1", 5.00, 15.60, -0.30, 1.75, 0.03, M["metal_k"])
cyl("HUB_FIX_LINE_POST_2", 5.00, 17.00, -0.30, 1.75, 0.03, M["metal_k"])
box("HUB_FIX_LINE", 4.98, 15.60, 1.70, 5.02, 17.00, 1.74, M["white_p"])
# baths: realistic, to-scale fixtures (28-Dec rebuild: the old 0.45 box WC,
# 1.10x0.75 tub block and 0.80x0.55 shower pad were far undersized and the
# master-bath vanity sat in the WIC doorway).
M["porc_d"] = mkmat("Porcelain Shadow", "#9FB2AE", 0.25)
def _b(name, x0, y0, z0, x1, y1, z1, mat):
    box(name, x0, y0, z0, x1, y1, z1, mat, C_HERO)


def _vanity(tag, x0, y0, x1, y1, z0, wall, bcx, bcy):
    """Wall-hugging vanity: cabinet + quartz top (2 cm overhang on open sides) +
    undermount basin recess + wall-side mixer tap. Base rect = cabinet body."""
    _b("HUB_FIX_VAN_" + tag, x0, y0, z0, x1, y1, z0 + 0.82, M["cabinet"])
    tx0, ty0, tx1, ty1 = x0 - 0.02, y0 - 0.02, x1 + 0.02, y1 + 0.02
    if wall == "N": ty0 = y0
    elif wall == "S": ty1 = y1
    elif wall == "W": tx0 = x0
    else: tx1 = x1
    _b("HUB_FIX_VAN_" + tag + "_TOP", tx0, ty0, z0 + 0.82, tx1, ty1, z0 + 0.86, M["quartz"])
    _b("HUB_FIX_VAN_" + tag + "_BASIN", bcx - 0.21, bcy - 0.15, z0 + 0.86, bcx + 0.21, bcy + 0.15, z0 + 0.8655, M["porc_d"])
    _b("HUB_FIX_VAN_" + tag + "_DRAIN", bcx - 0.025, bcy - 0.025, z0 + 0.8655, bcx + 0.025, bcy + 0.025, z0 + 0.868, M["metal_b"])
    if wall == "N":
        tx, ty, sp = bcx, y0 + 0.05, (bcx - 0.02, y0 + 0.05, bcx + 0.02, bcy - 0.03)
    elif wall == "S":
        tx, ty, sp = bcx, y1 - 0.05, (bcx - 0.02, bcy + 0.03, bcx + 0.02, y1 - 0.05)
    elif wall == "W":
        tx, ty, sp = x0 + 0.05, bcy, (x0 + 0.05, bcy - 0.02, bcx - 0.03, bcy + 0.02)
    else:
        tx, ty, sp = x1 - 0.05, bcy, (bcx + 0.03, bcy - 0.02, x1 - 0.05, bcy + 0.02)
    cyl("HUB_FIX_VAN_" + tag + "_TAP", tx, ty, z0 + 0.86, z0 + 1.13, 0.014, M["metal_b"], C_HERO, 12)
    _b("HUB_FIX_VAN_" + tag + "_SPOUT", sp[0], sp[1], z0 + 1.10, sp[2], sp[3], z0 + 1.13, M["metal_b"])

def _wc(name, cx, cy, facing, z0):
    """Close-coupled WC: tank + lid, pedestal, bowl, seat. (cx,cy) = footprint
    centre; footprint 0.40 w x 0.66 d; tank back sits 0.33 behind centre."""
    def W(lx, ly):
        if facing == "N": return (cx + lx, cy - ly)
        if facing == "S": return (cx + lx, cy + ly)
        if facing == "E": return (cx + ly, cy - lx)
        return (cx - ly, cy + lx)
    def wbox(sfx, ax0, ay0, ax1, ay1, h0, h1, mat):
        p, q = W(ax0, ay0), W(ax1, ay1)
        _b(name + sfx, min(p[0], q[0]), min(p[1], q[1]), z0 + h0, max(p[0], q[0]), max(p[1], q[1]), z0 + h1, mat)
    def wcyl(sfx, lx, ly, r, h0, h1, mat, seg=24):
        p = W(lx, ly)
        cyl(name + sfx, p[0], p[1], z0 + h0, z0 + h1, r, mat, C_HERO, seg)
    wbox("_TANK", -0.19, -0.33, 0.19, -0.15, 0.40, 0.80, M["porcel"])
    wbox("_LID", -0.195, -0.335, 0.195, -0.145, 0.80, 0.825, M["porcel"])
    wcyl("_PED", 0.0, 0.07, 0.15, 0.0, 0.32, M["porcel"])
    wcyl("_BOWL", 0.0, 0.10, 0.20, 0.32, 0.40, M["porcel"])
    wcyl("_SEAT", 0.0, 0.10, 0.21, 0.40, 0.44, M["quartz"])

# --- Bath GF (x[5.60,7.65] y[9.40,11.00]): vanity on N wall (1.00x0.50),
#     WC on E wall under the high window, clear of the 0.8 m door sweep.
_vanity("G", 6.55, 9.40, 7.55, 9.90, 0.00, "N", 7.05, 9.66)
_wc("HUB_FIX_WC_G", 7.32, 10.62, "W", 0.00)
# --- Master bath (x[1.30,3.70] y[12.00,14.20]): 28-Dec redesign (user: cramped).
#     Entry only from the master via DOOR_MBATH2 (X260, y 12.70..13.50, hinge N,
#     opens W: sweep x[2.90,3.70] y[12.70,13.50]). Wet room along the W wall:
#     2.00x0.76 tub under the high S window + fixed glass screen (panel
#     y 12.86..14.08, open entry at the N end), wall rain head / mixer / slide
#     bar; teak bath tray on the open end. WC under the S window east of the tub
#     (tank y<=14.19), vanity + mirror stay on the N wall.
_b("HUB_FIX_TUB_M", 1.32, 12.10, 3.00, 2.08, 14.10, 3.56, M["porcel"])
_b("HUB_FIX_TUB_M_BASIN", 1.41, 12.20, 3.558, 1.99, 14.00, 3.566, M["porc_d"])
_b("HUB_FIX_SHWR_M_GL_E", 2.06, 12.86, 3.56, 2.08, 14.08, 5.06, M["glass"])
_b("HUB_FIX_SHWR_M_RAIL_E", 2.055, 12.845, 5.06, 2.085, 14.10, 5.10, M["metal_b"])
_b("HUB_FIX_SHWR_M_POST", 2.057, 12.845, 3.56, 2.083, 12.871, 5.10, M["metal_b"])
_b("HUB_FIX_SHWR_M_ARM", 1.30, 13.62, 4.95, 1.60, 13.66, 4.99, M["metal_b"])
cyl("HUB_FIX_SHWR_M_HEAD", 1.64, 13.64, 4.90, 4.93, 0.11, M["metal_b"], C_HERO, 20)
_b("HUB_FIX_SHWR_M_MIXER", 1.30, 12.46, 3.62, 1.335, 12.62, 3.74, M["metal_b"])
_b("HUB_FIX_SHWR_M_SPOUT", 1.30, 12.515, 3.57, 1.50, 12.555, 3.61, M["metal_b"])
_b("HUB_FIX_SHWR_M_BAR", 1.30, 13.18, 4.05, 1.325, 13.22, 4.85, M["metal_b"])
_b("HUB_FIX_SHWR_M_HAND", 1.325, 13.155, 4.60, 1.40, 13.245, 4.82, M["metal_b"])
_b("HUB_FIX_TUB_M_TRAY", 1.27, 12.58, 3.56, 2.13, 12.74, 3.60, M["teak"])
_b("HUB_FIX_TUB_M_TOWEL", 1.48, 12.60, 3.60, 1.80, 12.72, 3.69, M["linen"])
_wc("HUB_FIX_WC_M", 3.10, 13.86, "N", 3.00)
_vanity("M", 2.55, 12.00, 3.65, 12.50, 3.00, "N", 3.10, 12.26)
# --- Family bath (x[5.00,7.65] y[0.20,2.20]): 1.70x0.75 tub on E wall, WC on
#     N wall, vanity on S wall (door sweeps x<=5.75, y 0.60..1.40)
_b("HUB_FIX_TUB_F", 6.90, 0.25, 3.00, 7.65, 1.95, 3.56, M["porcel"])
_b("HUB_FIX_TUB_F_BASIN", 7.01, 0.37, 3.558, 7.56, 1.83, 3.566, M["porc_d"])
cyl("HUB_FIX_TUB_F_TAP", 7.30, 0.31, 3.56, 3.76, 0.016, M["metal_b"], C_HERO, 12)
_b("HUB_FIX_TUB_F_SPOUT", 7.28, 0.31, 3.72, 7.32, 0.46, 3.76, M["metal_b"])
_wc("HUB_FIX_WC_F", 6.20, 0.53, "S", 3.00)
_vanity("F", 5.05, 1.70, 6.05, 2.20, 3.00, "S", 5.55, 1.94)
# lamp discs: ONE per net room (+ garage) at the rect centre, R18: every room lit,
# centre placement can never collide with a wall. GF z2.56 / UF z5.56.
for _k, _r in R.items():
    if _r["cat"] == "outdoor":
        continue
    _lz = 2.56 if _r["floor"] == 1 else 5.56
    _lx = (_r["x0"] + _r["x1"]) / 2.0
    _ly = (_r["y0"] + _r["y1"]) / 2.0
    cyl("HUB_LMP_" + _k.upper(), _lx, _ly, _lz, _lz + 0.04, 0.16, M["lamp"], seg=24)
# =====================================================================
# PART 2c: structure-only extras (round-13 program). p2b (furniture/
# fixtures/staging) stays EXCLUDED - decorator pass furnishes later.
# Threshold strips at the three door transitions (metal_b seam).
# =====================================================================
box("HUB_FIX_THRESHOLD_GARAGE_HOUSE", 4.30, 9.05, -0.02, 5.20, 9.15, 0.005, M["metal_b"])
box("HUB_FIX_THRESHOLD_ENTRY", 7.25, 11.00, -0.02, 7.45, 11.90, 0.005, M["metal_b"])
box("HUB_FIX_THRESHOLD_LAUNDRY_YARD", 5.90, 13.40, -0.02, 6.80, 13.60, 0.005, M["metal_b"])
# hu_b_p3b_decor.py : HERO B interior decoration pass (additive; inserted
# between p2c and p3 in the concat build).  box(name, x0,y0,z0, x1,y1,z1, mat)
# cyl(name, cx,cy,z0,z1,r,mat,seg)  [p1 conventions].  UF items sit on z=3.0.
# All placements checked against door swings / window bands / existing fixtures
# (see goal_parity_notes R3 for the clearance table).

M_RUG = mkmat("Rug Warm Sand", "#B98D6F", 1.0)
M_PLANT = mkmat("Plant Green", "#3F7349", 0.8)
M_POT = mkmat("Pot Clay", "#9C6B4F", 0.8)
M_RATTAN = mkmat("Rattan Warm", "#8A6F4D", 0.8)

def b(name, x0, y0, z0, x1, y1, z1, m):
    box(name, x0, y0, z0, x1, y1, z1, m, C_HERO)

def plant(name, cx, cy, z0, r=0.15, h=1.10):
    cyl(name + "_POT", cx, cy, z0, z0 + 0.32, r, M_POT, C_HERO)
    cyl(name + "_CN1", cx, cy, z0 + 0.32, z0 + 0.32 + (h - 0.32) * 0.6, r * 1.7, M_PLANT, C_HERO)
    cyl(name + "_CN2", cx, cy, z0 + 0.32 + (h - 0.32) * 0.6, z0 + h, r * 1.2, M_PLANT, C_HERO)

# ================= GROUND FLOOR (z base 0) =================
# ---- R16 user ruling: NO standalone dining table - the island doubles as the
#      table (stools at island in the presentation staging). Table+chairs removed. ----

# ---- Kitchen: sink + cooktop + hood + fridge column (clear of garage/house
#      door swing x4.5-5.4 y<=10.3 and bath door arc x4.7-5.5 y9.5-10.3) ----
b("HUB_DEC_SINK_RIM", 2.45, 9.52, 0.90, 3.05, 9.88, 0.905, M["appl"])
cyl("HUB_DEC_SINK_TAP", 2.75, 9.47, 0.90, 1.18, 0.015, M["appl"], C_HERO)
b("HUB_DEC_SINK_SPOUT", 2.73, 9.47, 1.14,2.77, 9.60, 1.18, M["appl"])
b("HUB_DEC_COOKTOP", 3.30, 9.50, 0.90, 3.90, 9.90, 0.912, M["screen"])
b("HUB_DEC_HOOD", 3.25, 9.42, 1.45, 3.95, 9.80, 1.82, M["appl"])
# 28-Dec user: fridge was a free-standing monolith mid-aisle ("in the way in the
# middle of the great room"). Now flush in the west end bay of the north run:
# x[1.42,2.27] (0.85 w) x y[9.40,10.12] (0.72 d, 0.10 proud of counter), h 1.95,
# handles on the south (room-facing) doors; counter run resumes at x=2.30.
b("HUB_DEC_FRIDGE", 1.42, 9.40, 0.00, 2.27, 10.12, 1.95, M["appl"])
b("HUB_DEC_FRIDGE_SEAM", 1.44, 10.118, 0.78, 2.25, 10.128, 0.80, M["metal_k"])
b("HUB_DEC_FRIDGE_H1", 1.78, 10.12, 0.95, 1.82, 10.17, 1.45, M["metal_k"])
b("HUB_DEC_FRIDGE_H2", 1.87, 10.12, 0.95, 1.91, 10.17, 1.45, M["metal_k"])
b("HUB_DEC_FRIDGE_H3", 1.60, 10.12, 0.68, 2.09, 10.16, 0.72, M["metal_k"])

# ---- GF mirrors ----
b("HUB_DEC_MIR_G", 6.62, 9.41, 1.20, 7.48, 9.45, 1.85, M["mirror"])   # bath GF, N wall over vanity

# ---- Rugs (GF) ----
b("HUB_DEC_RUG_GR", 3.72, 12.10, 0.00, 5.10, 13.60, 0.02, M_RUG)      # great room / coffee

# ---- Plants (GF) ----
plant("HUB_DEC_PL_GR", 5.15, 13.90, 0.0)

# ---- Master dresser (UF master SE corner: E wall south of the E window) ----
# 28-Dec: was at GF coords x6.55-7.45 y10.05-10.55 z0-0.88 = literally inside
# bath GF (the wooden box filling the middle of the GF bathroom). Master rect is
# x[3.80,7.65] y[10.00,14.20] (local z -14.2..-10.0); E window y10.9-12.5
# (z -12.5..-10.9). Body x[7.15,7.65] y[10.02,10.85] z[3.00,3.85] (local
# z -10.85..-10.02), clear of the bed/nightstands/plant and the DOOR_MASTER swing.
b("HUB_DEC_DRS_M", 7.15, 10.02, 3.00, 7.65, 10.85, 3.85, M["cabinet"])
b("HUB_DEC_DRS_M_T", 7.13, 10.00, 3.85, 7.65, 10.87, 3.88, M["teak"])

# ---- Office / Studio desk + chair (W wall; DOOR_OFFICE arc x1.8-2.6 y7.5-8.3) ----
# R17: office desk+chair were misplaced at GF west wall (inside garage, clashing
# with STO_WRE); moved to UF office (rect x[0.15,3.75] y[6.15,8.35], floor z3.0)
b("HUB_DEC_DSK_T", 0.25, 6.40, 3.70, 0.95, 7.60, 3.75, M["teak"])
b("HUB_DEC_DSK_L1", 0.27, 6.42, 3.00, 0.35, 7.58, 3.70, M["ipe"])
b("HUB_DEC_DSK_L2", 0.85, 6.42, 3.00, 0.93, 7.58, 3.70, M["ipe"])
b("HUB_DEC_OFC_CH_S", 1.05, 6.80, 3.42, 1.45, 7.20, 3.46, M["uph2"])
b("HUB_DEC_OFC_CH_B", 1.40, 6.80, 3.46, 1.45, 7.20, 3.85, M["uph2"])
b("HUB_DEC_OFC_CH_L", 1.20, 6.95, 3.00, 1.30, 7.05, 3.42, M["metal_k"])

# ---- Storage shelf (WIC2 door arc x5.0-5.8 y3.0-3.8 -> shelf y<=2.95) ----
# R18: shelf stood inside car 2's footprint (x5.05-5.45 y2.35-2.95); moved to the
# garage west wall, clear of car 1 (x>=1.015) and the rear benches (y>=8.6).
b("HUB_DEC_SHELF_ST", 0.45, 4.50, 0.00, 0.85, 5.10, 1.80, M["cabinet"])

# ---- Patio bistro (yard; LAUNDRY_YARD arc y<=15.2, clothesline x~5.0) ----
# R16: ground rebased to -0.24 (flush yard); bistro set sunk to match
_zb = -0.24
b("HUB_DEC_BIST_PAD", 6.30, 15.80, _zb - 0.06, 8.30, 16.90, _zb, M["paver"])
b("HUB_DEC_BIST_T", 7.05, 16.05, _zb + 0.68, 7.55, 16.55, _zb + 0.72, M["teak"])
b("HUB_DEC_BIST_P", 7.27, 16.27, _zb, 7.33, 16.33, _zb + 0.68, M["metal_k"])
b("HUB_DEC_BIST_BS", 7.15, 16.15, _zb, 7.45, 16.45, _zb + 0.03, M["metal_k"])
for _ci, (_cx, _cy) in enumerate(((6.725, 16.30), (7.875, 16.30))):
    b("HUB_DEC_BIST_C%d_S" % _ci, _cx-0.175, _cy-0.20, _zb + 0.42, _cx+0.175, _cy+0.20, _zb + 0.46, M_RATTAN)
    _bx0 = _cx-0.175 if _ci == 0 else _cx+0.125
    b("HUB_DEC_BIST_C%d_B" % _ci, _bx0, _cy-0.20, _zb + 0.46, _bx0+0.05, _cy+0.20, _zb + 0.80, M_RATTAN)
    for _lx, _ly in ((_cx-0.145, _cy-0.17), (_cx+0.145, _cy-0.17),
                     (_cx-0.145, _cy+0.17), (_cx+0.145, _cy+0.17)):
        b("HUB_DEC_BIST_C%d_L_%.2f_%.2f" % (_ci, _lx, _ly),
          _lx-0.02, _ly-0.02, _zb, _lx+0.02, _ly+0.02, _zb + 0.42, M["metal_k"])

# ================= UPPER FLOOR (z base 3.0) =================
Z = 3.0
# ---- Nightstands (M x2, bed2 x2, bed3 x1) ----
for tag, x0, x1 in (("M1", 4.05, 4.50), ("M2", 6.45, 6.90),
                    ("B2W", 5.05, 5.50), ("B2E", 7.05, 7.50),
                    ("B3", 2.55, 3.00)):
    y0 = 13.55 if tag.startswith("M") else (7.40 if tag.startswith("B2") else 2.70)
    y1 = y0 + 0.45
    b("HUB_DEC_NS%s" % tag, x0, y0, Z, x1, y1, Z + 0.50, M["cabinet"])
    b("HUB_DEC_NS%s_T" % tag, x0 - 0.02, y0 - 0.02, Z + 0.50, x1 + 0.02, y1 + 0.02, Z + 0.53, M["teak"])

# ---- UF mirrors (VAN_M N wall y12.0; VAN_F S wall y2.2) ----
b("HUB_DEC_MIR_M", 2.68, 12.01, Z + 1.20, 3.52, 12.05, Z + 1.85, M["mirror"])
b("HUB_DEC_MIR_F", 5.12, 2.145, Z + 1.20, 5.98, 2.19, Z + 1.85, M["mirror"])

# ---- Rugs (UF: master foot, bed3 foot; 28-Dec sized to the room) ----
b("HUB_DEC_RUG_M", 4.45, 11.20, Z, 6.55, 12.60, Z + 0.02, M_RUG)
b("HUB_DEC_RUG_B3", 0.95, 0.55, Z, 2.65, 2.10, Z + 0.02, M_RUG)
# R16: warm clay blankets on all three beds (grey slabs read as unfinished)
b("HUB_DEC_BL_M", 4.65, 12.35, 3.55, 6.35, 12.95, 3.62, M_RUG)
b("HUB_DEC_BL_2", 5.65, 6.15, 3.55, 6.95, 6.75, 3.62, M_RUG)
b("HUB_DEC_BL_3", 1.15, 1.35, 3.55, 2.45, 1.95, 3.62, M_RUG)

# ---- Plants (UF: hall W arm, master NE corner) ----
plant("HUB_DEC_PL_H", 0.55, 8.75, Z, r=0.13, h=1.05)
plant("HUB_DEC_PL_M", 7.30, 13.80, Z)

print("[DECOR_B] objects added: %d" % sum(1 for o in bpy.data.objects if o.name.startswith("HUB_DEC_")))
# =====================================================================
# hu_b_p3.py -- PART 3/4: render rig / QA / schedule / SVG / renders /
# dollhouse.  Hero Unit B ROUND 13 (plot 8.8 x 17.6, structure-only).
# Concat order: p1 + p2a + p2c + p3.  p2b EXCLUDED.
# Headless only: blender --background --python <build script>
# Sentinels: P3DIAG P3QA P3SVG P3RENDER P3DOLL
# =====================================================================
import os
import json
import time
import bpy
from math import radians, degrees, atan2
from mathutils import Vector, Quaternion

P3_T0 = time.time()
_P3_HERE = os.path.dirname(os.path.abspath(__file__))
P3_ROOT = os.path.abspath(os.path.join(_P3_HERE, "..", ".."))
P3_BLEND = os.path.join(P3_ROOT, "blender", "work", "hu_b.blend")
P3_SCHED = os.path.join(P3_ROOT, "blueprints", "opt_B", "hero_b_room_schedule.json")
P3_SVG_G = os.path.join(P3_ROOT, "blueprints", "opt_B", "hero_b_plan_ground.svg")
P3_SVG_U = os.path.join(P3_ROOT, "blueprints", "opt_B", "hero_b_plan_upper.svg")
P3_PREVIEW = os.path.join(P3_ROOT, "renders", "preview")
for _p3d in (os.path.dirname(P3_BLEND), os.path.dirname(P3_SCHED), P3_PREVIEW):
    os.makedirs(_p3d, exist_ok=True)


def p3log(tag, msg):
    print("[%s] %s" % (tag, msg), flush=True)


def p3_mat(name, rgba=None, rough=0.85):
    """Get-or-create Principled material by exact name."""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = None
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            bsdf = n
            break
    if bsdf is None:
        bsdf = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    if rgba is not None:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = rough
    return m


def p3_doll_ipe():
    return p3_mat("DollIpe", (0.045, 0.028, 0.020, 1.0), 0.9)


def p3_get_coll(name):
    try:
        if name in COL:
            return COL[name]
    except NameError:
        pass
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    try:
        COL[name] = c
    except NameError:
        pass
    return c


def p3_bind():
    global C_LC
    if "C_LC" not in globals() or C_LC is None:
        C_LC = p3_get_coll("06_Lighting_Cameras")


def p3_make_cam(name, loc, target, lens=35.0, tilt=0.0, ortho=None):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
        cd.sensor_width = 36.0
        cd.sensor_fit = 'HORIZONTAL'
    cd.clip_start = 0.05
    cd.clip_end = 600.0
    ob = bpy.data.objects.new(name, cd)
    C_LC.objects.link(ob)
    ob.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat('-Z', 'Y')
    if tilt:
        q = q @ Quaternion((1.0, 0.0, 0.0), radians(tilt))
    ob.rotation_euler = q.to_euler()
    return ob

# =====================================================================
# CHUNK B: rig globals, void rects, sun/sky/fill, discs, diagnostics
# =====================================================================
import math as _m

P3_TGT = {}
SUN = None
FILL = None
WORLD = None
P3_VOID_RECTS = [(0.20, 9.10, 1.20, 12.60)]   # round-13: single full-run stair void

def p3_room_items():
    """Defensive R adapter -> list of dicts."""
    out = []
    try:
        raw = R
    except NameError:
        p3log("P3DIAG", "R missing"); return out
    rows = list(raw.values()) if isinstance(raw, dict) else list(raw)
    for it in rows:
        if isinstance(it, dict):
            out.append(it)
        elif isinstance(it, (list, tuple)) and len(it) >= 9:
            out.append(dict(floor=it[0], name=it[1], x0=it[2], y0=it[3],
                            x1=it[4], y1=it[5], mat=it[6], cat=it[8], net=it[7]))
    return out

def p3_bind_rig():
    global C_LC, SUN, FILL, WORLD
    p3_bind()
    ld = bpy.data.lights.new("HUB_SUN", 'SUN')
    ld.energy = 9.0
    ld.color = (1.0, 0.9529, 0.8784)
    ld.angle = _m.radians(2.0)
    SUN = bpy.data.objects.new("HUB_SUN", ld)
    C_LC.objects.link(ob_ok := SUN)
    SUN.location = (0.0, 0.0, 12.0)
    SUN.rotation_euler = (_m.radians(48.0), 0.0, _m.radians(-40.0))
    w = bpy.data.worlds.get("World")
    if w is None:
        w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for _prop in ("sky_type", "sky_model", "type"):
        try:
            setattr(sky, _prop, 'NISHITA')
            break
        except Exception:
            continue
    else:
        p3log("P3DIAG", "sky type prop failed; kept default")
    for k, v in (("sun_disc", False), ("sun_elevation", _m.radians(42.0)),
                 ("air_density", 1.0), ("ozone_density", 1.0)):
        try:
            setattr(sky, k, v)
        except Exception:
            p3log("P3DIAG", "sky attr skip " + k)
    for _dk in ("dust_density", "dust"):
        try:
            setattr(sky, _dk, 0.5)
            break
        except Exception:
            continue
    bg.inputs["Strength"].default_value = 0.30
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    WORLD = w
    for _nm, _z, _e in (("HUB_COVE_G", 2.60, 150.0), ("HUB_COVE_U", 5.60, 240.0)):
        _ld = bpy.data.lights.new(_nm, 'AREA')
        _ld.shape = 'RECTANGLE'
        _ld.size = 6.5
        _ld.size_y = 12.6
        _ld.energy = _e
        _ld.color = (1.0, 0.95, 0.88)
        _ob = bpy.data.objects.new(_nm, _ld)
        C_LC.objects.link(_ob)
        _ob.location = (3.7, 6.8, _z)
    p3log("P3DIAG", "rig ok coll=" + C_LC.name)

def p3_sun_for(cam_name):
    """View-bearing sun rule; top-down cams fixed (32,0,-40) deg."""
    if SUN is None:
        return
    loc = Vector(bpy.data.objects[cam_name].location)
    tgt = Vector(P3_TGT.get(cam_name, (3.7, 8.8, 1.5)))
    d = tgt - loc
    if abs(d.z) / max(d.length, 1e-9) > 0.99:
        SUN.rotation_euler = (_m.radians(48.0), 0.0, _m.radians(-40.0))
        return
    psi = _m.degrees(_m.atan2(d.x, d.y))
    SUN.rotation_euler = (_m.radians(48.0), 0.0, _m.radians(-(psi + 40.0)))

def p3_fill(cam_name):
    """100 W 5x5 m area fill, camera-left, #E9F0F4, aimed at target."""
    global FILL
    if FILL is None:
        ld = bpy.data.lights.new("HUB_FILL", 'AREA')
        ld.energy = 100.0
        ld.size = 5.0
        ld.color = (0.9137, 0.9412, 0.9569)
        FILL = bpy.data.objects.new("HUB_FILL", ld)
        C_LC.objects.link(FILL)
    FILL.data.energy = (2600.0 if cam_name == "HUB_CAM_INTERIOR_LIVING"
                        else 750.0 if cam_name == "HUB_CAM_GARAGE_INTEGRATION"
                        else 40.0)
    FILL.hide_render = cam_name.startswith("HUB_CAM_PLAN")
    FILL.visible_glossy = False
    loc = Vector(bpy.data.objects[cam_name].location)
    tgt = Vector(P3_TGT.get(cam_name, (3.7, 8.8, 1.5)))
    d = tgt - loc
    horiz = _m.hypot(d.x, d.y) or 1.0
    lx, ly = -d.y / horiz, d.x / horiz
    side = min(5.0, horiz * 0.6)
    fz = max(1.2, min(loc.z - 0.3, 5.4))
    FILL.location = (loc.x + lx * side, loc.y + ly * side, fz)
    q = (tgt - Vector(FILL.location)).to_track_quat('-Z', 'Y')
    FILL.rotation_euler = q.to_euler()

def p3_cyl(name, x, y, z0, z1, r, mat, seg=16):
    """Deterministic cylinder (no bpy.ops context needed)."""
    me = bpy.data.meshes.new(name)
    b = bmesh.new()
    bot, top = [], []
    for i in range(seg):
        a = 2.0 * _m.pi * i / seg
        px, py = x + r * _m.cos(a), y + r * _m.sin(a)
        bot.append(b.verts.new((px, py, z0)))
        top.append(b.verts.new((px, py, z1)))
    for i in range(seg):
        j = (i + 1) % seg
        b.faces.new((bot[i], bot[j], top[j], top[i]))
    for i in range(1, seg - 1):
        b.faces.new((top[0], top[i], top[i + 1]))
        b.faces.new((bot[0], bot[i + 1], bot[i]))
    b.to_mesh(me)
    b.free()
    ob = bpy.data.objects.new(name, me)
    C_LC.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def p3_lamp_mat():
    mat = p3_mat("HubLamp", (1.0, 0.95, 0.85, 1.0), 0.4)
    pb = mat.node_tree.nodes.get("Principled BSDF")
    if pb is not None:
        if "Emission Color" in pb.inputs:
            pb.inputs["Emission Color"].default_value = (1.0, 0.93, 0.80, 1.0)
        if "Emission Strength" in pb.inputs:
            pb.inputs["Emission Strength"].default_value = 14.0
    return mat

def p3_in_void(x, y, pad=0.10):
    for (x0, y0, x1, y1) in P3_VOID_RECTS:
        if x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad:
            return True
    return False

def p3_discs():
    """Grid x 0.6..6.6 /1.5, y 0.6..12.6 /1.5; interior x[0.2,7.25] y[0.2,13.4];
    void-padded skip; garage zone y<9.1 band 2.690-2.696, GF band 2.672-2.678, UF 5.692-5.698."""
    mat = p3_lamp_mat()
    n_g = n_gr = n_u = 0
    xs = [0.6 + 1.5 * i for i in range(5)]
    ys = [0.6 + 1.5 * i for i in range(9)]
    for x in xs:
        for y in ys:
            if not (0.20 <= x <= 7.25 and 0.20 <= y <= 13.40):
                continue
            if p3_in_void(x, y):
                continue
            if y < 9.10:
                p3_cyl("HUB_LIGHT_DISC_GR_%02d" % (n_gr + 1), x, y, 2.690, 2.696, 0.075, mat)
                n_gr += 1
            else:
                p3_cyl("HUB_LIGHT_DISC_G_%02d" % (n_g + 1), x, y, 2.672, 2.678, 0.075, mat)
                n_g += 1
    for x in xs:
        for y in ys:
            if not (0.20 <= x <= 7.25 and 0.20 <= y <= 13.40):
                continue
            if p3_in_void(x, y):
                continue
            p3_cyl("HUB_LIGHT_DISC_U_%02d" % (n_u + 1), x, y, 5.692, 5.698, 0.075, mat)
            n_u += 1
    p3log("P3DIAG", "discs GF=%d GR=%d UF=%d" % (n_g, n_gr, n_u))

def p3_diag():
    try:
        items = p3_room_items()
        p3log("P3DIAG", "R items=%d" % len(items))
        if items:
            p3log("P3DIAG", "R[0]=" + json.dumps(items[0], default=str))
        p3log("P3DIAG", "ST=" + json.dumps(ST, default=str))
        p3log("P3DIAG", "ST_TOPS=" + json.dumps([round(t, 4) for t in ST_TOPS]))
        p3log("P3DIAG", "DOORS n=%d s=%s" % (len(DOORS), json.dumps(DOORS[:2], default=str)))
        p3log("P3DIAG", "WINDOWS n=%d s=%s" % (len(WINDOWS), json.dumps(WINDOWS[:2], default=str)))
        p3log("P3DIAG", "objs=%d" % len(bpy.data.objects))
    except Exception as e:
        p3log("P3DIAG", "diag failed %r" % (e,))

def p3_backdrop():
    """Context backdrop for the off-site-plane street camera. R20: shrunken from
    120x140 m to hero footprint + ~2 m — the old plane spilled far outside the
    172x76 plot and read as 'model overhanging out of bounds' in the viewer.
    Top z=-0.26 stays under site terrain top (no z-fight)."""
    box("HUB_BG_CONTEXT_GROUND", -2.0, -2.0, -0.36, 10.0, 16.0, -0.26,
        p3_mat("ContextGround", (0.33, 0.40, 0.28, 1.0), 0.95), C_HERO)
    p3log("P3DIAG", "backdrop created (site top -0.25, bg top -0.26)")
# =====================================================================
# CHUNK C: cameras + pass visibility + plan labels (round-13 coords)
# =====================================================================
import math as _m

P3_CAMS = {}
P3_HIDE_G = ("ROOF", "CEIL", "SLAB_MID", "_U", "UPPER", "LMP")
P3_HIDE_U = ("ROOF", "CEIL", "LMP")

def p3_mkcams():
    """7 cameras. Plan cams rolled 90 deg: long axis (Y, 17.6 m) -> screen
    horizontal, street edge screen-left. North = street side (-Y)."""
    defs = [
        ("HUB_CAM_PLAN_G", (4.75, 9.2, 20.0), (4.75, 9.2, 0.0), 35.0, 0.0, 20.5),
        ("HUB_CAM_PLAN_U", (4.75, 9.2, 20.0), (4.75, 9.2, 0.0), 35.0, 0.0, 20.5),
        ("HUB_CAM_NORTH_STREET", (9.5, -19.0, 1.7), (2.0, 7.0, 1.5), 40.0, 2.0, None),
        ("HUB_CAM_SOUTH_PATIO", (13.5, 26.0, 1.6), (4.5, 12.0, 1.4), 35.0, 0.0, None),
        ("HUB_CAM_INTERIOR_LIVING", (5.40, 13.20, 1.50), (2.60, 10.00, 1.05), 24.0, 0.0, None),
        # R18: NW corner high, SE-down across the bay: south bench + sectional
        # opening, both cars front-side, east cabinets at right.
        ("HUB_CAM_GARAGE_INTEGRATION", (0.55, 9.10, 2.10), (5.80, 2.60, 0.80), 22.0, 0.0, None),
        ("HUB_CAM_DOLLHOUSE", (-7.0, -20.0, 21.0), (4.5, 8.8, 1.3), 60.0, 0.0, None),
    ]
    for (nm, loc, tgt, lens, tilt, ortho) in defs:
        p3_make_cam(nm, loc, tgt, lens=lens, tilt=tilt, ortho=ortho)
        P3_TGT[nm] = tgt
        P3_CAMS[nm] = (loc, tgt, lens)
    for nm in ("HUB_CAM_PLAN_G", "HUB_CAM_PLAN_U"):
        bpy.data.objects[nm].rotation_euler = (0.0, 0.0, _m.radians(90.0))
    p3log("P3DIAG", "cams=%d" % len(P3_CAMS))

def p3_hide_tokens(tokens):
    n = 0
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        nm = ob.name.upper()
        if any(t in nm for t in tokens):
            ob.hide_render = True
            n += 1
    return n

def p3_show_all():
    for ob in bpy.data.objects:
        if ob.name.startswith(("HUB_LMP_", "HUB_LIGHT_DISC")):
            continue
        ob.hide_render = False

def p3_set_pass(pass_id):
    """pass_id: 'G' | 'U' | 'FULL'. Returns hidden-object count.
    G adds the locked z-rule (bbox zmin >= 2.70 hidden) on top of tokens.
    Plan labels (FONT) visible only on their floor's plan pass."""
    p3_show_all()
    n = 0
    if pass_id == 'G':
        n += p3_hide_tokens(P3_HIDE_G)
        for ob in bpy.data.objects:
            if ob.type != 'MESH' or ob.hide_render:
                continue
            zs = [(ob.matrix_world @ Vector(c)).z for c in ob.bound_box]
            if min(zs) >= 2.70:
                ob.hide_render = True
                n += 1
    elif pass_id == 'U':
        n += p3_hide_tokens(P3_HIDE_U)
    elif pass_id == 'GARAGE':
        n += p3_hide_tokens(("GARAGE_DOOR_PANEL", "GARAGE_DOOR_ACCENT"))
    for ob in bpy.data.objects:
        if ob.type == 'FONT':
            nm = ob.name.upper()
            show = (pass_id == 'G' and "_G_" in nm) or (pass_id == 'U' and "_U_" in nm)
            ob.hide_render = not show
    return n

def p3_label_mat():
    mat = p3_mat("PlanLabel", (0.03, 0.03, 0.03, 1.0), 0.9)
    return mat

def p3_make_labels():
    """Room name + W x D dims (0.1 m) as flat text, rolled to match plan cams.
    Hidden except on the matching plan pass (t17 directive)."""
    mat = p3_label_mat()
    n = 0
    for k, r in R.items():
        if r["cat"] == "outdoor":
            continue
        if k in ("hall_ns", "hall_w"):
            continue
        cx = (r["x0"] + r["x1"]) / 2.0
        cy = (r["y0"] + r["y1"]) / 2.0
        z = 2.50 if r["floor"] == 1 else 5.50
        fl = "G" if r["floor"] == 1 else "U"
        _dw = ("%.2f" % (r["x1"] - r["x0"])).rstrip("0").rstrip(".")
        _dh = ("%.2f" % (r["y1"] - r["y0"])).rstrip("0").rstrip(".")
        body = "%s\n%s x %s" % (r["name"], _dw, _dh)
        cu = bpy.data.curves.new("HUB_LABEL_%s_%s" % (fl, k.upper()), 'FONT')
        cu.body = body
        _L = max(len(_s) for _s in body.split("\n"))
        cu.size = max(0.10, min(0.28,
                     0.9 * (r["y1"] - r["y0"]) / (0.62 * _L),
                     0.9 * (r["x1"] - r["x0"]) / 2.6))
        cu.align_x = 'CENTER'
        cu.align_y = 'CENTER'
        ob = bpy.data.objects.new(cu.name, cu)
        ob.data.materials.append(mat)
        ob.location = (cx, cy, z)
        ob.rotation_euler = (0.0, 0.0, _m.radians(90.0))
        C_BLUE.objects.link(ob)
        ob.hide_render = True
        try:
            ob.visible_shadow = False
        except Exception:
            pass
        n += 1
    p3log("P3DIAG", "labels=%d" % n)
# =====================================================================
# CHUNK D: self-QA + room-schedule JSON writer (round-13 expectations)
# =====================================================================
import math as _m

P3_EXP = dict(net1=34.87, net2=93.865, net=128.735, garage=67.795)

P3_DEVS = [
    "D1 stair rise sum 15x200=3000mm exact (locked; 0.50 S approach for step-on)",
    "D2 garage-to-corridor side door omitted (entry via corridor walk)",
    "D3 dollhouse single unit vs 2-3 unit row spec",
    "D7 north-street camera off site plane; backdrop plane added",
    "D8 warm bounce card omitted (structure-only pass)",
    "D9 kitchen island = layout data only; fixtures/staging = decorator pass",
    "D10 p2b excluded from build (structure-only scope)",
    "D12 site plane resized for 8.8x17.6 plot; street at -Y",
    "D13 plan cams rolled 90 deg (long axis horizontal); plan north = street side",
    "D14 stair in full-height void - old 2.172 m headroom note superseded",
    "D15 hu_b_south_patio.png filename kept; shot = south facade + backyard (no patio in round-13 program)",
    "D16 stair run+void shifted 0.50 toward garage wall (user ruling); west arm trimmed y9.60->9.10; UF net 96.520->95.920; kitchen counter run moved to Y910 garage wall x[1.20,4.30], door beside it",
    "D17 hall bar narrowed 2.2->1.5 (Y940 wall; master/WIC gain 0.7 depth; net unchanged); stem mouth x[3.40,4.50] full-height AIR (lintel band read as tiny wall in plan; user ruling - delete, no widen)",
    "D18 SUPERSEDED by D19: user convention = usable interior IS the room module/tile dims (walls shown as lines in blueprint, thickness in legend only); hall 1.5 = tile 1.50 => Y940 wall as D17; hinge face sign fixed (c + sgn*t/2)",
    "D20 user: stated dims are USABLE clear space and walls must NOT eat them - full re-layout: room rects = usable, partitions 0.10 fully outside both rooms, exterior 0.20 outside perimeter, east face stepped (garage 7.65-7.85 / house 7.85-8.05 / UF 7.95-8.15), plot enlarged 8.8x17.6 -> 9.50x18.40; NET1 35.35 NET2 103.24",
    "D24 user: storage door normal swing; storage shrunk y1 4.80->4.10, closet4 (bed2) y[4.20,4.80] via Y480 slide; NET2 93.865",
    "D23 user: storage opens to hall stem not bed2 (X490); closet3 horizontal strip above office (y[4.90,6.10]) not vertical; wic door to master not hall (X260); NET2 94.13",
    "D21 user: east face straight - all east walls one line x[7.65,7.85]; corridor x[7.85,9.20]; plot 9.20 x 18.40; stair wall removed (stair open to great room); hall west arm x[0.20,1.30] butts void-east wall; east col 2.65 / master 3.85 / great 4.10; NET1 34.87 NET2 94.14",
]

def p3_room_areas(items):
    rooms = []
    for it in items:
        netv = it.get("net")
        counts = bool(netv) if isinstance(netv, bool) else None
        num = float(netv) if isinstance(netv, (int, float)) and not isinstance(netv, bool) else None
        try:
            rect = round((float(it["x1"]) - float(it["x0"])) *
                         (float(it["y1"]) - float(it["y0"])), 2)
        except Exception:
            rect = None
        rooms.append(dict(floor=str(it.get("floor", "")), name=str(it.get("name", "")),
                          rect_m=[round(float(it.get("x0", 0.0)), 2), round(float(it.get("y0", 0.0)), 2),
                                  round(float(it.get("x1", 0.0)), 2), round(float(it.get("y1", 0.0)), 2)],
                          material=str(it.get("mat", "")), category=str(it.get("cat", "")),
                          counts_net=counts, net_m2=(num if num is not None else rect)))
    return rooms

def p3_floor_kind(fl):
    f = str(fl).lower()
    if f.startswith("g") or "ground" in f or f.strip() in ("0", "1"):
        return "gf"
    if f.startswith("u") or "upper" in f or f.strip() == "2":
        return "uf"
    return "?"

def _p3_clip_area(r, v):
    x0 = max(float(r["rect_m"][0]), v[0]); x1 = min(float(r["rect_m"][2]), v[2])
    y0 = max(float(r["rect_m"][1]), v[1]); y1 = min(float(r["rect_m"][3]), v[3])
    return max(0.0, x1 - x0) * max(0.0, y1 - y0)

def p3_sums(rooms):
    """Round-13 checker rule: net = room tile rects; slab-void overlap
    subtracted on UF only (none overlap here); garage rooms by name/cat
    (net False); corridor/yard tracked separately, never in net."""
    voids = [STAIR_OPEN]
    s = dict(net1=0.0, net2=0.0, garage=0.0, corridor=0.0, yard=0.0,
             unk=0, void_sub=0.0)
    for r in rooms:
        if "garage" in r["name"].lower() or r["category"] == "garage":
            s["garage"] += r["net_m2"] or 0.0
            continue
        if not r["counts_net"]:
            if r["category"] == "outdoor":
                if "corridor" in r["name"].lower():
                    s["corridor"] += r["net_m2"] or 0.0
                elif "backyard" in r["name"].lower():
                    s["yard"] += r["net_m2"] or 0.0
            continue
        a = r["net_m2"]
        if a is None:
            s["unk"] += 1
            continue
        k = p3_floor_kind(r["floor"])
        if k == "uf":
            for v in voids:
                ov = _p3_clip_area(r, v)
                if ov > 0.0:
                    a -= ov
                    s["void_sub"] += ov
        if k == "gf":
            s["net1"] += a
        elif k == "uf":
            s["net2"] += a
        else:
            s["unk"] += 1
    s["net"] = s["net1"] + s["net2"]
    return s

def p3_qa(rooms, s):
    warns = []
    for k in ("net1", "net2", "net", "garage"):
        if abs(s[k] - P3_EXP[k]) > 0.35:
            warns.append("%s got %.2f exp %.2f" % (k, s[k], P3_EXP[k]))
    if s["unk"]:
        warns.append("unclassified rooms=%d" % s["unk"])
    nan_n = deg_n = 0
    n_mesh = 0
    for ob in bpy.data.objects:
        if any(c != c for c in ob.location):
            nan_n += 1
        if ob.type == 'MESH':
            n_mesh += 1
            d = ob.dimensions
            if d.x <= 1e-6 or d.y <= 1e-6 or d.z <= 1e-6:
                deg_n += 1
    if nan_n:
        warns.append("NaN loc objs=%d" % nan_n)
    if deg_n:
        warns.append("degenerate meshes=%d" % deg_n)
    st_sum = sum(ST_RISER_MS)
    if abs(st_sum - 3000) > 0.5:
        warns.append("stair sum %d != 3000" % st_sum)
    names = [ob.name for ob in bpy.data.objects]
    for tok in ("HUB_SITE_CORRIDOR", "HUB_SITE_YARD", "HUB_FIX_STAIR"):
        if not any(tok in n for n in names):
            warns.append("missing " + tok)
    p3log("P3QA", "meshes=%d objs=%d nan=%d deg=%d" % (n_mesh, len(names), nan_n, deg_n))
    p3log("P3QA", "sums net1=%.2f net2=%.2f net=%.2f garage=%.2f corridor=%.2f yard=%.2f void_sub=%.2f"
          % (s["net1"], s["net2"], s["net"], s["garage"], s["corridor"], s["yard"], s["void_sub"]))
    p3log("P3QA", "stair risers=%d treads=%d sum=%d tops_last=%s"
          % (ST.get("risers", -1), ST.get("treads", -1), st_sum,
             round(ST_TOPS[-1], 3) if ST_TOPS else "none"))
    p3log("P3QA", "done warns=%d %s" % (len(warns), "; ".join(warns)))
    return warns

def p3_write_schedule(s, rooms):
    gar = s["garage"] if s["garage"] > 1.0 else P3_EXP["garage"]
    sched = dict(
        project="hero_b", unit="m", generated=time.strftime("%Y-%m-%d %H:%M:%S"),
        origin_note="origin (0,0,0) = plot SW corner at GF FFL z=0; +X east, +Y rear (street at Y=0), +Z up",
        totals=dict(net_m2=round(s["net"], 2), net_reported_m2=round(s["net"], 1),
                    net_gf_m2=round(s["net1"], 2), net_uf_m2=round(s["net2"], 2),
                    gross_m2=226.08, garage_m2=round(gar, 2),
                    corridor_m2=round(s["corridor"], 2), backyard_m2=round(s["yard"], 2)),
        definitions=dict(
            net="sum of room USABLE rects (stair counted); slab-void overlap UF-only (none); garage/corridor/backyard excluded",
            gross="built plate 7.85 x 14.40 = 113.04 m2 x 2 floors = 226.08 m2; garage inside GF plate",
            plot="9.20 x 18.40 = 169.28 m2; building 113.04 (66.8% cover); corridor 19.44 + backyard 36.80 = 56.24 outdoor",
            corridor="X[7.85,9.20] Y[0,14.40] paver = 19.44 m2 (building-wall run only)",
            backyard="X[0,9.20] Y[14.40,18.40] grass = 36.80 m2 (full plot width)"),
        wall_thickness_m=dict(exterior=0.20, partition=0.10),
        rooms=rooms,
        door_schedule=DOORS, window_schedule=WINDOWS,
        stair=dict(risers=ST.get("risers"), treads=ST.get("treads"),
                   riser_heights_mm=ST_RISER_MS,
                   total_rise_mm=sum(ST_RISER_MS),
                   tread_tops_m=[round(t, 3) for t in ST_TOPS],
                   rect_m=[ST.get("x0"), ST.get("y0"), ST.get("x1"), ST.get("y1")],
                   headroom_note="full-run stair void (0.20,9.40,1.20,12.90) = double/triple height; no headroom constraint"),
        solver_final_dims=dict(plot=[9.20, 18.40], built_band=7.85, corridor=1.35,
                               garage=[7.45, 9.10], house=[7.85, 5.00],
                               gf_clear=[0.0, 2.70], slab_mid=[2.70, 2.98], uf_clear=[3.00, 5.70],
                               roof=[5.70, 5.90], parapet_top=6.65, eave=0.40,
                               voids=dict(stair_open=[0.20, 9.40, 1.20, 12.90])),
        deviations=P3_DEVS)
    with open(P3_SCHED, "w", encoding="utf-8") as f:
        json.dump(sched, f, indent=1, default=str)
    p3log("P3QA", "schedule written rooms=%d totals=%s" % (len(rooms), sched["totals"]))
# =====================================================================
# CHUNK E: SVG plan-sheet writer (north-up = street side up)
# =====================================================================

P3_SVG_S = 40.0
P3_SVG_XMIN, P3_SVG_XMAX = -1.6, 11.0
P3_SVG_YMIN, P3_SVG_YMAX = -2.6, 20.6

def p3_write_svg(floor, path, title):
    S = P3_SVG_S
    def X(wx): return round((wx - P3_SVG_XMIN) * S, 1)
    def Y(wy): return round((wy - P3_SVG_YMIN) * S, 1)   # wy=0 (street) at top
    W = round((P3_SVG_XMAX - P3_SVG_XMIN) * S)
    H = round((P3_SVG_YMAX - P3_SVG_YMIN) * S)
    o = []
    o.append('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial, Helvetica, sans-serif">' % (W, H, W, H))
    o.append('<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H))
    # plot outline 9.2 x 18.4 + built plate outline 7.85 x 14.4
    o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#777" stroke-width="2" stroke-dasharray="8,5"/>'
             % (X(0.0), Y(0.0), round(9.2 * S, 1), round(18.4 * S, 1)))
    o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#1a1a1a" stroke-width="5"/>'
             % (X(0.0), Y(0.0), round(7.85 * S, 1), round(14.4 * S, 1)))
    fills = {"bed": "#fbe9e7", "bath": "#e3f2fd", "circ": "#f5f0e6",
             "living": "#fdf6e3", "closet": "#f3e5f5", "stair": "#efebe7",
             "garage": "#eceff1", "utility": "#e0f2f1", "office": "#e8eaf6",
             "outdoor": "#e8f5e9"}
    for k in sorted(R, key=lambda z: (-R[z]["y1"], z)):
        r = R[k]
        if r["floor"] != floor:
            continue
        if k in ("hall_ns", "hall_w"):
            continue
        x0, y0, x1, y1 = r["x0"], r["y0"], r["x1"], r["y1"]
        o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="#666" stroke-width="1.5"/>'
                 % (X(x0), Y(y1), round((x1 - x0) * S, 1), round((y1 - y0) * S, 1),
                    fills.get(r["cat"], "#f7f3ec")))
        cx, cy = X((x0 + x1) / 2.0), Y((y0 + y1) / 2.0)
        o.append('<text x="%s" y="%s" font-size="12" text-anchor="middle" fill="#222">%s</text>'
                 % (cx, cy - 4, r["name"]))
        o.append('<text x="%s" y="%s" font-size="10" text-anchor="middle" fill="#555">%.2f m2</text>'
                 % (cx, cy + 11, (x1 - x0) * (y1 - y0)))
    if floor == 1:
        # stair treads (14 x 0.25, bottom y=13.10, climb -Y) + UP arrow
        for i in range(1, 15):
            yy = Y(12.90 - 0.25 * i)
            o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#8d6e63" stroke-width="1"/>'
                     % (X(0.20), yy, X(1.20), yy))
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#33691e" stroke-width="2.5"/>'
                 % (X(0.70), Y(12.75), X(0.70), Y(9.75)))
        o.append('<polygon points="%s,%s %s,%s %s,%s" fill="#33691e"/>'
                 % (X(0.70), Y(9.55), X(0.58), Y(9.85), X(0.82), Y(9.85)))
        o.append('<text x="%s" y="%s" font-size="10" fill="#33691e">UP</text>' % (X(1.32), Y(11.4)))
        # garage sectional door on street wall y=0 x[0.70,6.90] (R17)
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#37474f" stroke-width="6"/>'
                 % (X(0.70), Y(0.10), X(6.90), Y(0.10)))
        o.append('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#37474f">GARAGE DOOR (sectional)</text>'
                 % (X(3.80), Y(-0.45)))
        # door gaps on built-plate outline: entry E, slider S, laundry S
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#ffffff" stroke-width="8"/>'
                 % (X(7.65), Y(11.40), X(7.65), Y(12.30)))
        o.append('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#222">ENTRY</text>'
                 % (X(8.90), Y(11.90)))
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#ffffff" stroke-width="8"/>'
                 % (X(2.00), Y(14.30), X(3.80), Y(14.30)))
        o.append('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#222">SLIDER</text>'
                 % (X(2.90), Y(14.85)))
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#ffffff" stroke-width="8"/>'
                 % (X(5.90), Y(14.30), X(6.80), Y(14.30)))
        o.append('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#222">YARD DOOR</text>'
                 % (X(6.35), Y(14.85)))
    else:
        # slab void on UF: full-run stair opening (dashed)
        vx0, vy0, vx1, vy1 = STAIR_OPEN
        o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#b71c1c" stroke-width="2" stroke-dasharray="7,4"/>'
                 % (X(vx0), Y(vy1), round((vx1 - vx0) * S, 1), round((vy1 - vy0) * S, 1)))
        o.append('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#b71c1c">STAIR OPEN (full run)</text>'
                 % (X((vx0 + vx1) / 2.0), Y((vy0 + vy1) / 2.0)))
    # north arrow (points up = street side), east margin
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="2.5"/>'
             % (X(9.6), Y(1.4), X(9.6), Y(0.7)))
    o.append('<polygon points="%s,%s %s,%s %s,%s" fill="#111"/>'
             % (X(9.6), Y(0.45), X(9.43), Y(0.85), X(9.77), Y(0.85)))
    o.append('<text x="%s" y="%s" font-size="13" text-anchor="middle" font-weight="bold" fill="#111">N</text>'
             % (X(9.6), Y(1.85)))
    # scale bar (bottom-left): 0..2 m
    sy = Y(19.9)
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="3"/>'
             % (X(-1.0), sy, X(1.0), sy))
    for m in (0, 1, 2):
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#111" stroke-width="2"/>'
                 % (X(-1.0 + m), sy - 5, X(-1.0 + m), sy + 5))
        o.append('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#111">%d</text>'
                 % (X(-1.0 + m), sy + 15, m))
    o.append('<text x="%s" y="%s" font-size="9" fill="#111">m</text>' % (X(1.15), sy + 3))
    # title block (bottom)
    o.append('<text x="%s" y="%s" font-size="14" text-anchor="middle" font-weight="bold" fill="#111">%s</text>'
             % (X(4.75), Y(20.15), title))
    o.append('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#444">HERO B - net 128.7 m2 (GF 34.87 + UF 93.87) - plot 9.2 x 18.4 - north up (street side) - %s</text>'
             % (X(4.75), Y(20.42), time.strftime("%Y-%m-%d %H:%M")))
    o.append('</svg>')
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    p3log("P3SVG", "wrote %s floor=%d bytes=%d" % (path, floor, os.path.getsize(path)))
# =====================================================================
# CHUNK F+G: render pipeline + dollhouse cut + main. NO re-save after cut.
# =====================================================================
from mathutils import Vector as _V

def p3_try_set(obj, attr, val):
    try:
        setattr(obj, attr, val)
        return True
    except Exception:
        return False

def p3_gpu_setup():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    p3_try_set(scene.cycles, "use_adaptive_sampling", True)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    dev_type = "NONE"
    for t in ("OPTIX", "CUDA"):
        if p3_try_set(prefs, "compute_device_type", t):
            dev_type = t
            break
    gpu_found = False
    if dev_type != "NONE":
        try:
            prefs.refresh_devices()
            for d in prefs.devices:
                d.use = (d.type == dev_type)
                gpu_found = gpu_found or d.use
        except Exception as e:
            p3log("P3RENDER", "gpu enumerate failed %r" % (e,))
        p3_try_set(scene.cycles, "device", "GPU" if gpu_found else "CPU")
    p3_try_set(scene.cycles, "sample_clamp_indirect", 10.0)
    p3_try_set(scene.cycles, "use_denoising", True)
    p3_try_set(scene.cycles, "denoiser", "OPENIMAGEDENOISE")
    p3_try_set(scene.cycles, "denoising_use_gpu", gpu_found)
    p3_try_set(scene.cycles, "denoising_quality", "HIGH")
    p3_try_set(scene.view_settings, "view_transform", "AgX")
    p3_try_set(scene.view_settings, "look", "AgX - Medium High Contrast")
    p3_try_set(scene.view_settings, "exposure", 0.0)
    p3_try_set(scene.view_settings, "gamma", 1.0)
    r = scene.render
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    p3_try_set(r.image_settings, "color_depth", "16")
    r.film_transparent = False
    if gpu_found:
        scene.cycles.samples = 48
        r.resolution_x, r.resolution_y = 2560, 1440
    else:
        scene.cycles.samples = 32
        r.resolution_x, r.resolution_y = 1280, 720
    p3log("P3RENDER", "engine=%s dev_type=%s gpu=%s samples=%d res=%dx%d clamp_ind=10 oidn=1 agx exp=0"
          % (scene.render.engine, dev_type, gpu_found, scene.cycles.samples,
             r.resolution_x, r.resolution_y))
    return gpu_found

def p3_render(cam_name, out_path, tag):
    scene = bpy.context.scene
    scene.camera = bpy.data.objects[cam_name]
    scene.render.filepath = out_path
    # R16: per-pass exposure (interiors were murky under flat AgX)
    p3_try_set(scene.view_settings, "exposure",
               0.7 if cam_name == "HUB_CAM_INTERIOR_LIVING"
               else 0.6 if cam_name == "HUB_CAM_GARAGE_INTEGRATION"
               else 0.0)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    ok = os.path.exists(out_path)
    p3log("P3RENDER", "%s %s %.1fs exists=%s size=%s"
          % (tag, out_path, time.time() - t0, ok,
             os.path.getsize(out_path) if ok else 0))
    return ok

DOLL_CUT_Z = 1.30
DOLL_HIDE_Z = 1.295
DOLL_EXEMPT = ("SLAB", "ROOF", "CEIL", "FLOOR", "DECK", "PATIO",
               "TERRACE", "SITE", "GROUND", "LIGHT", "CAM", "BG_", "TREE")

P3_PASSES = [
    ("G", "HUB_CAM_PLAN_G", "hu_b_plan_ground.png"),
    ("U", "HUB_CAM_PLAN_U", "hu_b_plan_upper.png"),
    ("FULL", "HUB_CAM_NORTH_STREET", "hu_b_north_street.png"),
    ("FULL", "HUB_CAM_SOUTH_PATIO", "hu_b_south_patio.png"),
    ("FULL", "HUB_CAM_INTERIOR_LIVING", "hu_b_interior_living.png"),
    ("GARAGE", "HUB_CAM_GARAGE_INTEGRATION", "hu_b_garage_integration.png"),
]

def _safe(tag, fn):
    try:
        return fn()
    except Exception as e:
        p3log("P3QA", "STAGE %s FAILED %r" % (tag, e))
        return None

def p3_dollhouse(cam_name, out_path):
    """Sun x0.75 + sky x1.6, hide above cut, boolean-cut straddlers at
    z=1.30, ipe cut faces, render, restore. Tree stays whole (locked fix)."""
    sun_e0 = bg0 = None
    bg_node = None
    if SUN is not None:
        try:
            sun_e0 = SUN.data.energy
            SUN.data.energy = sun_e0 * 0.95
        except Exception:
            sun_e0 = None
    if WORLD is not None and WORLD.node_tree:
        for n in WORLD.node_tree.nodes:
            if n.type == 'BACKGROUND':
                bg_node = n
                bg0 = n.inputs['Strength'].default_value
                n.inputs['Strength'].default_value = bg0 * 1.1
                break
    try:
        p3_set_pass("FULL")
        p3_sun_for(cam_name)
        p3_fill(cam_name)
        hidden = 0
        for ob in bpy.data.objects:
            if ob.type != 'MESH':
                continue
            nm = ob.name.upper()
            if "TREE" in nm:
                continue
            hit = any(t in nm for t in ("LIGHT", "CAM", "BG_"))
            if not hit:
                zs = [(ob.matrix_world @ _V(c)).z for c in ob.bound_box]
                hit = min(zs) >= DOLL_HIDE_Z
            if hit and not ob.hide_render:
                ob.hide_render = True
                hidden += 1
        cutter = box("HUB_DOLL_CUTTER", -2.0, -2.5, DOLL_CUT_Z,
                     10.8, 19.6, 8.0, p3_doll_ipe())
        ipe = p3_doll_ipe()
        cut_n = 0
        for ob in list(bpy.data.objects):
            if ob.type != 'MESH' or ob.hide_render:
                continue
            nm = ob.name.upper()
            if any(t in nm for t in DOLL_EXEMPT):
                continue
            zs = [(ob.matrix_world @ _V(c)).z for c in ob.bound_box]
            if not (min(zs) < DOLL_CUT_Z < max(zs)):
                continue
            while ob.modifiers:
                try:
                    bpy.context.view_layer.objects.active = ob
                    bpy.ops.object.modifier_apply(modifier=ob.modifiers[0].name)
                except Exception:
                    break
            md = ob.modifiers.new("DollCut", 'BOOLEAN')
            md.operation = 'DIFFERENCE'
            md.object = cutter
            applied = False
            try:
                bpy.context.view_layer.objects.active = ob
                ob.select_set(True)
                bpy.ops.object.modifier_apply(modifier=md.name)
                ob.select_set(False)
                applied = True
            except Exception as e:
                p3log("P3DOLL", "apply fail %s %r" % (ob.name, e))
            if not applied:
                try:
                    bpy.context.view_layer.update()
                    dg = bpy.context.evaluated_depsgraph_get()
                    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
                    old = ob.data
                    ob.data = me2
                    for m0 in list(ob.modifiers):
                        ob.modifiers.remove(m0)
                    if old.users == 0:
                        bpy.data.meshes.remove(old)
                    applied = True
                except Exception as e:
                    p3log("P3DOLL", "bake fail %s %r" % (ob.name, e))
            if not applied:
                continue
            me = ob.data
            idx = None
            for i, m in enumerate(me.materials):
                if m is not None and m.name == ipe.name:
                    idx = i
                    break
            if idx is None:
                me.materials.append(ipe)
                idx = len(me.materials) - 1
            mw = ob.matrix_world
            n3 = mw.to_3x3()
            nf = 0
            for poly in me.polygons:
                if (n3 @ poly.normal).z > 0.5 and abs((mw @ poly.center).z - DOLL_CUT_Z) < 0.01:
                    poly.material_index = idx
                    nf += 1
            cut_n += 1
            p3log("P3DOLL", "cut %s ipe_faces=%d" % (ob.name, nf))
        cutter.hide_render = True
        try:
            bpy.data.objects.remove(cutter, do_unlink=True)
        except Exception:
            pass
        p3log("P3DOLL", "hidden=%d cut=%d" % (hidden, cut_n))
        p3_render(cam_name, out_path, "dollhouse")
    finally:
        if SUN is not None and sun_e0 is not None:
            SUN.data.energy = sun_e0
        if bg_node is not None and bg0 is not None:
            bg_node.inputs['Strength'].default_value = bg0
        p3log("P3DOLL", "lighting restored")

def p3_main():
    p3log("P3QA", "=== p3 main start ===")
    _safe("bind", p3_bind)
    _safe("cams", p3_mkcams)
    _safe("labels", p3_make_labels)
    _safe("backdrop", p3_backdrop)
    _safe("rig", p3_bind_rig)
    _safe("discs", p3_discs)
    for _ob in bpy.data.objects:
        if _ob.name.startswith("HUB_LIGHT_DISC"):
            _ob.hide_render = True
        elif _ob.name.startswith("HUB_LMP_"):
            _ob.hide_render = True
    _safe("diag", p3_diag)
    rooms = _safe("room_items", p3_room_items)
    s = None
    if rooms:
        try:
            rooms = p3_room_areas(rooms)
            s = p3_sums(rooms)
            p3_qa(rooms, s)
        except Exception as e:
            p3log("P3QA", "QA FAILED %r" % (e,))
    if rooms and s is not None:
        _safe("schedule", lambda: p3_write_schedule(s, rooms))
    _safe("svg_g", lambda: p3_write_svg(1, P3_SVG_G, "HERO B - GROUND FLOOR PLAN"))
    _safe("svg_u", lambda: p3_write_svg(2, P3_SVG_U, "HERO B - UPPER FLOOR PLAN"))
    _safe("save", lambda: bpy.ops.wm.save_as_mainfile(filepath=P3_BLEND))
    p3log("P3QA", "blend saved exists=%s" % os.path.exists(P3_BLEND))
    _safe("gpu", p3_gpu_setup)
    for (pid, cam, fn) in P3_PASSES:
        try:
            n = p3_set_pass(pid)
            p3_sun_for(cam)
            p3_fill(cam)
            p3_render(cam, os.path.join(P3_PREVIEW, fn), fn[:-4])
            p3log("P3DIAG", "pass %s cam=%s hidden=%d" % (pid, cam, n))
        except Exception as e:
            p3log("P3RENDER", "pass %s FAILED %r" % (pid, e))
    _safe("dollhouse", lambda: p3_dollhouse(
        "HUB_CAM_DOLLHOUSE", os.path.join(P3_PREVIEW, "hu_b_dollhouse.png")))
    p3log("P3QA", "=== p3 main done ===")

p3_main()
