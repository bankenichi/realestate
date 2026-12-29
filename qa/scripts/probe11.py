import bpy, sys
path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)

def wb(ob):
    mw = ob.matrix_world
    xs = []; ys = []; zs = []
    for c in ob.bound_box:
        v = mw @ __import__("mathutils").Vector(c)
        xs.append(v.x); ys.append(v.y); zs.append(v.z)
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)

def mats(ob):
    if ob.type != "MESH" or not ob.data.materials:
        return "-"
    return ",".join(m.name if m else "NONE" for m in ob.data.materials)

# 1) deck / lounger objects (structure_b.log KEYWORDS deck=4 lounger=5)
hits = [o for o in bpy.data.objects
        if any(k in o.name.upper() for k in ("DECK", "LOUNGER"))]
print("P11_DECK n=%d" % len(hits))
for o in sorted(hits, key=lambda o: o.name):
    b = wb(o)
    print("P11_D %s %.2f/%.2f/%.2f/%.2f/z%.2f-%.2f mats=%s" %
          (o.name, b[0], b[1], b[2], b[3], b[4], b[5], mats(o)))

# 2) garage-door instance widths (U_N_GARAGE users=40, one door per unit)
g = [o for o in bpy.data.objects if "GARAGE" in o.name.upper()]
print("P11_GARAGE n=%d" % len(g))
for o in sorted(g, key=lambda o: o.name)[:3]:
    b = wb(o)
    print("P11_G %s dx=%.2f dy=%.2f dz=%.2f" % (o.name, b[1]-b[0], b[3]-b[2], b[5]-b[4]))

# 3) WKW walkway strip role check (measure2.log B_WKW dx=1.40 dy=2.20)
w = bpy.data.objects.get("WKW_R10_00")
if w:
    b = wb(w)
    print("P11_WKW WKW_R10_00 %.2f/%.2f/%.2f/%.2f/z%.2f-%.2f mats=%s" %
          (b[0], b[1], b[2], b[3], b[4], b[5], mats(w)))

print("P11_DONE")
