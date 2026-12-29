# palette_check.py - compare probe3 material dump (linear x255) vs art spec (sRGB hex).
# Blender stores Principled Base Color as scene-linear. hexc() in probe3 dumped linear*255.
# To compare with the spec's sRGB hex we sRGB-ENCODE the linear dump, then diff.
import math

def hx(h):
    h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))

def enc_lin_to_srgb(c):  # c in 0..1 linear
    c=max(0.0,min(1.0,c))
    return 12.92*c if c<=0.0031308 else 1.055*(c**(1/2.4))-0.055

def scene_srgb(linear_hex):
    r,g,b=hx(linear_hex)
    return tuple(int(round(enc_lin_to_srgb(v/255.0)*255)) for v in (r,g,b))

def dist(a,b):
    return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))

# dump from probe3.log (linear*255), identical for A and B unless noted
dump={
 "M_STUCCO":"E2D8C6","M_CONCRETE":"7C7467","M_CONC_DARK":"454139","M_TEAK":"6F3A18",
 "M_WOOD_DARK":"281108","M_GLASS":"85AFBA","M_WATER":"0F7364","M_PAVING":"645C4E",
 "M_ASPHALT":"0B0B0C","M_FOLIAGE":"071C0B","M_GRASS":"1B4113","M_HEDGE":"09200C",
 "M_METAL_DARK":"080A0C","M_ACCENT_AMBER":"B1470D","M_ACCENT_TEAL":"023429",
 "M_POOL_BASIN":"032823","M_REVEAL":"060708","M_ROOF_GRAVEL":"554E43",
 "M_WHITE_LINE":"E9E2D2","M_GARAGE_DOOR":"AFA490",
}
# material -> (spec hex, spec name)
spec={
 "M_STUCCO":("F2EDE4","Warm White Stucco"),
 "M_CONCRETE":("D8D3C8","Concrete Light"),
 "M_CONC_DARK":("C6C0B3","Concrete Board-Formed"),
 "M_TEAK":("B08356","Wood Teak"),
 "M_WOOD_DARK":("4F3A2A","Wood Ipe Dark"),
 "M_GLASS":("E8F1EC","Glass Clear Green"),
 "M_WATER":("45B3A8","Pool Water"),
 "M_PAVING":("A89F91","Pavers Sand Grey"),
 "M_ASPHALT":("6E6A63","Asphalt Warm Grey"),
 "M_FOLIAGE":("2E5D3A","Foliage Deep"),
 "M_GRASS":("4C7C4A","Grass Mid Green"),
 "M_HEDGE":("2E5D3A","Foliage Deep (hedge)"),
 "M_METAL_DARK":("3E3226","Metal Dark Bronze"),
 "M_ACCENT_AMBER":("D9903F","Accent Amber"),
 "M_ACCENT_TEAL":("147D6F","Accent Teal"),
}
print("mat            scene_srgb  spec_hex   dE   verdict")
for m,lin in sorted(dump.items()):
    scene=scene_srgb(lin)
    sh="#%02X%02X%02X"%scene
    if m in spec:
        sp,sn=spec[m]; spv=hx(sp); d=dist(scene,spv)
        verdict="EXACT" if d<6 else ("CLOSE" if d<20 else "DRIFT")
        print("%-14s %s  #%s  %5.1f  %s (%s)"%(m,sh,sp,d,verdict,sn))
    else:
        print("%-14s %s  (no spec entry - functional/neutral)"%(m,sh))
