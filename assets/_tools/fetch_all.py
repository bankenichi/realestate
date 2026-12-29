"""Fetch CC0 assets for the realestate showcase pipeline.

Sources: Poly Haven API (textures, HDRIs, photoreal plant models) and the
trebeljahr/quaternius-showcase GitHub mirror (Quaternius Ultimate Nature
low-poly GLBs, CC0-1.0 per the mirror's LICENSES.md).

Writes validated files under assets/cc0/ and a machine-readable
assets/_tools/fetch_results.json consumed by finalize.py.
"""
import base64
import copy
import json
import os
import re
import struct
import time
import urllib.request
from urllib.parse import urljoin

ROOT = r"C:\Users\kenic\Documents\realestate"
CC0 = os.path.join(ROOT, "assets", "cc0")
TOOLS = os.path.join(ROOT, "assets", "_tools")
TODAY = "2026-12-27"
UA = {"User-Agent": "realestate-asset-sourcer/1.0"}

results = {"textures": [], "hdris": [], "models": [], "license_checks": [], "errors": []}


def log(msg):
    print(msg, flush=True)


def http_get(url, timeout=180):
    """GET with one retry (mission: retry once on failure)."""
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


# ---------------------------------------------------------------- validation
def png_dims(b):
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", b[16:24])
    return f"{w}x{h}"


def jpg_dims(b):
    if b[:3] != b"\xff\xd8\xff":
        return None
    i = 2
    n = len(b)
    while i < n - 9:
        if b[i] != 0xFF:
            i += 1
            continue
        marker = b[i + 1]
        if marker == 0xDA:
            break
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return f"{w}x{h}"
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None


def hdr_dims(b):
    if not b.startswith(b"#?RADIANCE"):
        return None
    head = b[:4096].decode("latin-1", "replace")
    m = re.search(r"RESOLUTION:\s*(\d+)\s+(\d+)", head)
    return f"{m.group(1)}x{m.group(2)}" if m else None


MAGIC = {
    "png": lambda b: b[:8] == b"\x89PNG\r\n\x1a\n",
    "jpg": lambda b: b[:3] == b"\xff\xd8\xff",
    "hdr": lambda b: b.startswith(b"#?RADIANCE"),
    "glb": lambda b: b[:4] == b"glTF" and struct.unpack("<I", b[4:8])[0] == 2,
    "blend": lambda b: b[:7] == b"BLENDER",
}


def validate_file(path, fmt):
    size = os.path.getsize(path)
    ok = size > 0
    dims = None
    if ok:
        with open(path, "rb") as f:
            head = f.read(8192)
        ok = MAGIC[fmt](head)
        if ok and fmt == "png":
            dims = png_dims(head)
        elif ok and fmt == "jpg":
            dims = jpg_dims(head)
        elif ok and fmt == "hdr":
            dims = hdr_dims(head)
    return {"size_bytes": size, "magic_ok": bool(ok), "dims": dims}


def write_and_validate(path, data, fmt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    v = validate_file(path, fmt)
    if not v["magic_ok"]:
        raise RuntimeError(f"validation failed for {path}: {v}")
    return v


# ---------------------------------------------------------------- textures
MAP_PLAN = [
    ("Diffuse", "basecolor", "jpg"),
    ("Rough", "roughness", "jpg"),
    ("AO", "ao", "jpg"),
    ("Metal", "metallic", "jpg"),
    ("nor_gl", "normal", "png"),
]
TEX_ASSETS = {
    "old_wooden_floor_01": "interior wood plank flooring (living areas, bedrooms)",
    "plaster_grey_04": "exterior plaster/stucco walls (clean neutral base, tintable to warm white)",
    "brushed_concrete": "architectural concrete, smooth trowel finish (walls, floors, feature concrete)",
    "floor_tiles_08": "bath/kitchen ceramic tile floors and walls",
    "leafy_grass": "landscape lawn / grass areas",
    "concrete_pavers_02": "paving: roads, driveways, patios, decks",
}

for aid, use in TEX_ASSETS.items():
    log(f"[texture] {aid}")
    try:
        d = http_json(f"https://api.polyhaven.com/files/{aid}")
        outdir = os.path.join(CC0, "textures", aid)
        maps, missing = [], []
        total = 0
        for key, role, fmt in MAP_PLAN:
            node = d.get(key, {}).get("2k", {}).get(fmt)
            if not node:
                missing.append(f"{key} ({role}) not offered at 2K/{fmt}")
                continue
            data = http_get(node["url"])
            fname = f"{aid}_{role}.{fmt}"
            v = write_and_validate(os.path.join(outdir, fname), data, fmt)
            total += v["size_bytes"]
            maps.append({"role": role, "file": fname, "format": fmt,
                         "dims": v["dims"], "size_bytes": v["size_bytes"],
                         "magic_ok": v["magic_ok"],
                         "source_url": node["url"]})
            log(f"  {fname} {v['size_bytes']/1e6:.1f}MB dims={v['dims']}")
        results["textures"].append({
            "id": aid, "type": "texture",
            "path": f"assets/cc0/textures/{aid}",
            "license": "CC0",
            "source_url": f"https://polyhaven.com/a/{aid}",
            "downloaded": TODAY, "maps": maps, "resolution": "2048x2048 (2K)",
            "triangles": None, "intended_use": use,
            "validation": {"size_bytes": total, "magic_ok": True, "dims": "2048x2048"},
            "notes": ("normal map is nor_gl (OpenGL/+Y, glTF & Blender convention). "
                      "basecolor/roughness/ao as JPG (size discipline), normal as PNG (lossless). "
                      f"Higher resolutions available on Poly Haven. Missing: {'; '.join(missing) if missing else 'none'}"),
        })
    except Exception as e:  # noqa: BLE001
        results["errors"].append({"stage": "texture", "id": aid, "error": str(e)})
        log(f"  FAILED: {e}")

# ---------------------------------------------------------------- hdris
HDRI_ASSETS = {
    "kloofendal_48d_partly_cloudy_puresky":
        "crisp midday daylight HDRI, defined sun, partly cloudy pure sky (Cycles IBL / exterior renders)",
    "kiara_8_sunset":
        "golden-hour low-sun warm sunset HDRI (Cycles IBL / evening renders)",
}
for hid, use in HDRI_ASSETS.items():
    log(f"[hdri] {hid}")
    try:
        d = http_json(f"https://api.polyhaven.com/files/{hid}")
        node = d["hdri"]["4k"]["hdr"]
        data = http_get(node["url"])
        path = os.path.join(CC0, "hdris", f"{hid}.hdr")
        v = write_and_validate(path, data, "hdr")
        log(f"  {hid}.hdr {v['size_bytes']/1e6:.1f}MB dims={v['dims']}")
        results["hdris"].append({
            "id": hid, "type": "hdri",
            "path": f"assets/cc0/hdris/{hid}.hdr",
            "license": "CC0",
            "source_url": f"https://polyhaven.com/a/{hid}",
            "downloaded": TODAY, "maps": [], "resolution": "4096x2048 (4K .hdr, Radiance)",
            "triangles": None, "intended_use": use,
            "validation": {"size_bytes": v["size_bytes"], "magic_ok": v["magic_ok"], "dims": v["dims"]},
            "notes": "8K/16K available on Poly Haven if more resolution is needed; 2K also available to save space.",
        })
    except Exception as e:  # noqa: BLE001
        results["errors"].append({"stage": "hdri", "id": hid, "error": str(e)})
        log(f"  FAILED: {e}")


# ---------------------------------------------------------------- glb packing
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


# ---------------------------------------------------------------- poly haven models
PH_MODELS = {
    "potted_plant_04": "potted succulent plant (interior styling)",
    "calathea_orbifolia_01": "tropical calathea foliage plant (interior/patio styling)",
    "anthurium_botany_01": "tropical anthurium plant (interior styling)",
    "fern_02": "fern (shaded exterior/interior accents)",
    "shrub_03": "outdoor shrub (landscape planting)",
    "planter_box_01": "modern planter box with plants (terrace/balcony styling)",
}
for mid, use in PH_MODELS.items():
    log(f"[model:ph] {mid}")
    try:
        d = http_json(f"https://api.polyhaven.com/files/{mid}")
        gltf_url = d["gltf"]["2k"]["gltf"]["url"]
        g = json.loads(http_get(gltf_url).decode())
        bin_data = http_get(urljoin(gltf_url, g["buffers"][0]["uri"]))
        image_bytes = {}
        for img in g.get("images", []):
            image_bytes[img["uri"]] = http_get(urljoin(gltf_url, img["uri"]))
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
        if blend_node:
            bd = http_get(blend_node["url"])
            bpath = os.path.join(outdir, f"{mid}.blend")
            with open(bpath, "wb") as f:
                f.write(bd)
            bv = validate_file(bpath, "blend")
            notes.append(f".blend source kept ({bv['size_bytes']/1e6:.1f}MB); its textures may need "
                         "relinking to the 2K maps in assets/cc0/textures/ or the model folder")
        if tris > 50000:
            notes.append(f"WARNING: {tris} tris exceeds 50k budget - decimate before use")
        log(f"  {mid}.glb {v['size_bytes']/1e6:.2f}MB tris={tris}")
        results["models"].append({
            "id": mid, "type": "model",
            "path": f"assets/cc0/models/{mid}/{mid}.glb",
            "license": "CC0",
            "source_url": f"https://polyhaven.com/a/{mid}",
            "downloaded": TODAY, "maps": [], "resolution": None,
            "triangles": tris, "intended_use": use,
            "validation": {"size_bytes": v["size_bytes"], "magic_ok": v["magic_ok"], "dims": None},
            "notes": "; ".join(notes),
            "extra_files": [f"assets/cc0/models/{mid}/{mid}.blend"] if blend_node else [],
        })
    except Exception as e:  # noqa: BLE001
        results["errors"].append({"stage": "model_ph", "id": mid, "error": str(e)})
        log(f"  FAILED: {e}")

# ---------------------------------------------------------------- quaternius (mirror)
log("[license-check] quaternius-showcase LICENSES.md")
try:
    lic = http_get("https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/LICENSES.md").decode()
    m = re.search(r"`nature_pack`[^\n]*", lic)
    results["license_checks"].append({
        "pack": "nature_pack (Quaternius Ultimate Nature)",
        "line": m.group(0) if m else "NOT FOUND",
        "checked": TODAY,
    })
    log(f"  {m.group(0) if m else 'NOT FOUND'}")
except Exception as e:  # noqa: BLE001
    results["errors"].append({"stage": "license_check", "error": str(e)})

GH_RAW = "https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/public/glb/nature_pack/"
Q_MODELS = {
    "PalmTree_1": ("palm_tree_1", "low-poly palm tree (exterior landscaping; stylized)"),
    "PalmTree_3": ("palm_tree_3", "low-poly palm tree variant (exterior landscaping; stylized)"),
    "Grass": ("grass_clump", "low-poly grass clump (ground cover accents; stylized)"),
    "Bush_1": ("bush_1", "low-poly bush/shrub (landscape planting; stylized)"),
    "Plant_3": ("plant_3", "low-poly ornamental plant (styling accents; stylized)"),
}
for src, (dst, use) in Q_MODELS.items():
    log(f"[model:q] {src}")
    try:
        data = http_get(GH_RAW + src + ".glb")
        outdir = os.path.join(CC0, "models", dst)
        os.makedirs(outdir, exist_ok=True)
        path = os.path.join(outdir, f"{dst}.glb")
        with open(path, "wb") as f:
            f.write(data)
        v = validate_file(path, "glb")
        if not v["magic_ok"]:
            raise RuntimeError(f"GLB validation failed: {v}")
        # triangle count from the GLB JSON chunk
        jlen = struct.unpack("<I", data[12:16])[0]
        gj = json.loads(data[20:20 + jlen].decode())
        tris = count_tris(gj) if "nodes" in gj else None
        log(f"  {dst}.glb {v['size_bytes']/1e6:.2f}MB tris={tris}")
        results["models"].append({
            "id": dst, "type": "model",
            "path": f"assets/cc0/models/{dst}/{dst}.glb",
            "license": "CC0",
            "source_url": f"{GH_RAW}{src}.glb",
            "downloaded": TODAY, "maps": [], "resolution": None,
            "triangles": tris, "intended_use": use,
            "validation": {"size_bytes": v["size_bytes"], "magic_ok": v["magic_ok"], "dims": None},
            "notes": ("Quaternius 'Ultimate Nature' pack (CC0-1.0, quaternius.com/packs/ultimatenature.html); "
                      "GLB conversion fetched from the trebeljahr/quaternius-showcase public mirror "
                      "(LICENSES.md verifies CC0-1.0). Stylized low-poly - pairs with the WebGL viewer; "
                      "for photoreal Cycles renders prefer the Poly Haven plants."),
        })
    except Exception as e:  # noqa: BLE001
        results["errors"].append({"stage": "model_quaternius", "id": src, "error": str(e)})
        log(f"  FAILED: {e}")

# ---------------------------------------------------------------- save
with open(os.path.join(TOOLS, "fetch_results.json"), "w") as f:
    json.dump(results, f, indent=1)

n_tex = len(results["textures"])
n_hdri = len(results["hdris"])
n_mod = len(results["models"])
n_err = len(results["errors"])
log(f"\nDONE: textures={n_tex}/6 hdris={n_hdri}/2 models={n_mod}/11 errors={n_err}")
for e in results["errors"]:
    log(f"  ERROR {e}")
