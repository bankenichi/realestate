# READ-ONLY name/shape probe. Never saves.
import sys
from collections import Counter
import bpy

path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)
scene = bpy.context.scene
out = []
P = out.append
P("FILE %s" % path.split("\\")[-1])

def bb(ob):
    c = [ob.matrix_world @ v.co for v in ob.data.vertices] if ob.type == "MESH" else []
    if not c:
        return None
    xs = [p.x for p in c]; ys = [p.y for p in c]; zs = [p.z for p in c]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

for cname in ["00_Site_Terrain_Roads", "01_Parking_Allocation", "02_Amenities_Pool_Ranchos",
              "03_Amenities_Gym_Cowork_DogPark", "04_Buildings_Shells_Instanced"]:
    coll = bpy.data.collections.get(cname)
    if not coll:
        P("MISSING COLL " + cname); continue
    pre = Counter(ob.name.split("_")[0] for ob in coll.objects)
    P("%s TOP %s" % (cname, " ".join("%s:%d" % kv for kv in pre.most_common(10))))

names = [ob.name for ob in scene.objects]
for pat in ["Block", "Mass", "Shell", "Row", "Lane", "Road", "Drive", "Stall", "Line", "Stripe",
            "Ramp", "Rancho", "Pool", "Water", "Canopy", "Tree", "Garage", "Unit"]:
    hit = [n for n in names if pat.lower() in n.lower()]
    if hit:
        P("NAME %s n=%d ex=%s" % (pat, len(hit), " ".join(hit[:8])))

# tree canopy shapes
seen = {}
for ob in scene.objects:
    if ob.type == "MESH" and ("canopy" in ob.name.lower() or "tree" in ob.name.lower()):
        b = bb(ob)
        key = (ob.data.name, ob.data.polygons.__len__())
        if key not in seen:
            seen[key] = (ob.name, b)
for k, v in list(seen.items())[:6]:
    b = v[1]
    P("TREEPROBE %s mesh=%s polys=%d bbox=%s" % (v[0], k[0], k[1],
        None if not b else ["%.2f" % x for x in b]))

# pool + rancho geometry
pr = 0
for ob in scene.objects:
    ln = ob.name.lower()
    if ("pool" in ln or "rancho" in ln or "water" in ln) and ob.type == "MESH":
        b = bb(ob)
        if b and pr < 26:
            pr += 1
            P("POOLRANCHO %s bbox=%s" % (ob.name, ["%.2f" % x for x in b]))
print("\n".join(out[:90]))