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

# 1) visitor stalls + ADA + aisle positions
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith(("PK_VIS", "PK_ADA")):
        print("P6_PK", o.name, fmt(bb(o)))

# 2) roofs -> row y positions -> spine garden widths
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("ROOF_"):
        print("P6_ROOF", o.name, fmt(bb(o)))

# 3) one SPN trunk + one canopy + benches
spn = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("SPN_",))]
trunks = [o for o in spn if "TREE" in o.name]
cans = [o for o in spn if "CAN" in o.name]
ben = [o for o in spn if "BENCH" in o.name]
for o in trunks[:2]:
    print("P6_SPN_TRUNK", o.name, fmt(bb(o)), "polys=%d" % len(o.data.polygons))
for o in cans[:2]:
    print("P6_SPN_CAN", o.name, fmt(bb(o)), "polys=%d" % len(o.data.polygons))
for o in ben[:2]:
    print("P6_SPN_BENCH", o.name, fmt(bb(o)))
print("P6_SPN n=%d trunks=%d cans=%d benches=%d uniq=%d" % (
    len(spn), len(trunks), len(cans), len(ben), len(set(o.data.name for o in spn))))

# 4) gym / cowork / dog collection extents
for o in bpy.data.objects:
    if o.type == "MESH" and any(c.name.startswith("03_") for c in o.users_collection):
        if o.name.startswith(("AM_GYM", "AM_COWORK", "AM_DOG")):
            print("P6_AM", o.name, fmt(bb(o)))

# 5) proper street/row trees comparison
tre = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("TREE_CANOPY")]
print("P6_TRE n=%d uniq=%d polys=%d" % (len(tre), len(set(o.data.name for o in tre)),
      len(tre[0].data.polygons) if tre else 0))

# 6) row unit footprints: first U_N_0_* and U_M_0_* y extents
for pref in ("U_N_0_", "U_N_1_", "U_M_0_", "U_M_1_"):
    objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(pref)]
    if objs:
        ys = [bb(o)[2] for o in objs]; ys2 = [bb(o)[3] for o in objs]
        xs = [bb(o)[0] for o in objs]; xs2 = [bb(o)[1] for o in objs]
        print("P6_ROW", pref, "n=%d" % len(objs), "y=%.2f..%.2f" % (min(ys), max(ys2)), "x=%.2f..%.2f" % (min(xs), max(xs2)))

print("PROBE6_DONE")
