# site_probe10.py — gate-3 Site B spine-garden geometry probe (READ-ONLY: opens blend, prints, never saves)
import bpy, sys, mathutils
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
path = argv[0] if argv else r"C:\Users\kenic\Documents\realestate\blender\master_opt_B_condo.blend"
bpy.ops.wm.open_mainfile(filepath=path)

def bb(ob):
    cs = [ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
    return (min(c.x for c in cs), max(c.x for c in cs),
            min(c.y for c in cs), max(c.y for c in cs),
            min(c.z for c in cs), max(c.z for c in cs))

def f(tag, ob):
    b = bb(ob)
    print("P10_%s %s %.2f/%.2f/%.2f/%.2f/z%.2f-%.2f" % (tag, ob.name, b[0], b[1], b[2], b[3], b[4], b[5]))

ge_s = ge_n = gard = 0
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    b = bb(ob)
    if ob.name.startswith("ROOF_"):
        f("ROOF", ob)
    elif ob.name.startswith(("U_M_", "U_N_")) and b[4] < 4.0:
        # row structure reaching into the garden-edge bands (y32.55-33.80 south edge / y43.20-44.45 north edge)
        if b[3] > 32.55 and b[2] < 33.80:
            ge_s += 1
            if ge_s <= 10:
                f("GE_S", ob)
        elif b[2] < 44.45 and b[3] > 43.20:
            ge_n += 1
            if ge_n <= 10:
                f("GE_N", ob)
    # ground-level occupants fully inside the clear garden band y33.6-43.4
    if b[2] >= 33.60 and b[3] <= 43.40 and b[4] < 0.60:
        gard += 1
        if gard <= 12:
            f("GARD", ob)
print("P10_COUNTS ge_s=%d ge_n=%d gard=%d" % (ge_s, ge_n, gard))
print("PROBE10_DONE")
