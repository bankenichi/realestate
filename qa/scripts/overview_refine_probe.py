# Overview-refinement review probe (READ-ONLY).
# Opens each master .blend headless, prints geometry needed to place shot-list
# review cameras, then exits. Nothing is saved; no orchestrator/work files touched.
# Usage: blender --background --python overview_refine_probe.py -- <blend_path>
import sys, math, re
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend = argv[0] if argv else ""

def wbox(ob):
    if ob.type != 'MESH':
        return None
    mw = ob.matrix_world
    pts = [mw @ v.co for v in ob.bound_box] if False else None
    # bound_box is local-space corners; transform them
    from mathutils import Vector
    corners = [Vector(c) for c in ob.bound_box]
    ws = [mw @ c for c in corners]
    xs = [p.x for p in ws]; ys = [p.y for p in ws]; zs = [p.z for p in ws]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def fmt(b):
    return "x%.2f..%.2f y%.2f..%.2f z%.2f..%.2f" % b

bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
print("PROBE_AD_FILE", blend)
print("PROBE_AD_SCENE", sc.name, "engine", sc.render.engine)

print("PROBE_AD_CAMS")
for ob in sc.objects:
    if ob.type == 'CAMERA':
        e = [round(math.degrees(a), 1) for a in ob.rotation_euler]
        print("  CAM", ob.name, "loc", [round(v, 2) for v in ob.matrix_world.translation],
              "lens", ob.data.lens, "euler", e)

print("PROBE_AD_LIGHTS")
for ob in sc.objects:
    if ob.type == 'LIGHT':
        e = [round(math.degrees(a), 1) for a in ob.rotation_euler]
        print("  LIGHT", ob.name, ob.data.type, "E", ob.data.energy,
              "col", [round(c, 3) for c in ob.data.color], "euler", e)

w = sc.world
nodes = w.node_tree.nodes if (w and w.use_nodes) else []
print("PROBE_AD_WORLD", [n.type for n in nodes])

# scene-wide bbox over all mesh objects
import mathutils
mins = mathutils.Vector((1e9, 1e9, 1e9)); maxs = mathutils.Vector((-1e9, -1e9, -1e9))
nmesh = 0
for ob in sc.objects:
    if ob.type == 'MESH':
        nmesh += 1
        b = wbox(ob)
        if b:
            mins.x = min(mins.x, b[0]); maxs.x = max(maxs.x, b[1])
            mins.y = min(mins.y, b[2]); maxs.y = max(maxs.y, b[3])
            mins.z = min(mins.z, b[4]); maxs.z = max(maxs.z, b[5])
print("PROBE_AD_MESHES", nmesh)
print("PROBE_AD_SITEBBOX", fmt((mins.x, maxs.x, mins.y, maxs.y, mins.z, maxs.z)))

print("PROBE_AD_MAJOR")
pat = re.compile(r"(POOL|RANCHO|BLK|TOWER|ENTRY|LOBBY|PORTAL|RD_0|PK_DECK|AM_|SPN_|TREE_|PARA_|U_[NM]_|ROOF|DOG|GYM|COWORK|STRIPE|STRK)")
count = 0
for ob in sorted(sc.objects, key=lambda o: o.name):
    if ob.type != 'MESH':
        continue
    if not pat.search(ob.name):
        continue
    b = wbox(ob)
    if not b:
        continue
    dx = b[1] - b[0]; dy = b[3] - b[2]; dz = b[5] - b[4]
    if dx * dy * dz < 40.0 and max(dx, dy) < 25.0:
        continue  # skip tiny fragments
    count += 1
    if count > 90:
        print("  ...truncated")
        break
    print("  MAJ", ob.name, fmt(b))

print("PROBE_AD_COLL")
def walk(col, depth=0):
    print("  " * depth + "COL", col.name, "objs", len(col.objects))
    for ch in col.children:
        if depth < 1:
            walk(ch, depth + 1)
for ch in sc.collection.children:
    walk(ch)

print("PROBE_AD_DONE")
