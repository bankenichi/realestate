# READ-ONLY measurement pass. Never saves. Usage: -- <blend> A|B
import sys
from collections import Counter, defaultdict
import bpy

path = sys.argv[sys.argv.index("--") + 1]
site = sys.argv[sys.argv.index("--") + 2]
bpy.ops.wm.open_mainfile(filepath=path)
scene = bpy.context.scene
out = []
P = out.append

def wb(ob):
    c = [ob.matrix_world @ v.co for v in ob.data.vertices]
    xs = [p.x for p in c]; ys = [p.y for p in c]; zs = [p.z for p in c]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def f(b):
    return ["%.2f" % x for x in b]

def area2d(b):
    return (b[1] - b[0]) * (b[3] - b[2])

# ---- ground-level material face areas (green/paved recomputation)
buckets = defaultdict(float)
for me in bpy.data.meshes:
    if not me.polygons:
        continue
    for p in me.polygons:
        n = p.normal
        c = ob_center = None
        # world center via object matrix of first loop vertex owner: use me users object
        z = None
        break
    break
# simpler: iterate objects
for ob in scene.objects:
    if ob.type != "MESH":
        continue
    mw = ob.matrix_world
    for p in ob.data.polygons:
        if abs(p.normal.z) < 0.9:
            continue
        wc = mw @ p.center
        if not (-0.02 <= wc.z <= 0.4):
            continue
        m = ob.data.materials[p.material_index].name if p.material_index < len(ob.data.materials) else "NONE"
        buckets[m] += p.area
P("GROUND_AREAS " + " ".join("%s=%.1f" % (k, v) for k, v in sorted(buckets.items())))

# ---- parking stalls / stripes
if site == "A":
    stripes = [ob for ob in bpy.data.collections["01_Parking_Allocation"].objects
               if any(s and s.name == "M_WHITE_LINE" for s in ob.material_slots)]
    bs = [wb(ob) for ob in stripes]
    P("A_STRIPES n=%d dims=%s" % (len(stripes), f([b[1]-b[0] for b in bs][:4]) + f([b[3]-b[2] for b in bs][:4])))
    cy = sorted(set(round((b[2]+b[3])/2, 1) for b in bs))
    cx = sorted(set(round((b[0]+b[1])/2, 1) for b in bs))
    P("A_STRIPE_ROWS y=%s" % f(cy[:8]) + " ... n=%d" % len(cy))
    P("A_STRIPE_COLS x=%s n=%d" % (f(cx[:6]), len(cx)))
    if len(cx) > 2:
        gaps = [cx[i+1]-cx[i] for i in range(len(cx)-1)]
        P("A_STALL_PITCH median=%.2f min=%.2f" % (sorted(gaps)[len(gaps)//2], min(gaps)))
    slabs = [ob for ob in bpy.data.collections["01_Parking_Allocation"].objects
             if ("SLAB" in ob.name.upper() or "DECK" in ob.name.upper())]
    for ob in slabs[:6]:
        b = wb(ob)
        P("A_SLAB %s bbox=%s area=%.1f" % (ob.name, f(b), area2d(b)))
    for ob in bpy.data.collections["01_Parking_Allocation"].objects:
        if ob.name.startswith("RAMPS") or ob.name.startswith("GVR") or ob.name.startswith("CORE"):
            b = wb(ob)
            P("A_PK %s bbox=%s" % (ob.name, f(b)))
    fac = [ob for ob in bpy.data.collections["04_Buildings_Shells_Instanced"].objects
           if ob.name.startswith("FAC_S_WGLS1")]
    zb = Counter(round((wb(ob)[4]+wb(ob)[5])/2, 0) for ob in fac)
    P("A_FAC_WGLS1_FLOORS %s" % dict(sorted(zb.items())))
    # rancho posts vs pool water
    wat = wb(bpy.data.objects["AM_POOL_WATER"])
    bad = []
    for ob in bpy.data.collections["02_Amenities_Pool_Ranchos"].objects:
        if "POST" in ob.name:
            b = wb(ob)
            if b[0] > wat[0] and b[1] < wat[1] and b[2] > wat[2] and b[3] < wat[3]:
                bad.append("%s(post_y=%.2f water_y=%.2f..%.2f post_zmin=%.2f water_z=%.2f)"
                           % (ob.name, (b[2]+b[3])/2, wat[2], wat[3], b[4], wat[4]))
    P("A_RANCHO_POSTS_IN_WATER n=%d %s" % (len(bad), "; ".join(bad[:8])))
    # lane widths
    for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects:
        if ob.name.startswith(("RD", "SW", "PTH")):
            b = wb(ob)
            P("A_ROAD %s dx=%.2f dy=%.2f" % (ob.name, b[1]-b[0], b[3]-b[2]))
else:
    upk = [ob for ob in bpy.data.collections["04_Buildings_Shells_Instanced"].objects
           if ob.name.startswith("U_")]
    pats = Counter("_".join(ob.name.split("_")[1:3]) for ob in upk)
    P("B_UPARTS n=%d patterns=%s" % (len(upk), pats.most_common(14)))
    doors = [ob for ob in upk if "DOOR" in ob.name.upper()]
    xs = sorted((wb(ob)[0]+wb(ob)[1])/2 for ob in doors)
    ys = sorted((wb(ob)[2]+wb(ob)[3])/2 for ob in doors)
    P("B_UNITS n=%d row_y=%s" % (len(doors), f(ys[:6])))
    if xs:
        P("B_UNIT_X_RANGE %.2f..%.2f" % (xs[0], xs[-1]))
    roofs = [ob for ob in bpy.data.collections["04_Buildings_Shells_Instanced"].objects
             if ob.name.startswith("ROOF")]
    for ob in roofs[:4]:
        b = wb(ob)
        P("B_ROOF %s dx=%.2f dy=%.2f z=%.2f..%.2f" % (ob.name, b[1]-b[0], b[3]-b[2], b[4], b[5]))
    gd = [ob for ob in scene.objects if ob.type == "MESH" and
          any(s and s.name == "M_GARAGE_DOOR" for s in ob.material_slots)]
    P("B_GARAGE_DOORS n=%d" % len(gd))
    pk = list(bpy.data.collections["01_Parking_Allocation"].objects)
    for ob in pk[:11]:
        b = wb(ob)
        P("B_PK %s dx=%.2f dy=%.2f z=%.2f..%.2f" % (ob.name, b[1]-b[0], b[3]-b[2], b[4], b[5]))
    for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects:
        if ob.name.startswith(("RD", "SW", "PTH", "APR")):
            b = wb(ob)
            P("B_ROAD %s dx=%.2f dy=%.2f" % (ob.name, b[1]-b[0], b[3]-b[2]))
    # spine tree shapes / instancing
    spn = [ob for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if ob.name.startswith("SPN")]
    P("B_SPN n=%d unique_meshes=%d" % (len(spn), len(set(ob.data.name for ob in spn))))
    hi = [ob for ob in spn if wb(ob)[5] > 3.0]
    P("B_SPN_HIGH n=%d ex=%s polys=%s bbox=%s" % (
        len(hi), hi[0].name if hi else "-", hi[0].data.polygons.__len__() if hi else -1,
        f(wb(hi[0])) if hi else "-"))
    tc = bpy.data.objects.get("TREE_CANOPY_00")
    if tc:
        P("B_TRECANOPY polys=%d bbox=%s" % (tc.data.polygons.__len__(), f(wb(tc))))
    wat = wb(bpy.data.objects["AM_POOL_WATER"])
    bad = []
    for ob in bpy.data.collections["02_Amenities_Pool_Ranchos"].objects:
        if "POST" in ob.name:
            b = wb(ob)
            if b[0] > wat[0] and b[1] < wat[1] and b[2] > wat[2] and b[3] < wat[3]:
                bad.append(ob.name)
    P("B_RANCHO_POSTS_IN_WATER n=%d %s" % (len(bad), " ".join(bad[:6])))

# buildings footprint recompute
names = [ob.name for ob in bpy.data.collections["03_Amenities_Gym_Cowork_DogPark"].objects]
P("%s_C03_NAMES %s" % (site, " ".join(sorted(set(n.split("_")[1] if "_" in n else n for n in names))[:14])))
for ob in scene.objects:
    if ob.type == "MESH" and ("MASS" in ob.name or "PAVILION" in ob.name.upper() or ob.name.startswith(("AM_GYM", "AM_COW"))):
        b = wb(ob)
        P("BLD %s area=%.1f z=%.2f..%.2f" % (ob.name, area2d(b), b[4], b[5]))
print("\n".join(out[:75]))