import bpy, sys
from mathutils import Vector

path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=path)

def bb(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))

def ctr(t):
    return ((t[0] + t[1]) / 2, (t[2] + t[3]) / 2)

meshes = [ob for ob in bpy.data.objects if ob.type == 'MESH']
cans = sorted([o for o in meshes if 'TREE_CANOPY' in o.name.upper()], key=lambda o: o.name)
trunks = [o for o in meshes if 'TREE_TRUNK' in o.name.upper()]
tb_map = [(o.name, bb(o)) for o in trunks]
print('P8_SITE cans=%d trunks=%d' % (len(cans), len(trunks)))

float_n = 0; bury_n = 0; nopair = 0; gaps = []
for c in cans:
    cb = bb(c); cx, cy = ctr(cb)
    best = None
    for tn, tb in tb_map:
        tx, ty = ctr(tb)
        if abs(tx - cx) < 0.6 and abs(ty - cy) < 0.6 and tb[5] >= cb[4] - 1.0:
            best = (tn, tb); break
    if best is None:
        nopair += 1
        print('P8_NOPAIR', c.name, '(%.1f,%.1f) z%.2f-%.2f NO_TRUNK_WITHIN_0.6' % (cx, cy, cb[4], cb[5]))
        continue
    tn, tb = best
    gap = cb[4] - tb[5]
    gaps.append(gap)
    tx, ty = ctr(tb)
    tag = ''
    if gap > 0.05:
        float_n += 1; tag += 'FLOAT'
    if -tb[4] > 0.05:
        bury_n += 1; tag += ' BURY%.2f' % (-tb[4])
    print('P8_PAIR', c.name, '(%.1f,%.1f) z%.2f-%.2f' % (cx, cy, cb[4], cb[5]),
          tn, '(%.1f,%.1f) z%.2f-%.2f' % (tx, ty, tb[4], tb[5]),
          'gap=%.2f' % gap, tag)
print('P8_SUMMARY floating=%d buried=%d nopair=%d' % (float_n, bury_n, nopair))
if gaps:
    g = sorted(gaps)
    print('P8_GAPS min=%.2f med=%.2f max=%.2f n=%d' % (g[0], g[len(g) // 2], g[-1], len(g)))
print('PROBE8_DONE')
