import bpy, sys
from mathutils import Vector

path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)

def bb(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def fmt(t):
    return "/".join("%.2f" % v for v in t)

# 1) every object with POST/FENCE/DGF in its name (any prefix)
hits = [o for o in bpy.data.objects if any(k in o.name.upper() for k in ("POST", "FENCE", "DGF"))]
print("P5_NAMEHITS n=%d" % len(hits))
for o in hits[:20]:
    print("P5_HIT", o.name, fmt(bb(o)))

# 2) rancho zone x28-48 y9-16: anything with zmin>0.3 (posts?) under roofs z2.50-2.66
zone = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    b = bb(o)
    if b[0] < 48 and b[1] > 28 and b[2] < 16 and b[3] > 9 and b[4] > 0.3:
        zone.append((o.name, fmt(b)))
print("P5_RANCHO_ZONE n=%d" % len(zone))
for n, b in zone[:20]:
    print("P5_RZ", n, b)

# 3) dog park bbox x54-64 y2-14: anything standing (fence candidates zmax>0.4)
dog = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    b = bb(o)
    if b[0] < 64 and b[1] > 54 and b[2] < 14 and b[3] > 2 and b[5] > 0.4:
        dog.append((o.name, fmt(b)))
print("P5_DOG_ZONE n=%d" % len(dog))
for n, b in dog[:20]:
    print("P5_DZ", n, b)

print("PROBE5_DONE")
