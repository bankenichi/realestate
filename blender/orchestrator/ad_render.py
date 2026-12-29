# ad_render.py - ART DIRECTOR replacement #2: ad_* review renders only.
# Never saves the .blend (masters stay untouched). Refuses non-ad_* output names.
import bpy, os, math, time
from mathutils import Vector

ROOT = r"C:\Users\kenic\Documents\realestate"
OUT = os.path.join(ROOT, "renders", "preview")
SITE = os.environ.get("AD_SITE", "B").upper()
DEV = "CPU"

def hexrgb(h):
    h = h.lstrip("#")
    def f(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i+2], 16)) for i in (0, 2, 4))

def setup(scene):
    scene.render.engine = "CYCLES"
    c = scene.cycles
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "None"
    except Exception as e:
        print("AD_CMT_WARN", e, flush=True)
    global DEV
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = "OPTIX"
        try:
            p.get_devices()
        except Exception:
            p.refresh_devices()
        n = 0
        for d in p.devices:
            d.use = (d.type == "OPTIX")
            if d.type == "OPTIX":
                n += 1
        if n:
            c.device = "GPU"
            DEV = "OPTIX"
        else:
            print("AD_NO_OPTIX_DEVICE", flush=True)
    except Exception as e:
        print("AD_GPU_FAIL", e, flush=True)
    c.samples = 32 if DEV == "CPU" else 64
    print("AD_DEVICE", DEV, "samples", c.samples, flush=True)

def sun(preset, cam_az):
    el, azr, en, hx = preset
    old = bpy.data.objects.get("AD_SUN")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    L = bpy.data.lights.new("AD_SUN", "SUN")
    L.energy = en
    L.color = hexrgb(hx)
    L.angle = math.radians(0.53)
    o = bpy.data.objects.new("AD_SUN", L)
    bpy.context.scene.collection.objects.link(o)
    phi = math.radians(cam_az + 180 + azr)  # sun behind camera, three-quarter key
    e = math.radians(el)
    s = Vector((math.cos(e) * math.cos(phi), math.cos(e) * math.sin(phi), math.sin(e)))
    o.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler()

def cam(name, loc, tgt, lens):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    D = bpy.data.cameras.new(name)
    D.lens = lens
    D.clip_end = 3000.0
    o = bpy.data.objects.new(name, D)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return math.degrees(math.atan2(d.y, d.x))

CRISP = (58, 40, 4.0, "FFF3E0")
GOLD = (11, 115, 2.0, "FF8F4D")
SHOTS = {
    "B": [("ad_b_facade_north", (21, 67.5, 1.7), (21, 57, 2.6), 28, CRISP),
          ("ad_b_aerial", (80, -191, 190), (80, 35, 0), 50, CRISP)],
    "A": [("ad_a_deck", (78.0, 57.5, 0.55), (30.0, 57.5, 0.06), 35, GOLD),
          ("ad_a_aerial", (75, -186, 190), (75, 40, 0), 50, CRISP)],
}

def main():
    os.makedirs(OUT, exist_ok=True)
    sc = bpy.context.scene
    setup(sc)
    if not bpy.data.worlds:
        w = bpy.data.worlds.get("AD_WORLD") or bpy.data.worlds.new("AD_WORLD")
        sc.world = w
        w.use_nodes = True
        bg = w.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.55, 0.7, 0.95, 1.0)
            bg.inputs[1].default_value = 0.5
    for ob in list(bpy.data.objects):
        if ob.type == "LIGHT" and ob.name != "AD_SUN":
            ob.hide_render = True
    for name, loc, tgt, lens, preset in SHOTS[SITE]:
        assert name.startswith("ad_"), name
        out = os.path.join(OUT, name + ".png")
        az = cam("AD_CAM_" + name, loc, tgt, lens)
        sun(preset, az)
        sc.render.filepath = out
        t0 = time.time()
        try:
            bpy.ops.render.render(write_still=True)
            if not os.path.exists(out):
                cand = [f for f in os.listdir(OUT)
                        if f.startswith(name) and f != os.path.basename(out)
                        and os.path.getmtime(os.path.join(OUT, f)) >= t0 - 2]
                if cand:
                    os.replace(os.path.join(OUT, cand[0]), out)
            print("AD_RENDER_DONE name=%s device=%s samples=%d secs=%.1f"
                  % (name, DEV, sc.cycles.samples, time.time() - t0), flush=True)
        except Exception as e:
            print("AD_RENDER_FAIL name=%s err=%r" % (name, e), flush=True)
    print("AD_RENDER_ALL_DONE site=%s" % SITE, flush=True)

main()

