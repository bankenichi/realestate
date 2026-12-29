# -*- coding: utf-8 -*-
"""Site B Variant ("Variant B" landscape treatment) — headless site builder.

Third site master: `blender/master_opt_B_variant.blend`. Option B 40-unit
townhouse site with the Variant B treatment on EVERY unit: a planted green
side-strip along one long side + a small private rear backyard opposite the
street-side garage. Design study only (geometry, no cost/BOQ).

Adapted from `site_b_build.py` (baseline Option B master). Locked decisions
D1-D8 live in `docs/state/site_b_variant_notes.md` (§8):
  D1 pitch/module 7.40x12.50 + bands/roads LOCKED; variant home exterior
     5.60 x 11.00 (depth = Hero B; width derived so 10 homes + pair strips
     fit the locked 74.0 m row: 5 pair bays x 14.80).
  D2 shared spine garden retained unchanged (path/trees/benches as baseline).
  D3 side-strip 1.80 wide x FULL 12.50 row-band depth on the OUTER side of
     each attached pair: per 14.80 pair bay [strip|home|home|strip].
  D4 backyard 5.60 x 3.00, 1.50 fence; yards straddle row/spine band edges
     (row1 homes y46-57, yard y43-46; row2 mirrored: homes y20-31, yard
     y31-34). Fence: spine-side run w/ 0.90 gate at rear door + side runs.
  D5 end homes keep outer strip flush with band edge; 0.15 side walls on
     BOTH long faces of every home (pair-interior faces = 0.30 party wall).
  D6 parking baseline-unchanged; aprons AND walkways BOTH registered paved
     (fixes baseline unregistered-walkway quirk - deliberate deviation).
  D7 amenities/roads/pool/ranchos/dog park/gym/cowork/visitor/ADA unchanged;
     sun rig + world reused as-is.
  D8 no trees inside backyards; strip shrubs 0.7x0.7x0.9 at fixed offsets;
     baseline street/connector trees retained.

Palette: born correct from `specs/art_direction_spec.json` hexes (baseline
masters carry drift; this variant does not).

Invocation (first run - master does not exist yet):
  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python blender/orchestrator/site_b_variant_build.py
Later idempotent runs (script clears + rebuilds the 7 collections):
  ... --background blender/master_opt_B_variant.blend --python <script>
Env: SITE_QUICK="1" skips renders.
Prints: METRICS_B_VAR:, SAVED:, SITE_B_VARIANT_BUILD_DONE objects=N
"""
import bpy, bmesh, math, os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DO_RENDER = os.environ.get("SITE_QUICK", "0") != "1"

# ---------------------------------------------------------------- constants
PLOT_W, PLOT_D = 160.0, 70.0
MW, MD = 7.40, 12.50            # locked pitch module / row-band depth
BW, BD = 5.60, 11.00            # variant home exterior (D1)
SW = 1.80                       # side-strip width (D3)
YD = 3.00                       # backyard depth (D4)
PAIR = 2 * BW + 2 * SW          # 14.80 pair-bay pitch; 5 bays = 74.0 = ROW_L
UNITS_PER_ROW = 10
ROW_L = 74.0
F2F = 3.10
ROOF_Z = 6.2
BANDS = [(2.0, 76.0), (84.0, 158.0)]
CONN_ROAD = (77.0, 14.0, 83.0, 69.0)
Y = {"rear": (0.0, 14.0), "lane2": (14.0, 20.0), "row2": (20.0, 32.5),
     "spine": (32.5, 44.5), "row1": (44.5, 57.0), "lane1": (57.0, 63.0),
     "front": (63.0, 69.0)}
POOL = (28.0, 3.0, 48.0, 11.0)
POOL_DECK = (24.0, 1.0, 52.0, 14.0)
RANCHO_C = [(32.0, 12.5), (44.0, 12.5)]
DOG = (54.0, 2.0, 64.0, 14.0)
PAVIL_GYM = (92.0, 3.0, 102.0, 10.0)
PAVIL_COW = (108.0, 3.0, 118.0, 11.0)
VISITOR = (8.0, 3.0, 18.0, 8.0)
ADA = (18.0, 3.0, 23.0, 8.0)

ROADS = [  # (rect, name)
    ((0.0, 63.0, 160.0, 69.0), "front_street"),
    ((78.0, 69.0, 84.0, 70.0), "entry_stub"),
    (CONN_ROAD, "connector"),
    ((2.0, 57.0, 76.0, 63.0), "lane1_w"),
    ((84.0, 57.0, 158.0, 63.0), "lane1_e"),
    ((2.0, 14.0, 76.0, 20.0), "lane2_w"),
    ((84.0, 14.0, 158.0, 20.0), "lane2_e"),
]
PATHS = [  # (rect, name)
    ((2.0, 37.75, 76.0, 39.25), "spine_w"),
    ((84.0, 37.75, 158.0, 39.25), "spine_e"),
    ((37.0, 11.0, 38.5, 14.0), "link_pool_w"),
    ((58.0, 11.0, 59.5, 14.0), "link_pool_e"),
    ((96.0, 10.0, 97.5, 14.0), "link_gym"),
    ((112.0, 11.0, 113.5, 14.0), "link_cowork"),
]

# born-correct palette (spec hexes; drift corrections vs baseline in comments)
MAT_DEFS = {
    "STUCCO":      ("F2EDE4", 0.85, 0.0, 1.0),
    "CONCRETE":    ("D8D3C8", 0.80, 0.0, 1.0),   # spec conc-light (base B9B4AA)
    "CONC_DARK":   ("C6C0B3", 0.80, 0.0, 1.0),   # spec conc board-formed (base 8E8A82)
    "TEAK":        ("B08356", 0.55, 0.0, 1.0),
    "WOOD_DARK":   ("4F3A2A", 0.60, 0.0, 1.0),   # spec ipe/dark wood (base 6E4A30)
    "GRASS":       ("4C7C4A", 0.95, 0.0, 1.0),   # spec grass (base 5C8A4E)
    "FOLIAGE":     ("2E5D3A", 0.90, 0.0, 1.0),
    "ASPHALT":     ("6E6A63", 0.90, 0.0, 1.0),   # spec asphalt (base 3A3A3C)
    "PAVING":      ("A89F91", 0.85, 0.0, 1.0),   # spec pavers (base A8A296)
    "WATER":       ("45B3A8", 0.08, 0.0, 0.85),
    "POOL_BASIN":  ("1E6E68", 0.40, 0.0, 1.0),
    "GLASS":       ("E8F1EC", 0.05, 0.0, 0.22),  # spec glazing clear-green (base BFD8DE)
    "REVEAL":      ("2A2E33", 0.70, 0.0, 1.0),
    "METAL_DARK":  ("3E3226", 0.40, 0.85, 1.0),  # spec bronze (base 33383D)
    "WHITE_LINE":  ("F5F2EA", 0.70, 0.0, 1.0),
    "ACCENT_TEAL": ("147D6F", 0.60, 0.0, 1.0),
    "ACCENT_AMBER": ("D9903F", 0.60, 0.0, 1.0),
    "ROOF_GRAVEL": ("9C968C", 0.95, 0.0, 1.0),
    "HEDGE":       ("2E5D3A", 0.95, 0.0, 1.0),   # spec hedge (base 35643E)
    "GARAGE_DOOR": ("D8D2C6", 0.60, 0.0, 1.0),
}

# ---------------------------------------------------------------- registries
BUILD_FOOT = []   # building footprint rects
PAVE_FOOT = []    # paved rects (roads, paths, aprons, walkways, decks, parking)
STRIP_FOOT = []   # green side-strip rects (variant treatment, D3)
YARD_FOOT = []    # private backyard rects (variant treatment, D4)


def rect_area(r):
    return (r[2] - r[0]) * (r[3] - r[1])


def reg_build(r, tag):
    BUILD_FOOT.append((r, tag))


def reg_pave(r):
    PAVE_FOOT.append(r)


def reg_strip(r):
    STRIP_FOOT.append(r)


def reg_yard(r):
    YARD_FOOT.append(r)


# ---------------------------------------------------------------- helpers
def srgb(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def M(name):
    key = "BVAR_" + name
    mat = bpy.data.materials.get(key)
    if mat is None:
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        hexs, rough, metal, alpha = MAT_DEFS[name]
        r = srgb(int(hexs[0:2], 16) / 255.0)
        g = srgb(int(hexs[2:4], 16) / 255.0)
        b = srgb(int(hexs[4:6], 16) / 255.0)
        bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
            try:  # Blender 4.2+ (EEVEE-Next)
                mat.surface_render_method = "BLENDED"
            except AttributeError:
                mat.blend_method = "BLENDED"
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def coll(ckey):
    c = bpy.data.collections.get(ckey)
    if c is None:
        c = bpy.data.collections.new(ckey)
        bpy.context.scene.collection.children.link(c)
    return c


C = {
    "site": "00_Site_Terrain_Roads",
    "park": "01_Parking_Allocation",
    "amen1": "02_Amenities_Pool_Ranchos",
    "amen2": "03_Amenities_Gym_Cowork_DogPark",
    "bld": "04_Buildings_Shells_Instanced",
    "light": "06_Lighting_Cameras",
    "bp": "07_Blueprint_Helpers",
}


def box(name, x0, y0, z0, x1, y1, z1, mat, ckey):
    me = bpy.data.meshes.new(name + "_me")
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(M(mat))
    ob.location = (0, 0, 0)
    coll(ckey).objects.link(ob)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    return ob


def plane(name, x0, y0, z, x1, y1, mat, ckey):
    return box(name, x0, y0, z - 0.01, x1, y1, z, mat, ckey)


def linked(src, name, loc, ckey, rot_z=0.0):
    ob = bpy.data.objects.new(name, src.data)
    ob.location = loc
    ob.rotation_euler = (0.0, 0.0, rot_z)
    ob.hide_render = False
    ob.hide_viewport = False
    coll(ckey).objects.link(ob)
    return ob
