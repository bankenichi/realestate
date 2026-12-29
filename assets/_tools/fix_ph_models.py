"""Fix Poly Haven model fetching: resolve glTF image URIs through the files
endpoint URL map instead of the (nonexistent) relative textures/ path.
Also measures HDRI pixel dims via headless Blender and patches fetch_results.json.
"""
import base64
import copy
import json
import os
import re
import struct
import time
import urllib.request

ROOT = r"C:\Users\kenic\Documents\realestate"
CC0 = os.path.join(ROOT, "assets", "cc0")
TOOLS = os.path.join(ROOT, "assets", "_tools")
TODAY = "2026-12-27"
UA = {"User-Agent": "realestate-asset-sourcer/1.0"}
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"

results = json.load(open(os.path.join(TOOLS, "fetch_results.json"), encoding="utf-8"))


def log(msg):
    print(msg, flush=True)


def http_get(url, timeout=180):
    last = None
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            if attempt == 0:
                time.sleep(3)
    raise RuntimeError(f"GET failed twice: {url} :: {last}")


def http_json(url):
    return json.loads(http_get(url).decode())


def validate_file(path, fmt):
    size = os.path.getsize(path)
    ok = size > 0
    if ok:
        with open(path, "rb") as f:
            head = f.read(16)
        ok = head[:4] == b"glTF" and struct.unpack("<I", head[4:8])[0] == 2 if fmt == "glb" \
            else head[:7] == b"BLENDER"
    return {"size_bytes": size, "magic_ok": bool(ok), "dims": None}


def count_tris(g):
    total = 0

    def walk(ni):
        nonlocal total
        node = g["nodes"][ni]
        if "mesh" in node:
            for prim in g["meshes"][node["mesh"]]["primitives"]:
                if "indices" in prim:
                    total += g["accessors"][prim["indices"]]["count"] // 3
                else:
                    total += g["accessors"][prim["attributes"]["POSITION"]]["count"] // 3
        for c in node.get("children", []):
            walk(c)

    scene = g.get("scenes", [{}])[g.get("scene", 0)]
    for n in scene.get("nodes", []):
        walk(n)
    return total


def pack_glb(g, bin_data, image_bytes):
    g = copy.deepcopy(g)
    for img in g.get("images", []):
        uri = img.pop("uri", None)
        raw = image_bytes[uri]
        mime = img.get("mimeType", "image/jpeg")
        img["uri"] = f"data:{mime};base64,{base64.b64encode(raw).decode()}"
    for buf in g.get("buffers", []):
        buf.pop("uri", None)
    jb = json.dumps(g, separators=(",", ":")).encode()
    jb += b" " * ((4 - len(jb) % 4) % 4)
    bp = bin_data + b"\x00" * ((4 - len(bin_data) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(bp)
    out = struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(jb), 0x4E4F534A) + jb
    out += struct.pack("<II", len(bp), 0x004E4942) + bp
    return out


SKIP_KEYS = {"blend", "gltf", "fbx", "usd", "mtlx", "obj"}


ALIAS = {"diff": "Diffuse", "nor_gl": "nor_gl", "nor_dx": "nor_dx", "arm": "arm",
         "rough": "Rough", "ao": "AO", "metal": "Metal", "alpha": "Alpha",
         "disp": "Displacement", "mask": "Mask", "bump": "Bump", "spec": "spec"}


def resolve_image_url(d_files, mid, uri):
    """Map a glTF image uri (textures/<mid>_<token>_<res>.<ext>) to a real CDN url.

    Exact parse: filename is '<mid>_<token>_<res>.<ext>'; token maps to the
    files-endpoint map key via ALIAS. Fallback: the standard texture URL
    pattern 'Models/jpg/<res>/<mid>/<filename>'.
    """
    fname = uri.rsplit("/", 1)[-1]
    base, ext = fname.rsplit(".", 1)
    rest = base[len(mid) + 1:] if base.startswith(mid + "_") else base
    m = re.match(r"(.+)_(\d+k)$", rest)
    token, res = (m.group(1), m.group(2)) if m else (rest, None)
    key = ALIAS.get(token)
    if key is None:
        for k in d_files:
            if k.lower() not in SKIP_KEYS and k.lower() == token.lower():
                key = k
                break
    node = None
    if key and key in d_files:
        rd = d_files[key]
        for r2 in ([res] if res else []) + ["2k", "1k", "4k"]:
            if r2 in rd:
                for fmt in ([ext] if ext else []) + ["jpg", "png", "exr"]:
                    if fmt in rd[r2]:
                        node = rd[r2][fmt]
                        break
            if node:
                break
    if node:
        return node["url"], key
    guess = f"https://dl.polyhaven.org/file/ph-assets/Models/jpg/{res or '2k'}/{mid}/{fname}"
    return guess, key or token


PH_MODELS = {
    "potted_plant_04": "potted succulent plant (interior styling)",
    "calathea_orbifolia_01": "tropical calathea foliage plant (interior/patio styling)",
    "anthurium_botany_01": "tropical anthurium plant (interior styling)",
    "fern_02": "fern (shaded exterior/interior accents)",
    "shrub_03": "outdoor shrub (landscape planting)",
    "planter_box_01": "modern planter box with plants (terrace/balcony styling)",
}

new_models = []
errors = []
for mid, use in PH_MODELS.items():
    log(f"[model:ph] {mid}")
    try:
        d = http_json(f"https://api.polyhaven.com/files/{mid}")
        gltf_url = d["gltf"]["2k"]["gltf"]["url"]
        g = json.loads(http_get(gltf_url).decode())
        bin_data = http_get(gltf_url.rsplit("/", 1)[0] + "/" + g["buffers"][0]["uri"])
        image_bytes = {}
        for img in g.get("images", []):
            uri = img["uri"]
            url, role = resolve_image_url(d, mid, uri)
            raw = http_get(url)
            image_bytes[uri] = raw
            log(f"  img {uri} -> {role} ({len(raw)/1e6:.2f}MB) via {url.rsplit('/',1)[-1]}")
        tris = count_tris(g)
        glb = pack_glb(g, bin_data, image_bytes)
        outdir = os.path.join(CC0, "models", mid)
        os.makedirs(outdir, exist_ok=True)
        glb_path = os.path.join(outdir, f"{mid}.glb")
        with open(glb_path, "wb") as f:
            f.write(glb)
        v = validate_file(glb_path, "glb")
        if not v["magic_ok"]:
            raise RuntimeError(f"GLB validation failed: {v}")
        notes = [f"triangles counted from glTF accessors: {tris}",
                 "GLB packed from Poly Haven .gltf + .bin + 2K textures (self-contained)",
                 "photoreal scan; use for Cycles renders"]
        blend_node = d.get("blend", {}).get("2k", {}).get("blend")
        extra = []
        if blend_node:
            bd = http_get(blend_node["url"])
            bpath = os.path.join(outdir, f"{mid}.blend")
            with open(bpath, "wb") as f:
                f.write(bd)
            bv = validate_file(bpath, "blend")
            extra.append(f"assets/cc0/models/{mid}/{mid}.blend")
            notes.append(f".blend source kept ({bv['size_bytes']/1e6:.2f}MB); its image textures are "
                         "not packed - relink to assets/cc0/textures/ maps or the glTF map URLs if editing in Blender")
        if tris > 50000:
            notes.append(f"WARNING: {tris} tris exceeds 50k budget - decimate before use")
        log(f"  {mid}.glb {v['size_bytes']/1e6:.2f}MB tris={tris}")
        new_models.append({
            "id": mid, "type": "model",
            "path": f"assets/cc0/models/{mid}/{mid}.glb",
            "license": "CC0",
            "source_url": f"https://polyhaven.com/a/{mid}",
            "downloaded": TODAY, "maps": [], "resolution": None,
            "triangles": tris, "intended_use": use,
            "validation": {"size_bytes": v["size_bytes"], "magic_ok": v["magic_ok"], "dims": None},
            "notes": "; ".join(notes),
            "extra_files": extra,
        })
    except Exception as e:  # noqa: BLE001
        errors.append({"stage": "model_ph", "id": mid, "error": str(e)})
        log(f"  FAILED: {e}")

# ---- HDRI dims via headless Blender ----
log("[hdri] measuring dims via Blender")
hdr_paths = [os.path.join(CC0, "hdris", f"{h['id']}.hdr") for h in results["hdris"]]
script = (
    "import bpy, json\n"
    "out = {}\n"
    + "".join(f"out[{json.dumps(p)}] = list(bpy.data.images.load(r'{p}').size)\n" for p in hdr_paths)
    + "print('HDRIDIMS ' + json.dumps(out))\n"
)
sfile = os.path.join(TOOLS, "hdri_dims.py")
with open(sfile, "w") as f:
    f.write(script)
import subprocess  # noqa: E402
proc = subprocess.run([BLENDER, "--background", "--python", sfile],
                      capture_output=True, text=True, timeout=300)
dims_map = {}
for line in proc.stdout.splitlines():
    if line.startswith("HDRIDIMS "):
        dims_map = json.loads(line[len("HDRIDIMS "):])
for h in results["hdris"]:
    p = os.path.join(ROOT, h["path"].replace("/", os.sep))
    d = dims_map.get(p)
    if d:
        h["validation"]["dims"] = f"{int(d[0])}x{int(d[1])}"
        h["resolution"] = f"{int(d[0])}x{int(d[1])} ({int(d[0])//1024}K .hdr, Radiance)"
        log(f"  {h['id']}: {h['validation']['dims']}")
    else:
        log(f"  {h['id']}: dims unavailable (blender stdout tail: {proc.stdout[-200:]!r})")

# ---- merge into results ----
results["models"] = new_models + [m for m in results["models"] if m["type"] == "model"
                                  and not m["id"].startswith(tuple(PH_MODELS))]
old_errs = [e for e in results["errors"] if e.get("stage") != "model_ph"]
results["errors"] = old_errs + errors
with open(os.path.join(TOOLS, "fetch_results.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, indent=1)
os.remove(sfile)

log(f"\nDONE: ph_models={len(new_models)}/6 errors={len(errors)}")
for e in errors:
    log(f"  ERROR {e}")
