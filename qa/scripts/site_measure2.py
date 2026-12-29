# READ-ONLY pass 2: opens A then B in one session. Never saves.
import bpy
from collections import Counter

def wb(ob):
    c = [ob.matrix_world @ v.co for v in ob.data.vertices]
    xs = [p.x for p in c]; ys = [p.y for p in c]; zs = [p.z for p in c]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def f(b):
    return "%.1f/%.1f/%.1f/%.1f/z%.2f-%.2f" % b

def area2d(b):
    return (b[1] - b[0]) * (b[3] - b[2])

out = []; P = out.append

def dump_cams(tag):
    for ob in bpy.data.collections["06_Lighting_Cameras"].objects:
        if ob.type == "CAMERA":
            p = ob.matrix_world.translation
            P("%s_CAM %s pos=(%.1f,%.1f,%.1f) lens=%.0f" % (tag, ob.name, p.x, p.y, p.z, ob.data.lens))

def rancho_layout(tag, colname):
    ran = {}
    for ob in bpy.data.collections[colname].objects:
        if "RANCHO" in ob.name:
            parts = ob.name.split("_")
            key = parts[1]
            kind = parts[2] if len(parts) > 2 else "?"
            ran.setdefault(key, {}).setdefault(kind, []).append(wb(ob))
    for k in sorted(ran):
        d = ran[k]
        posts = sorted((round((b[0]+b[1])/2, 2), round((b[2]+b[3])/2, 2)) for b in d.get("POST", []))
        roofs = [f(b) for b in d.get("ROOF", [])]
        P("%s_RANCHO %s nposts=%d posts=%s roofs=%s" % (tag, k, len(posts), posts, roofs))

def posts_in_water(tag, colname):
    wat = wb(bpy.data.objects["AM_POOL_WATER"])
    bad = []
    for ob in bpy.data.collections[colname].objects:
        if "POST" in ob.name:
            b = wb(ob)
            if b[0] > wat[0] and b[1] < wat[1] and b[2] > wat[2] and b[3] < wat[3]:
                bad.append(ob.name)
    P("%s_POSTS_IN_WATER n=%d water=%s %s" % (tag, len(bad), f(wat), " ".join(bad)))

def amen(tag, colname):
    for ob in bpy.data.collections[colname].objects:
        u = ob.name.upper()
        if any(k in u for k in ("DOG", "GYM_BODY", "COWORK_BODY", "POOL_DECK", "POOL_WATER", "POOL_BASIN")) and ob.type == "MESH":
            b = wb(ob)
            if area2d(b) > 3.0 or "POOL" in u:
                P("%s_AM %s bbox=%s area=%.1f" % (tag, ob.name, f(b), area2d(b)))

# ---------------- SITE A ----------------
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\kenic\Documents\realestate\blender\master_opt_A_apartments.blend")
sc = bpy.context.scene
for ob in sc.objects:
    if ob.type == "MESH" and any(k in ob.name.upper() for k in ("TERR", "GRND", "SITE", "BASEPAD")):
        P("A_TERR %s bbox=%s" % (ob.name, f(wb(ob))))
hi = sorted(((wb(ob)[5], ob.name) for ob in sc.objects if ob.type == "MESH" and wb(ob)[5] > 15.05), reverse=True)
P("A_OVER15 n=%d top=%s" % (len(hi), hi[:4]))
for n in ("BLK1_MASS", "BLK2_MASS"):
    ob = bpy.data.objects.get(n)
    if ob:
        P("A_BLK %s bbox=%s" % (n, f(wb(ob))))
# stripe z-levels (2-level deck check)
stripes = [ob for ob in bpy.data.collections["01_Parking_Allocation"].objects
           if any(s and s.name == "M_WHITE_LINE" for s in ob.material_slots)]
zl = Counter(round((wb(ob)[4]+wb(ob)[5])/2, 1) for ob in stripes)
P("A_STRIPE_ZLEVELS %s n=%d" % (dict(sorted(zl.items())), len(stripes)))
# stall pitch per level
xs = sorted(set(round((wb(ob)[0]+wb(ob)[1])/2, 1) for ob in stripes))
P("A_STRIPE_X n=%d pitch=%.2f span=%.1f..%.1f" % (len(xs), xs[1]-xs[0] if len(xs) > 1 else 0, xs[0], xs[-1]))
roof = bpy.data.objects.get("PK_DECK_ROOF")
if roof:
    P("A_GREENROOF mats=%s" % [s.name for s in roof.material_slots if s])
gvr = [ob.name for ob in bpy.data.collections["01_Parking_Allocation"].objects if ob.name.startswith("GVR")]
P("A_GVR %s" % gvr)
cov = [ob.name for ob in sc.objects if any(k in ob.name.upper() for k in ("COVA", "CANOP", "WALKWAY", "COVER"))]
P("A_CANOPY_NAMES %s" % cov[:10])
rancho_layout("A", "02_Amenities_Pool_Ranchos")
posts_in_water("A", "02_Amenities_Pool_Ranchos")
amen("A", "02_Amenities_Pool_Ranchos")
amen("A", "03_Amenities_Gym_Cowork_DogPark")
dump_cams("A")

# ---------------- SITE B ----------------
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\kenic\Documents\realestate\blender\master_opt_B_condo.blend")
sc = bpy.context.scene
for ob in sc.objects:
    if ob.type == "MESH" and any(k in ob.name.upper() for k in ("TERR", "GRND", "SITE", "BASEPAD")):
        P("B_TERR %s bbox=%s" % (ob.name, f(wb(ob))))
for ob in sorted(sc.objects, key=lambda o: o.name):
    if ob.type == "MESH" and ob.name.startswith("ROOF"):
        b = wb(ob)
        P("B_ROOF %s bbox=%s area=%.1f" % (ob.name, f(b), area2d(b)))
hi = sorted(((wb(ob)[5], ob.name) for ob in sc.objects if ob.type == "MESH" and wb(ob)[5] > 6.5), reverse=True)
P("B_OVER65 n=%d top=%s" % (len(hi), hi[:5]))
upk = [ob for ob in bpy.data.collections["04_Buildings_Shells_Instanced"].objects if ob.name.startswith("U_")]
P("B_U_INSTancing objs=%d unique_meshes=%d" % (len(upk), len(set(ob.data.name for ob in upk))))
spn = [ob for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if ob.name.startswith("SPN")]
sp_pre = Counter(ob.name.split("_")[1] for ob in spn)
sp_hi = sum(1 for ob in spn if wb(ob)[5] > 3.0)
P("B_SPN n=%d unique=%d prefixes=%s zmax>3:%d" % (len(spn), len(set(ob.data.name for ob in spn)), dict(sp_pre), sp_hi))
tre = [ob for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if ob.name.startswith("TREE")]
P("B_TRE n=%d unique=%d" % (len(tre), len(set(ob.data.name for ob in tre))))
wkw = [ob for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if ob.name.startswith("WKW")]
if wkw:
    b = wb(wkw[0])
    P("B_WKW n=%d ex=%s dx=%.2f dy=%.2f" % (len(wkw), wkw[0].name, b[1]-b[0], b[3]-b[2]))
rancho_layout("B", "02_Amenities_Pool_Ranchos")
posts_in_water("B", "02_Amenities_Pool_Ranchos")
amen("B", "02_Amenities_Pool_Ranchos")
amen("B", "03_Amenities_Gym_Cowork_DogPark")
rg = bpy.data.objects.get("ROOF_G_R10")
if rg:
    P("B_GREENROOF mats=%s" % [s.name for s in rg.material_slots if s])
dump_cams("B")
print("\n".join(out))
