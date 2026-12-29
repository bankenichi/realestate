# R14 probe1: GLB integrity post-patch (header/chunks/JSON validity, SHelf byte scan,
# node-name census, structural sanity). Read-only.
import json, struct, re, sys, pathlib

def probe(p):
    b = pathlib.Path(p).read_bytes()
    r = {"file": p, "size": len(b)}
    # header
    magic, ver, length = struct.unpack_from("<4sII", b, 0)
    r["magic"] = magic.decode(errors="replace")
    r["version"] = ver
    r["hdr_len"] = length
    r["len_ok"] = (length == len(b))
    off = 12
    chunks = []
    while off + 8 <= len(b):
        clen, ctype = struct.unpack_from("<I4s", b, off)
        chunks.append((off, clen, ctype.decode(errors="replace")))
        off += 8 + clen
    r["chunks"] = [(c, l) for _, l, c in chunks]
    r["chunks_consume_all"] = (off == len(b))
    js = None
    for coff, clen, ctype in chunks:
        if ctype == "JSON":
            raw = b[coff+8:coff+8+clen]
            try:
                js = json.loads(raw.decode("utf-8"))
                r["json_ok"] = True
            except Exception as e:
                r["json_ok"] = False
                r["json_err"] = str(e)
            # JSON spec: must be first chunk, padded with spaces; length field in GLB = raw len
            r["json_first"] = (chunks[0][2] == "JSON")
            r["json_pad"] = set(raw[-clen:]) <= {0x20} if clen else None
    r["has_bin"] = any(c == "BIN" for c in r["chunks"])
    # raw byte scans
    r["SHelf_bytes"] = b.count(b"SHelf")
    r["SHELF_bytes"] = b.count(b"SHELF")
    r["shelf_ci_count"] = len(re.findall(rb"(?i)shelf", b))
    if js is None:
        return r
    # structural
    nodes = js.get("nodes", [])
    meshes = js.get("meshes", [])
    mats = js.get("materials", [])
    accs = js.get("accessors", [])
    bvs = js.get("bufferViews", [])
    bufs = js.get("buffers", [])
    r["counts"] = {"nodes": len(nodes), "meshes": len(meshes), "materials": len(mats),
                   "accessors": len(accs), "bufferViews": len(bvs), "buffers": len(bufs),
                   "scenes": len(js.get("scenes", [])), "images": len(js.get("images", [])),
                   "textures": len(js.get("textures", [])), "skins": len(js.get("skins", [])),
                   "cameras": len(js.get("cameras", []))}
    # index sanity
    errs = []
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            if not (0 <= c < len(nodes)): errs.append(f"node{i} child oob {c}")
        for k in ("mesh", "camera", "skin"):
            v = n.get(k)
            arr = {"mesh": meshes, "camera": js.get("cameras", []), "skin": js.get("skins", [])}[k]
            if v is not None and not (0 <= v < len(arr)): errs.append(f"node{i} {k} oob {v}")
    sc = js.get("scene", 0)
    if not (0 <= sc < len(js.get("scenes", []))): errs.append("scene oob")
    for s in js.get("scenes", []):
        for c in s.get("nodes", []):
            if not (0 <= c < len(nodes)): errs.append("scene node oob")
    for i, m in enumerate(meshes):
        for pi, p in enumerate(m.get("primitives", [])):
            for role, ai in p.items():
                if isinstance(ai, int) and not (0 <= ai < len(accs)):
                    errs.append(f"mesh{i} prim{pi} {role} acc oob {ai}")
    for i, a in enumerate(accs):
        bv = a.get("bufferView")
        if bv is not None and not (0 <= bv < len(bvs)): errs.append(f"acc{i} bv oob")
    for i, bv in enumerate(bvs):
        buf = bv.get("buffer", 0)
        if not (0 <= buf < len(bufs)): errs.append(f"bv{i} buffer oob")
        o, l = bv.get("byteOffset", 0), bv["byteLength"]
        blen = bufs[buf]["byteLength"] if buf < len(bufs) else -1
        if o + l > blen: errs.append(f"bv{i} overruns buffer ({o}+{l}>{blen})")
    # buffer byteLength vs BIN chunk length
    binlen = next((l for _, l, c in [(o, cl, t) for o, cl, t in chunks] if c == "BIN"), None)
    for i, bf in enumerate(bufs):
        if bf["byteLength"] > (binlen or 0): errs.append(f"buffer{i} len {bf['byteLength']} > BIN {binlen}")
    r["struct_errs"] = errs[:20]
    r["struct_err_n"] = len(errs)
    # name census
    names = [n.get("name", "") for n in nodes]
    r["node_names_total"] = len(names)
    r["named"] = sum(1 for x in names if x)
    bad = [x for x in names if x and not re.fullmatch(r"[A-Z0-9_.\-]+", x)]
    r["names_not_allcaps"] = bad
    shelfy = [x for x in names if "SHELF" in x.upper()]
    r["shelf_tokens"] = shelfy
    fps = [x for x in names if "FPSpawn" in x or "FPSWARM" in x.upper()]
    r["fpspawn_nodes"] = len(fps)
    # count all-caps HUB_DEC / HUA_WIC families
    r["HUB_DEC_n"] = sum(1 for x in names if x.startswith("HUB_DEC_"))
    r["HUA_WIC_n"] = sum(1 for x in names if x.startswith("HUA_WIC_"))
    # JSON string-level scan: any 'SHelf' inside JSON text (would be a name/uri)
    r["json_SHelf"] = json.dumps(js).count("SHelf") if False else None
    raw_js = None
    for coff, clen, ctype in chunks:
        if ctype == "JSON":
            raw_js = b[coff+8:coff+8+clen].decode("utf-8", errors="replace")
    r["json_text_SHelf"] = raw_js.count("SHelf") if raw_js else None
    r["json_text_SHELF"] = raw_js.count("SHELF") if raw_js else None
    return r

for p in [r"C:\Users\kenic\Documents\realestate\web_viewer\public\models\opt_A.glb",
          r"C:\Users\kenic\Documents\realestate\web_viewer\public\models\opt_B.glb"]:
    print(json.dumps(probe(p), indent=1))
