# READ-ONLY structure dump for site QA. Never saves the blend.
import sys, math
import bpy

path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)
scene = bpy.context.scene
out = []
P = out.append

P("FILE %s" % path)
P("UNITS %s scale_len=%s" % (scene.unit_settings.system, scene.unit_settings.scale_length))

def walk(coll, depth=0):
    P("%sCOLL %s objs=%d subs=%d" % ("  " * depth, coll.name, len(coll.objects), len(coll.children)))
    for c in coll.children:
        walk(c, depth + 1)
walk(scene.collection)

kw = ["stall", "lane", "aisle", "ramp", "pool", "rancho", "unit", "tree", "hedge",
      "bench", "dog", "gym", "cowork", "pavilion", "garage", "path", "walk", "curb",
      "apron", "stripe", "deck", "roof", "window", "door", "balustr", "lounger", "block", "ground", "lawn"]
counts = {k: 0 for k in kw}
for ob in scene.objects:
    ln = ob.name.lower()
    for k in kw:
        if k in ln:
            counts[k] += 1
P("KEYWORDS " + " ".join("%s=%d" % (k, counts[k]) for k in kw if counts[k]))

mats = {}
for m in bpy.data.materials:
    mats[m.name] = 0
for me in bpy.data.meshes:
    for s in me.materials:
        if s and s.name in mats:
            mats[s.name] += 1
P("MATERIALS " + " | ".join("%s:%d" % (k, v) for k, v in sorted(mats.items())))

meshes = [ob for ob in scene.objects if ob.type == "MESH"]
uniq = {}
for ob in meshes:
    uniq.setdefault(ob.data.name, 0)
    uniq[ob.data.name] += 1
shared = sorted(((v, k) for k, v in uniq.items() if v > 1), reverse=True)
P("MESHOBJS %d UNIQUEMESH %d SHARED %d TOP %s" % (
    len(meshes), len(uniq), len(shared),
    " ".join("%s:%d" % (k, v) for v, k in shared[:8])))

degen, negvol, nomat = [], [], []
for me in bpy.data.meshes:
    if not me.polygons:
        degen.append(me.name + ":nopoly")
        continue
    small = sum(1 for p in me.polygons if p.area < 1e-6)
    if small:
        degen.append("%s:%d/%d" % (me.name, small, len(me.polygons)))
    # signed volume proxy for inverted normals (closed-ish meshes)
    me.calc_loop_triangles()
    vol = 0.0
    for t in me.loop_triangles:
        a, b, c = (me.vertices[v].co for v in t.vertices)
        vol += (a.x * (b.y * c.z - b.z * c.y) + a.y * (b.z * c.x - b.x * c.z) + a.z * (b.x * c.y - b.y * c.x)) / 6.0
    if vol < -1e-6:
        negvol.append("%s:%.2f" % (me.name, vol))
for ob in meshes:
    if len(ob.material_slots) == 0 or any(s.material is None for s in ob.material_slots):
        nomat.append(ob.name)
P("DEGENERATE %d %s" % (len(degen), " ".join(degen[:6])))
P("NEGATIVE_VOLUME %d %s" % (len(negvol), " ".join(negvol[:6])))
P("MISSING_MATERIAL_SLOTS %d %s" % (len(nomat), " ".join(nomat[:10])))

xs = [ob.matrix_world.translation.x for ob in scene.objects]
P("OBJ_TOTAL %d" % len(scene.objects))
print("\n".join(out))