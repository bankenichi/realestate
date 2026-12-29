# site_probe4.py - final compact QA probe (read-only; never saves). Args: blend path.
import sys
import bpy
path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)
sc = bpy.context.scene
P = print

def bbox(ob):
    xs = [ (ob.matrix_world @ v.co).x for v in ob.data.vertices ] if ob.type=='MESH' else []
    ys = [ (ob.matrix_world @ v.co).y for v in ob.data.vertices ] if ob.type=='MESH' else []
    zs = [ (ob.matrix_world @ v.co).z for v in ob.data.vertices ] if ob.type=='MESH' else []
    return (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)) if xs else None

tag = "B" if "_B_" in path or path.endswith("B_condo.blend") else "A"
if tag == "A":
    roads = [o for o in sc.objects if o.name.startswith("RD_") or "ROAD" in o.name.upper() or "LANE" in o.name.upper()]
    for o in roads[:14]:
        b = bbox(o); P("A_RD %s %s" % (o.name, ["%.1f"%v for v in b] if b else o.type))
    sw = [o for o in sc.objects if "WALK" in o.name.upper() or "SIDEW" in o.name.upper() or "PATH" in o.name.upper()]
    for o in sw[:10]:
        b = bbox(o); P("A_SW %s %s" % (o.name, ["%.1f"%v for v in b] if b else o.type))
    fac = {}
    for o in sc.objects:
        if o.name.startswith("FAC_"):
            k = o.name.split("_")[1] if len(o.name.split("_"))>1 else o.name
            fac[k] = fac.get(k,0)+1
    P("A_FAC_HIST %s" % sorted(fac.items()))
    pk = [o for o in sc.objects if o.name.startswith("AM_POOLDECK")]
    tot = 0.0
    for o in pk:
        b = bbox(o)
        if b: tot += (b[1]-b[0])*(b[3]-b[2])
    P("A_POOLDECK n=%d area=%.1f" % (len(pk), tot))
    bl = [o for o in sc.objects if o.name in ("BLK1_PARA0","BLK1_TOWER","BLK1_TOWERCAP")]
    for o in bl:
        b = bbox(o); P("A_H %s z=%.2f-%.2f" % (o.name, b[4], b[5]))
else:
    door = [m for m in bpy.data.meshes if any(s and s.name=="M_GARAGE_DOOR" for s in m.materials)]
    for m in door:
        users = [o.name for o in sc.objects if o.type=='MESH' and o.data==m]
        P("B_GDMESH %s users=%d first=%s" % (m.name, len(users), users[0] if users else "-"))
    for nm in ("TREE0","CAN0","TREE1","CAN1","BENCH0"):
        o = next((x for x in sc.objects if x.name.startswith(nm+"_")), None)
        if o:
            b = bbox(o); P("B_SPNDIM %s z=%.2f-%.2f xy=%.2fx%.2f" % (o.name, b[4], b[5], b[1]-b[0], b[3]-b[2]))
    for nm in ("PK_VIS_0","PK_ADA_0"):
        o = sc.objects.get(nm)
        if o:
            b = bbox(o); P("B_STALL %s %.2fx%.2f" % (nm, b[1]-b[0], b[3]-b[2]))
P("PROBE4_DONE")