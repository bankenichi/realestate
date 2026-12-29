# hu_b_p3b_decor.py : HERO B interior decoration pass (additive; inserted
# between p2c and p3 in the concat build).  box(name, x0,y0,z0, x1,y1,z1, mat)
# cyl(name, cx,cy,z0,z1,r,mat,seg)  [p1 conventions].  UF items sit on z=3.0.
# All placements checked against door swings / window bands / existing fixtures
# (see goal_parity_notes R3 for the clearance table).

M_RUG = mkmat("Rug Warm Sand", "#B98D6F", 1.0)
M_PLANT = mkmat("Plant Green", "#3F7349", 0.8)
M_POT = mkmat("Pot Clay", "#9C6B4F", 0.8)
M_RATTAN = mkmat("Rattan Warm", "#8A6F4D", 0.8)

def b(name, x0, y0, z0, x1, y1, z1, m):
    box(name, x0, y0, z0, x1, y1, z1, m, C_HERO)

def plant(name, cx, cy, z0, r=0.15, h=1.10):
    cyl(name + "_POT", cx, cy, z0, z0 + 0.32, r, M_POT, C_HERO)
    cyl(name + "_CN1", cx, cy, z0 + 0.32, z0 + 0.32 + (h - 0.32) * 0.6, r * 1.7, M_PLANT, C_HERO)
    cyl(name + "_CN2", cx, cy, z0 + 0.32 + (h - 0.32) * 0.6, z0 + h, r * 1.2, M_PLANT, C_HERO)

# ================= GROUND FLOOR (z base 0) =================
# ---- R16 user ruling: NO standalone dining table - the island doubles as the
#      table (stools at island in the presentation staging). Table+chairs removed. ----

# ---- Kitchen: sink + cooktop + hood + fridge column (clear of garage/house
#      door swing x4.5-5.4 y<=10.3 and bath door arc x4.7-5.5 y9.5-10.3) ----
b("HUB_DEC_SINK_RIM", 2.00, 9.52, 0.90, 2.60, 9.88, 0.905, M["appl"])
cyl("HUB_DEC_SINK_TAP", 2.30, 9.47, 0.90, 1.18, 0.015, M["appl"], C_HERO)
b("HUB_DEC_SINK_SPOUT", 2.28, 9.47, 1.14, 2.32, 9.60, 1.18, M["appl"])
b("HUB_DEC_COOKTOP", 3.30, 9.50, 0.90, 3.90, 9.90, 0.912, M["screen"])
b("HUB_DEC_HOOD", 3.25, 9.42, 1.45, 3.95, 9.80, 1.82, M["appl"])
b("HUB_DEC_FRIDGE", 4.78, 10.35, 0.00, 5.48, 11.05, 1.90, M["appl"])
b("HUB_DEC_FRIDGE_H1", 4.74, 10.45, 0.95, 4.78, 10.50, 1.40, M["metal_k"])
b("HUB_DEC_FRIDGE_H2", 4.74, 10.90, 0.95, 4.78, 10.95, 1.40, M["metal_k"])

# ---- GF mirrors ----
b("HUB_DEC_MIR_G", 6.60, 9.41, 1.10, 7.50, 9.47, 1.80, M["mirror"])   # bath GF, N wall

# ---- Rugs (GF) ----
b("HUB_DEC_RUG_GR", 3.70, 12.15, 0.00, 4.65, 13.50, 0.02, M_RUG)      # great room / coffee

# ---- Plants (GF) ----
plant("HUB_DEC_PL_GR", 5.15, 13.90, 0.0)

# ---- Master dresser (S strip; DOOR_MASTER arc x5.4-6.2 y10.0-10.8 clear) ----
b("HUB_DEC_DRS_M", 6.55, 10.05, 0.00, 7.45, 10.55, 0.85, M["cabinet"])
b("HUB_DEC_DRS_M_T", 6.53, 10.03, 0.85, 7.47, 10.57, 0.88, M["teak"])

# ---- Office / Studio desk + chair (W wall; DOOR_OFFICE arc x1.8-2.6 y7.5-8.3) ----
b("HUB_DEC_DSK_T", 0.25, 6.40, 0.70, 0.95, 7.60, 0.75, M["teak"])
b("HUB_DEC_DSK_L1", 0.27, 6.42, 0.00, 0.35, 7.58, 0.70, M["ipe"])
b("HUB_DEC_DSK_L2", 0.85, 6.42, 0.00, 0.93, 7.58, 0.70, M["ipe"])
b("HUB_DEC_OFC_CH_S", 1.05, 6.80, 0.42, 1.45, 7.20, 0.46, M["uph2"])
b("HUB_DEC_OFC_CH_B", 1.40, 6.80, 0.46, 1.45, 7.20, 0.85, M["uph2"])
b("HUB_DEC_OFC_CH_L", 1.20, 6.95, 0.00, 1.30, 7.05, 0.42, M["metal_k"])

# ---- Storage shelf (WIC2 door arc x5.0-5.8 y3.0-3.8 -> shelf y<=2.95) ----
b("HUB_DEC_SHELF_ST", 5.05, 2.35, 0.00, 5.45, 2.95, 1.80, M["cabinet"])

# ---- Patio bistro (yard; LAUNDRY_YARD arc y<=15.2, clothesline x~5.0) ----
b("HUB_DEC_BIST_T", 7.05, 16.05, 0.68, 7.55, 16.55, 0.72, M["teak"])
b("HUB_DEC_BIST_P", 7.27, 16.27, 0.00, 7.33, 16.33, 0.68, M["metal_k"])
b("HUB_DEC_BIST_BS", 7.15, 16.15, 0.00, 7.45, 16.45, 0.03, M["metal_k"])
b("HUB_DEC_BIST_C1_S", 6.55, 16.10, 0.42, 6.90, 16.50, 0.46, M_RATTAN)
b("HUB_DEC_BIST_C1_B", 6.55, 16.10, 0.46, 6.60, 16.50, 0.80, M_RATTAN)
b("HUB_DEC_BIST_C2_S", 7.70, 16.10, 0.42, 8.05, 16.50, 0.46, M_RATTAN)
b("HUB_DEC_BIST_C2_B", 8.00, 16.10, 0.46, 8.05, 16.50, 0.80, M_RATTAN)

# ================= UPPER FLOOR (z base 3.0) =================
Z = 3.0
# ---- Nightstands (M x2, bed2 x2, bed3 x1) ----
for tag, x0, x1 in (("M1", 4.05, 4.50), ("M2", 6.45, 6.90),
                    ("B2W", 5.05, 5.50), ("B2E", 7.05, 7.50),
                    ("B3", 2.55, 3.00)):
    y0 = 13.55 if tag.startswith("M") else (7.40 if tag.startswith("B2") else 2.70)
    y1 = y0 + 0.45
    b("HUB_DEC_NS%s" % tag, x0, y0, Z, x1, y1, Z + 0.50, M["cabinet"])
    b("HUB_DEC_NS%s_T" % tag, x0 - 0.02, y0 - 0.02, Z + 0.50, x1 + 0.02, y1 + 0.02, Z + 0.53, M["teak"])

# ---- UF mirrors (VAN_M N wall y12.0; VAN_F W wall, clear of door y0.6-1.4) ----
b("HUB_DEC_MIR_M", 1.40, 12.01, Z + 1.10, 2.40, 12.07, Z + 1.80, M["mirror"])
b("HUB_DEC_MIR_F", 5.01, 1.45, Z + 1.10, 5.07, 1.85, Z + 1.80, M["mirror"])

# ---- Rugs (UF: master foot strip, bed3 foot) ----
b("HUB_DEC_RUG_M", 4.30, 11.60, Z, 6.70, 12.10, Z + 0.02, M_RUG)
b("HUB_DEC_RUG_B3", 1.20, 3.35, Z, 2.40, 3.95, Z + 0.02, M_RUG)

# ---- Plants (UF: hall W arm, master NE corner) ----
plant("HUB_DEC_PL_H", 0.55, 8.75, Z, r=0.13, h=1.05)
plant("HUB_DEC_PL_M", 7.30, 13.80, Z)

print("[DECOR_B] objects added: %d" % sum(1 for o in bpy.data.objects if o.name.startswith("HUB_DEC_")))
