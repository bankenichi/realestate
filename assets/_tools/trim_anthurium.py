"""Trim anthurium_botany_01.glb to the primary variant (<=50k tris budget).

The Poly Haven asset ships 6 anthurium variants in a grid (67,152 tris total).
We keep the largest variant 'anthurium_botany_01_a' (15,808 tris), centered at
the origin, as the working GLB. The untouched 6-variant set stays in the .blend.
"""
import bpy, json, os

D = r"C:\Users\kenic\Documents\realestate\assets\cc0\models\anthurium_botany_01"
glb = os.path.join(D, "anthurium_botany_01.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)

keep = "anthurium_botany_01_a"
removed = []
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        if obj.name == keep:
            obj.location = (0.0, 0.0, 0.0)
        else:
            removed.append(obj.name)
            bpy.data.objects.remove(obj, do_unlink=True)

bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH":
        obj.select_set(True)

bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True)

# verify
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
tris = 0
names = []
from mathutils import Vector
mins = Vector((1e9, 1e9, 1e9))
maxs = Vector((-1e9, -1e9, -1e9))
for obj in bpy.context.scene.objects:
    if obj.type == "MESH":
        obj.data.calc_loop_triangles()
        tris += len(obj.data.loop_triangles)
        names.append(obj.name)
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            mins = Vector(map(min, mins, wc))
            maxs = Vector(map(max, maxs, wc))
size = os.path.getsize(glb)
with open(glb, "rb") as f:
    magic_ok = f.read(4) == b"glTF"
print("TRIMRESULT " + json.dumps({"kept": names, "removed": removed, "triangles": tris,
                                  "size_bytes": size, "magic_ok": magic_ok,
                                  "bbox_min": [round(v, 3) for v in mins],
                                  "bbox_max": [round(v, 3) for v in maxs]}))
