# hu_a_probe.py — API surface probe for Blender 5.3 (headless). Scratch file.
import bpy, sys
print("[PROBE] version:", bpy.app.version_string, bpy.app.version)
print("[PROBE] platform:", sys.platform)

# ---- view transform options
vs = bpy.context.scene.view_settings
print("[PROBE] view_transform items:", [i.identifier for i in vs.bl_rna.properties['view_transform'].enum_items])
print("[PROBE] current view_transform:", vs.view_transform)

# ---- sky texture node
w = bpy.data.worlds.new("probe")
bpy.context.scene.world = w
w.use_nodes = True
nt = w.node_tree
sky = nt.nodes.new('ShaderNodeTexSky')
print("[PROBE] sky node ok, type:", sky.bl_idname)
try:
    print("[PROBE] sky_type items:", [i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items])
except Exception as e:
    print("[PROBE] sky_type enum FAIL:", e)
for attr in ('sky_type', 'sun_disc', 'sun_elevation', 'sun_rotation', 'altitude',
             'air_density', 'dust_density', 'aerosol_density', 'ozone_density',
             'sun_intensity', 'sun_size', 'sun_size_factor', 'turidity', 'strength'):
    print(f"[PROBE] sky.{attr}:", hasattr(sky, attr), getattr(sky, attr, None))

# ---- cycles / optix
scn = bpy.context.scene
scn.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons.get('cycles')
print("[PROBE] cycles addon:", prefs is not None)
if prefs:
    cp = prefs.preferences
    try:
        print("[PROBE] compute_device_type items:", [i.identifier for i in cp.bl_rna.properties['compute_device_type'].enum_items])
        cp.compute_device_type = 'OPTIX'
        print("[PROBE] set OPTIX ok")
    except Exception as e:
        print("[PROBE] OPTIX set FAIL:", e)
    cp.get_devices() if hasattr(cp, 'get_devices') else None
    try:
        devs = cp.devices
        print("[PROBE] devices:", [(d.name, d.type, d.use) for d in devs])
    except Exception as e:
        print("[PROBE] devices FAIL:", e)
    print("[PROBE] cycles.device items:", [i.identifier for i in scn.cycles.bl_rna.properties['device'].enum_items])

# ---- cycles sample props
for attr in ('samples', 'use_denoising', 'denoiser', 'denoising_use_gpu',
             'use_adaptive_sampling', 'sample_clamp_indirect', 'max_bounces',
             'caustics_reflective', 'caustics_refractive'):
    print(f"[PROBE] cycles.{attr}:", hasattr(scn.cycles, attr), getattr(scn.cycles, attr, None))

# ---- boolean modifier material_mode
ob = bpy.data.objects.new("p", bpy.data.meshes.new("p"))
bpy.context.scene.collection.objects.link(ob)
mod = ob.modifiers.new("m", 'BOOLEAN')
print("[PROBE] boolean material_mode items:", [i.identifier for i in mod.bl_rna.properties['material_mode'].enum_items])
print("[PROBE] boolean material_mode default:", mod.material_mode)
scn.render.resolution_x = 1920
scn.render.resolution_y = 1080
scn.render.resolution_percentage = 100
print("[PROBE] res props ok")
print("[PROBE] DONE")
