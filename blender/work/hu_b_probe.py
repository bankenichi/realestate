# Probe 7: zoom render of the stem/bar junction (north-up, tight frame).
import bpy
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath=r"C:\Users\kenic\Documents\realestate\blender\work\hu_b.blend")
sc = bpy.context.scene
cam = bpy.data.objects["HUB_CAM_PLAN_U"]
cam.location = (3.95, 7.90, 5.0)
cam.rotation_euler = (0.0, 0.0, 0.0)   # north-up, straight down
cam.data.lens = 35.0
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 4.5             # 4.5 m wide frame centred on the junction
sc.camera = cam
sc.render.resolution_x = 900
sc.render.resolution_y = 700
sc.cycles.samples = 16
sc.render.filepath = r"C:\Users\kenic\Documents\realestate\renders\preview\hu_b_diag_zoom.png"
bpy.ops.render.render(write_still=True)
print("ZOOM_DONE")