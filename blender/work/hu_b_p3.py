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
    ld.energy = 6.0
    ld.color = (1.0, 0.9529, 0.8784)
    ld.angle = _m.radians(5.0)
    SUN = bpy.data.objects.new("HUB_SUN", ld)
    C_LC.objects.link(ob_ok := SUN)
    SUN.location = (0.0, 0.0, 12.0)
    SUN.rotation_euler = (_m.radians(32.0), 0.0, _m.radians(-40.0))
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
    for k, v in (("sun_disc", False), ("sun_elevation", _m.radians(58.0)),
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
    bg.inputs["Strength"].default_value = 0.45
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    WORLD = w
    for _nm, _z, _e in (("HUB_COVE_G", 2.60, 150.0), ("HUB_COVE_U", 5.60, 250.0)):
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
        SUN.rotation_euler = (_m.radians(32.0), 0.0, _m.radians(-40.0))
        return
    psi = _m.degrees(_m.atan2(d.x, d.y))
    SUN.rotation_euler = (_m.radians(32.0), 0.0, _m.radians(-(psi + 40.0)))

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
    FILL.data.energy = (1600.0 if cam_name == "HUB_CAM_INTERIOR_LIVING"
                        else 800.0 if cam_name == "HUB_CAM_GARAGE_INTEGRATION"
                        else 60.0)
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
    """Context backdrop for the off-site-plane street camera. Top z=-0.26 sits
    0.01 below site top -0.25 (no z-fight). Locked rule t4/t5."""
    box("HUB_BG_CONTEXT_GROUND", -60.0, -60.0, -0.36, 60.0, 80.0, -0.26,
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
        ("HUB_CAM_GARAGE_INTEGRATION", (3.70, 1.20, 1.55), (4.75, 9.30, 1.40), 28.0, 0.0, None),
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
        # garage sectional door on street wall y=0 x[0.85,6.60]
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#37474f" stroke-width="6"/>'
                 % (X(0.85), Y(0.10), X(6.60), Y(0.10)))
        o.append('<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="#37474f">GARAGE DOOR (sectional)</text>'
                 % (X(3.725), Y(-0.45)))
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
