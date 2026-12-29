# hu_a_geo_dump.py : headless geometry dump of hu_a.blend -> hu_a_geo.json
# Independent data source for the hero_a blueprint/elevation sheets (B-style).
import bpy, json, os
from mathutils import Vector

BLEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hu_a.blend")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hu_a_geo.json")
bpy.ops.wm.open_mainfile(filepath=BLEND)

out = {}
for ob in bpy.data.objects:
    if not ob.name.startswith("HUA_"):
        continue
    if ob.type not in {"MESH"}:
        continue
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    mat = ob.data.materials[0].name if (ob.type == "MESH" and ob.data.materials) else ""
    out[ob.name] = [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4),
                    round(max(xs), 4), round(max(ys), 4), round(max(zs), 4), mat]

with open(OUT, "w") as f:
    json.dump(out, f, indent=0, sort_keys=True)
print("[GEODUMP] objects:", len(out), "->", OUT)