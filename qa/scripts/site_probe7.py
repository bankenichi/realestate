import bpy, sys
from mathutils import Vector

path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=path)

def bb(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def fmt(t):
    return '/'.join('%.2f' % v for v in t)

# 1) every tree-ish mesh object: name, bbox
groups = {}
for ob in bpy.data.objects:
    if ob.type != 'MESH':
        continue
    n = ob.name.upper()
    if not any(k in n for k in ('TRE', 'TRUNK', 'CANOP', 'SPN_', 'PLANT')):
        continue
    key = n.split('_')[0] + '_' + (n.split('_')[1] if '_' in n else '')
    groups.setdefault(key, []).append(ob)

for k in sorted(groups):
    obs = groups[k]
    print('P7_GRP', k, 'n=%d' % len(obs))
    for ob in obs[:3]:
        print('P7_EX', ob.name, fmt(bb(ob)))

# 2) trunk presence under street canopies: for each TREE_CANOPY, any mesh object
#    whose xy-center is within 0.5 m and z-max <= canopy z-min + 0.05?
cans = [ob for ob in bpy.data.objects if ob.type == 'MESH' and 'TREE_CANOPY' in ob.name.upper()]
print('P7_CANS n=%d' % len(cans))
meshes = [ob for ob in bpy.data.objects if ob.type == 'MESH']
for ob in cans[:4]:
    c = bb(ob)
    cx, cy = (c[0] + c[1]) / 2, (c[2] + c[3]) / 2
    near = [o.name for o in meshes if o is not ob
            and abs((bb(o)[0] + bb(o)[1]) / 2 - cx) < 0.6
            and abs((bb(o)[2] + bb(o)[3]) / 2 - cy) < 0.6
            and bb(o)[4] < c[4] + 0.05]
    print('P7_CAN', ob.name, fmt(c), 'trunks_under=%s' % near)

# 3) what stands in the N-S connector strip x76-84, y14-69 (above z0.3)?
strip = []
for ob in meshes:
    c = bb(ob)
    cx, cy = (c[0] + c[1]) / 2, (c[2] + c[3]) / 2
    if 76.0 <= cx <= 84.0 and 14.0 <= cy <= 69.0 and c[4] > 0.3:
        strip.append((ob.name, fmt(c)))
print('P7_CONNECTOR_OBSTACLES n=%d' % len(strip))
for s in strip[:12]:
    print('P7_CO', s[0], s[1])

# 4) street canopy xy layout (first 8 sorted by x then y)
pts = sorted((round((bb(o)[0] + bb(o)[1]) / 2, 1), round((bb(o)[2] + bb(o)[3]) / 2, 1)) for o in cans)
print('P7_CAN_POS', pts[:10])
print('PROBE7_DONE')
