import bpy, sys
from mathutils import Vector

path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=path)

def bb(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))

hits = []
for ob in bpy.data.objects:
    if ob.type != 'MESH':
        continue
    c = bb(ob)
    # ground-level objects whose footprint intersects the connector strip
    if c[1] >= 76.0 and c[0] <= 84.0 and c[3] >= 14.0 and c[2] <= 69.0 and c[5] <= 0.6:
        hits.append((ob.name, '/'.join('%.2f' % v for v in c)))
print('P9_GROUND_STRIP n=%d' % len(hits))
for h in sorted(hits)[:24]:
    print('P9_GS', h[0], h[1])
print('PROBE9_DONE')
