# export_viewport_glb.py : Phase 5 GLB drop-in for the web viewer.
# Run headless on master_opt_*.blend; appends the hero-unit collection from hu_*.blend,
# parents it under a HERO_A/HERO_B empty at its site slot, adds the 7 PRESET_* anchors
# (camera pos) with PRESET_<id>_TARGET children, exports the option content as GLB.
# Usage: blender --background master.blend --python export_viewport_glb.py -- B
import bpy, os, sys
from mathutils import Vector, Matrix

KEY = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "B"
ROOT = r"C:\Users\kenic\Documents\realestate"
HU = os.path.join(ROOT, "blender", "work", "hu_%s.blend" % KEY.lower())
OUT = os.path.join(ROOT, "web_viewer", "public", "models", "opt_%s.glb" % KEY.lower())

# hero site slot (master-space SW corner of the unit envelope)
if KEY == "B":
    # R17: +0.06 z - master terrain top is exactly 0.000 and hero GF floor top is
    # 0.000 (coplanar z-fight, grass inside the unit). Hero rides 6 cm as a plinth;
    # slab bottom still embeds below terrain top.
    HERO_OFF = Vector((117.575, 20.0, 0.06))  # east band R2 bay2 @ 9.2 m pitch, garage south to lane2
else:
    HERO_OFF = Vector((44.8, 12.0, 12.06))    # R39: BLK1 SW penthouse cell, top floor (4*FH+0.06)

# PRESET anchors: id -> (position, target) in master space.
# Viewer space is three.js (x, up, z) = master (x, z, -y); the tuples below were
# authored in viewer space [x, y, z] and converted with viewer_to_master().
def viewer_to_master(v):
    return (v[0], -v[2], v[1])

if KEY == "B":
    _ANCH_VIEWER = {
        # aerial tilted off vertical: exact-vertical lookAt degenerates (empty frame)
        "AerialMasterplan": ((98, 145, 112), (98, 15, -42)),
        "PoolRanchos": ((72, 10, 22), (49, 1, -4.5)),      # R54: rear-strip relayout (deck 38..64)
        "DogPark": ((94, 6.5, 15), (84, 1, -0.4)),
        "Gym": ((104, 13, -24), (97, 1, -5)),
        "Coworking": ((110, 13, -24), (109, 1, -5)),
        "HeroInterior": ((119.2, 1.71, -33.5), (121.2, 1.35, -31.6)),  # 28-Dec re-slot: great-room west -> island/kitchen edge
        "ParkingFlow": ((110, 2.0, -13.5), (122, 1.4, -20)),
        "FPSpawn": ((121.4, 1.65, -18.8), (121.4, 1.65, -21.6)),  # lane2 side in front of the hero garage door, facing the unit
    }
else:
    _ANCH_VIEWER = {
        "AerialMasterplan": ((84, 122, 98), (76, 2, -38)),
        "PoolRanchos": ((88, 9.5, 12), (109.5, 1, -14)),   # 28-Dec: pool/ranchos shifted N 3 m
        "DogPark": ((-9, 6.5, -56), (15.5, 1, -46)),
        "Gym": ((150, 14, -48), (133, 1.5, -30)),
        "Coworking": ((116, 14, -58), (133, 1.5, -42)),
        "HeroInterior": ((53.6, 13.8, -15.6), (56.0, 13.0, -12.0)),  # R39: hero mirrored (D1 east)
        "ParkingFlow": ((100, 4.8, -53.5), (40, 2.3, -54.2)),  # interior aisle of the 2-level deck
        "FPSpawn": ((56.5, 1.65, -16.85), (53.5, 1.65, -16.85)),  # penthouse corridor just inside D1, facing west
    }
ANCH = {k: (viewer_to_master(p), viewer_to_master(t)) for k, (p, t) in _ANCH_VIEWER.items()}

# ---- append hero collection from the hero blend
with bpy.data.libraries.load(HU, link=False) as (src, dst):
    dst.collections = ["05_Hero_Unit_100m2_Interior"]
hero_coll = dst.collections[0]
bpy.context.scene.collection.children.link(hero_coll)

# ---- HERO group empty + parent hero objects under it (keep world transforms)
hero_empty = bpy.data.objects.new("HERO_%s" % KEY, None)
hero_empty.empty_display_size = 0.5
bpy.context.scene.collection.objects.link(hero_empty)
for o in list(hero_coll.objects):
    o.parent = hero_empty   # parent inverse stays identity: world transform preserved
hero_empty.location = HERO_OFF
# R39: hero re-slotted into the BLK1 SW penthouse cell -> mirror about the cell centre
# x=51.1 so D1 (authored on EXT W, the u1 side-entry face) lands on the east side
# facing the cross hall, matching the row u0 side-entry logic. Bake the reflection
# into mesh data (winding flipped) so exported matrices stay right-handed.
if KEY == "A":
    bpy.context.view_layer.update()
    R = Matrix.Translation((102.2, 0.0, 0.0)) @ Matrix.Diagonal((-1.0, 1.0, 1.0, 1.0))
    for o in hero_coll.objects:
        if o.type != "MESH":
            continue
        if o.data.users > 1:
            o.data = o.data.copy()
        C = o.matrix_world.inverted() @ R @ o.matrix_world
        o.data.transform(C)
        o.data.flip_normals()
    bpy.context.view_layer.update()
    # R43: at penthouse height the hero context apron floats as a giant sheet and the
    # hero roof would double the block roof: drop apron + roof slab/soffits, trim the
    # floor slab to the block cell. The block-roof lid (BLK1_ROOF_HERO) closes the top
    # and rides the viewer roofs-layer toggle.
    for o in list(hero_coll.objects):
        n = o.name
        if n.startswith("HUA_SITE_") or n.startswith("HUA_SLAB_ROOF_MAIN") or n.startswith("HUA_SLAB_ROOF_SOFFIT"):
            bpy.data.objects.remove(o, do_unlink=True)
        elif n == "HUA_SLAB_ROOF_FLOOR_SLAB":
            for v in o.data.vertices:
                v.co.x = min(max(v.co.x, 0.0), 12.6)
                v.co.y = min(max(v.co.y, 0.0), 9.0)
            o.data.update()
    bpy.context.view_layer.update()
bpy.context.view_layer.update()

# (R17 interim purge removed 28-Dec: re-lay names rows U_[NM]_R2x_nn, party walls are
# deleted and the hero bay is excluded at source - the old patterns match nothing.)

# ---- PRESET anchors
preset_objs = []
for pid, (pos, tgt) in ANCH.items():
    e = bpy.data.objects.new("PRESET_%s" % pid, None)
    e.location = pos
    e.empty_display_size = 0.4
    bpy.context.view_layer.update()   # so e.matrix_world is fresh for the inverse below
    t = bpy.data.objects.new("PRESET_%s_TARGET" % pid, None)
    t.empty_display_size = 0.3
    bpy.context.scene.collection.objects.link(e)
    bpy.context.scene.collection.objects.link(t)
    t.parent = e
    t.location = Vector(tgt) - Vector(pos)   # relative offset: world = e @ (tgt-pos) = tgt
    preset_objs += [e, t]

# ---- R18: glTF cannot carry procedural graphs; a linked Base Color socket exports
# ---- with NO baseColorFactor (renders white). Unlink so the constant mkmat
# ---- default_value exports as the factor.
for _mat in bpy.data.materials:
    if not _mat.use_nodes:
        continue
    _b = _mat.node_tree.nodes.get("Principled BSDF")
    if _b is not None and _b.inputs["Base Color"].is_linked:
        for _l in list(_mat.node_tree.links):
            if _l.to_socket == _b.inputs["Base Color"]:
                _mat.node_tree.links.remove(_l)

# ---- select option content (collections 00-05 incl. hero + anchors), export
bpy.ops.object.select_all(action="DESELECT")
n = 0
for cname in [c.name for c in bpy.data.collections]:
    if cname[:2] in ("00", "01", "02", "03", "04", "05"):
        for o in bpy.data.collections[cname].objects:
            o.select_set(True); n += 1
for o in hero_coll.objects:
    o.select_set(True)
hero_empty.select_set(True)
for o in preset_objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format="GLB")
print("GLB_EXPORTED %s objects=%d anchors=%d" % (OUT, n + len(hero_coll.objects) + 2 + len(preset_objs), len(ANCH)))
