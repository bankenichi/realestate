# site_probe3.py - final gate-3 probe (A then B, one headless session). READ-ONLY: never saves.
import bpy, math
from collections import Counter
from mathutils import Vector

def wb(ob):
    c=[ob.matrix_world@v.co for v in ob.data.vertices]
    xs=[p.x for p in c]; ys=[p.y for p in c]; zs=[p.z for p in c]
    return (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs))
def f(b): return "%.1f/%.1f/%.1f/%.1f/z%.2f-%.2f"%b
def hexc(c): return "#%02X%02X%02X"%(int(round(max(0,min(1,c[0]))*255)),int(round(max(0,min(1,c[1]))*255)),int(round(max(0,min(1,c[2]))*255)))
def P(s): print(s, flush=True)

def mats(tag):
    rows=[]
    for m in bpy.data.materials:
        hx=None
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    hx=hexc(n.inputs['Base Color'].default_value[:3]); break
        if hx is None:
            try: hx=hexc(m.diffuse_color[:3])
            except Exception: pass
        rows.append("%s=%s"%(m.name,hx or "?"))
    P("%s_MATS n=%d %s"%(tag,len(rows)," ".join(sorted(rows))))

def world_lights(tag):
    w=bpy.context.scene.world; wt="none"
    if w and w.use_nodes: wt=",".join(n.type for n in w.node_tree.nodes) or "empty"
    P("%s_WORLD nodes=%s"%(tag,wt))
    for ob in bpy.data.collections["06_Lighting_Cameras"].objects:
        if ob.type=='LIGHT':
            d=ob.matrix_world.to_quaternion()@Vector((0,0,-1))
            el=math.degrees(math.asin(max(-1,min(1,-d.z))))
            col=hexc(ob.data.color[:3]) if getattr(ob.data,'color',None) else "?"
            P("%s_LIGHT %s %s E=%.2f %s dir=(%.2f,%.2f,%.2f) elev=%.1f"%(tag,ob.name,ob.data.type,ob.data.energy,col,d.x,d.y,d.z,el))
    sc=bpy.context.scene
    P("%s_RENDER engine=%s %dx%d vt=%s exp=%.2f"%(tag,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.view_settings.view_transform,sc.view_settings.exposure))

def cams(tag):
    for ob in bpy.data.collections["06_Lighting_Cameras"].objects:
        if ob.type=='CAMERA':
            p=ob.matrix_world.translation
            d=ob.matrix_world.to_quaternion()@Vector((0,0,-1))
            dep=math.degrees(math.asin(max(-1,min(1,-d.z))))
            P("%s_CAM %s pos=(%.1f,%.1f,%.1f) lens=%.0f dip=%.1f"%(tag,ob.name,p.x,p.y,p.z,ob.data.lens,dep))

def grid(tag,x0,x1,y0,y1,step,bldgpref):
    dg=bpy.context.evaluated_depsgraph_get()
    cnt=Counter(); zmin=99; zmax=-99; n=0
    x=x0+step/2
    while x<x1:
        y=y0+step/2
        while y<y1:
            hit,loc,nor,idx,ob,mx=bpy.context.scene.ray_cast(dg,Vector((x,y,80.0)),Vector((0,0,-1)))
            if hit and ob and ob.type=='MESH':
                nm=ob.name.upper()
                mat=None
                for s in ob.material_slots:
                    if s and s.material: mat=s.material.name; break
                if nm.startswith(bldgpref) or (mat and mat.startswith("M_STUCCO")): cls="bldg"
                elif mat=="M_GRASS": cls="green"
                elif mat in ("M_ASPHALT","M_PAVING","M_WHITE_LINE","M_CONCRETE"): cls="paved"
                elif mat and "WATER" in mat: cls="water"
                else: cls="other:"+(mat or nm)
                cnt[cls]+=1; n+=1
                if cls=="green":
                    zmin=min(zmin,loc.z); zmax=max(zmax,loc.z)
            y+=step
        x+=step
    P("%s_GRID n=%d %s greenz=%.2f..%.2f"%(tag,n,dict(cnt.most_common()),zmin,zmax))

def treesp(tag,names):
    cs=[]
    for nm in names:
        ob=bpy.data.objects.get(nm)
        if ob: b=wb(ob); cs.append(((b[0]+b[1])/2,(b[2]+b[3])/2))
    ds=[]
    for i in range(len(cs)):
        best=999
        for j in range(len(cs)):
            if i!=j:
                d=math.hypot(cs[i][0]-cs[j][0],cs[i][1]-cs[j][1])
                if d<best: best=d
        if best<999: ds.append(best)
    ds.sort()
    if ds:
        med=ds[len(ds)//2]
        P("%s_TREES n=%d nn min=%.1f med=%.1f max=%.1f"%(tag,len(cs),ds[0],med,ds[-1]))

# ================= SITE A =================
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\kenic\Documents\realestate\blender\master_opt_A_apartments.blend")
mats("A"); world_lights("A"); cams("A")
col=bpy.data.collections["01_Parking_Allocation"]
odd=[ob.name for ob in col.objects if not ob.name.startswith(("PK_","RAMPS_","CORE_","GVR_"))]
P("A_COL01_ODD %s"%odd)
stripes=[ob for ob in col.objects if any(s and s.name=="M_WHITE_LINE" for s in ob.material_slots)]
for s in stripes[:1]+stripes[50:51]:
    b=wb(s); P("A_STRIPE %s %s dx=%.2f dy=%.2f dz=%.2f parent=%s"%(s.name,f(b),b[1]-b[0],b[3]-b[2],b[5]-b[4],s.parent.name if s.parent else "-"))
pk=sorted([(wb(ob)[4],wb(ob)[5],ob.name) for ob in col.objects if ob.name.startswith("PK_DECK")])
P("A_PKDECK %s"%["%s z%.2f-%.2f"%(n,z0,z1) for z0,z1,n in pk])
gvr=[(ob.name,f(wb(ob))) for ob in col.objects if ob.name.startswith("GVR")]
P("A_GVR %s"%gvr)
hi=sorted(((wb(ob)[5],ob.name) for ob in bpy.context.scene.objects if ob.type=='MESH' and wb(ob)[5]>15.05),reverse=True)
P("A_OVER15_FULL %s"%hi)
walk=[ob.name for ob in bpy.context.scene.objects if ob.type=='MESH' and any(k in ob.name.upper() for k in ("WALK","PATH","COVE","PERGOLA","ARCADE","COLONNADE")) and "TREE" not in ob.name.upper()]
P("A_WALKWAY_NAMES %s"%walk)
deckish=[ob.name for ob in bpy.context.scene.objects if "DECK" in ob.name.upper() and not ob.name.startswith("PK_")]
P("A_DECK_NAMES %s"%deckish)
fence=[ob.name for ob in bpy.context.scene.objects if "FENCE" in ob.name.upper()]
P("A_FENCE %s"%fence)
hero=[ob.name for ob in bpy.context.scene.objects if "HERO" in ob.name.upper()]
P("A_HERO %s"%hero)
p0=bpy.data.objects.get("AM_RANCHO0_POST0")
if p0: P("A_POST0 %s"%f(wb(p0)))
tc=[ob.name for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if ob.name.startswith("TREE_CANOPY")]
tcen=[((wb(bpy.data.objects[n])[0]+wb(bpy.data.objects[n])[1])/2,(wb(bpy.data.objects[n])[2]+wb(bpy.data.objects[n])[3])/2) for n in tc]
P("A_TREECAN n=%d first=%s"%(len(tc),[(round(a,1),round(b,1)) for a,b in tcen[:8]]))
grid("A",0,150,0,80,1.0,("BLK","CORE","AM_GYM","AM_COWORK","PK_DECK","RAMPS","TOWER"))
# ================= SITE B =================
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\kenic\Documents\realestate\blender\master_opt_B_condo.blend")
mats("B"); world_lights("B"); cams("B")
col=bpy.data.collections["01_Parking_Allocation"]
P("A0_B_COL01 n=%d"%len(col.objects))
odd=[ob.name for ob in col.objects if not ob.name.startswith(("U_","RD_","WKW_","SPN_","TREE","CAN_","BENCH"))]
P("B_COL01_ODD %s"%odd[:30])
doors=[ob for ob in bpy.context.scene.objects if "DOOR" in ob.name.upper()]
P("B_DOORS n=%d"%len(doors))
for d in doors[:2]:
    b=wb(d); P("B_DOOR %s %s dx=%.2f dz=%.2f"%(d.name,f(b),b[1]-b[0],b[5]-b[4]))
apr=[ob.name for ob in bpy.context.scene.objects if "APRON" in ob.name.upper()]
P("B_APRON n=%d"%len(apr))
vs=[ob for ob in bpy.context.scene.objects if ("VISIT" in ob.name.upper() or "ADA" in ob.name.upper())]
P("B_VISADA n=%d %s"%(len(vs),[(ob.name,f(wb(ob))) for ob in vs[:8]]))
rd=[(ob.name,f(wb(ob))) for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if ob.name.startswith("RD_")]
P("B_ROADS %s"%rd)
conn=[ob.name for ob in bpy.context.scene.objects if ob.name.upper().startswith(("CONN","SPNC"))]
P("B_CONN %s"%conn)
tc=[ob.name for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if ob.name.startswith("TREE_CANOPY")]
treesp("B",tc)
fence=[ob.name for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if "FENCE" in ob.name.upper()]
P("B_FENCE %s"%fence)
hero=[ob.name for ob in bpy.data.collections["04_Buildings_Shells_Instanced"].objects if "HERO" in ob.name.upper()]
P("B_HERO04 %s"%hero)
spn=[ob.name for ob in bpy.data.collections["00_Site_Terrain_Roads"].objects if ob.name.startswith(("SPN_TREE","SPN_CAN"))]
treesp("B_SPN",spn)
grid("B",0,160,0,70,1.0,("U_","PARA","ROOF","AM_GYM","AM_COWORK"))
print("PROBE3_DONE", flush=True)
