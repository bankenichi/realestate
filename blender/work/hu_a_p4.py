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
    o.append('<text x="%d" y="76" font-size="16" fill="#555">NET %s m2 interior / TERRACE %s m2 / SHELL + OPENINGS + FIXED BUILT-INS ONLY</text>' % (px(0), _net_rep, _terr_rep))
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
