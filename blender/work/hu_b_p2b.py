# =====================================================================
# PART 2b: missing partitions, built-ins, MEP fixtures, furniture,
#          plants, art, garage car  (v2 - void-safe placement)
# =====================================================================
# --- missing upper partitions ---
wall("HUB_PARTITION_U_WIC_S", 3.50, 6.50, 5.30, 6.60, 3.00, 5.70, M["stucco"])
wall("HUB_PARTITION_U_BED2_S", 5.40, 5.30, 7.20, 5.40, 3.00, 5.70, M["stucco"])

# --- garage<->foyer floor transition (matching-material seam) ---
box("HUB_FIX_THRESHOLD_GARAGE_FOYER", 5.90, 9.00, -0.02, 6.00, 9.90, 0.005, M["metal_b"])

# ================= KITCHEN (2F: run in zone I, fridge column in hall_u) =================
# NOTE: no island - open-plan strips too shallow ("island if fits" -> does not fit)
box("HUB_FIX_KITCHEN_RUN_BASE", 1.10, 3.35, 3.00, 4.65, 3.95, 3.90, M["cabinet"])
box("HUB_FIX_KITCHEN_RUN_TOP", 1.08, 3.33, 3.90, 4.67, 3.97, 3.94, M["quartz"])
box("HUB_FIX_KITCHEN_BACK_PANEL", 1.10, 3.31, 3.94, 4.65, 3.34, 4.60, M["teak"])
box("HUB_FIX_KITCHEN_SINK", 3.55, 3.42, 3.86, 4.15, 3.88, 3.945, M["appl"])
cyl("HUB_FIX_KITCHEN_FAUCET", 3.85, 3.92, 3.94, 4.26, 0.015, M["metal_b"], seg=10)
box("HUB_FIX_KITCHEN_FAUCET_SPOUT", 3.835, 3.78, 4.24, 3.865, 3.92, 4.27, M["metal_b"])
box("HUB_FIX_KITCHEN_COOKTOP", 2.15, 3.42, 3.94, 2.85, 3.88, 3.965, M["screen"])
box("HUB_FIX_KITCHEN_HOOD", 2.05, 3.38, 4.55, 2.95, 3.92, 4.78, M["metal_k"])
box("HUB_FIX_KITCHEN_FRIDGE_COL", 0.05, 5.05, 3.00, 0.70, 6.35, 5.10, M["cabinet"])
box("HUB_FIX_KITCHEN_FRIDGE_FACE", 0.70, 5.10, 3.05, 0.74, 5.70, 4.90, M["appl"])
box("HUB_FIX_KITCHEN_OVEN_FACE", 0.70, 5.78, 3.55, 0.74, 6.30, 3.95, M["screen"])
for i, py in enumerate((3.62, 4.30)):
    cyl("HUB_FIX_PENDANT_CORD_%d" % i, 1.60, py, 4.95, 5.68, 0.006, M["metal_k"], seg=6)
    cyl("HUB_FIX_PENDANT_SHADE_%d" % i, 1.60, py, 4.80, 4.95, 0.09, M["lamp"], seg=14)
for i, py in enumerate((2.0, 2.8, 3.6)):
    pass  # (island stools omitted - no island)

# ================= MEDIA WALL (hall_u east partition, faces dining) =================
box("HUB_FIX_MEDIA_CONSOLE", 3.10, 5.20, 3.00, 3.40, 6.20, 3.55, M["teak"])
box("HUB_FIX_TV_FRAME", 3.36, 5.27, 3.77, 3.40, 6.13, 4.58, M["metal_k"])
box("HUB_FIX_TV_SCREEN", 3.365, 5.30, 3.80, 3.395, 6.10, 4.55, M["screen"])

# ================= MASTER (bed, headboard, nightstands, bench, chair) =================
box("HUB_FIX_HEADBOARD_PANEL", 0.00, 8.20, 3.00, 0.08, 10.20, 4.20, M["ipe"])
box("HUB_FURN_BED_BASE", 0.10, 8.40, 3.00, 2.10, 10.00, 3.45, M["ipe"])
box("HUB_FURN_BED_MATTRESS", 0.14, 8.44, 3.45, 2.06, 9.96, 3.65, M["linen"])
box("HUB_FURN_BED_DUVET", 0.14, 8.44, 3.65, 2.06, 9.55, 3.73, M["uph"])
box("HUB_FURN_BED_PILLOW_A", 0.18, 8.52, 3.65, 0.58, 9.18, 3.80, M["linen"])
box("HUB_FURN_BED_PILLOW_B", 0.18, 9.32, 3.65, 0.58, 9.98, 3.80, M["linen"])
box("HUB_FURN_NIGHTSTAND_W", 0.10, 7.95, 3.00, 0.50, 8.35, 3.50, M["teak"])
box("HUB_FURN_NIGHTSTAND_E", 0.10, 10.05, 3.00, 0.50, 10.45, 3.50, M["teak"])
box("HUB_FURN_BENCH", 2.25, 8.60, 3.00, 2.65, 9.80, 3.42, M["uph2"])
box("HUB_FURN_CHAIR_MASTER_SEAT", 2.70, 7.10, 3.00, 3.25, 7.65, 3.42, M["uph"])
box("HUB_FURN_CHAIR_MASTER_BACK", 3.17, 7.10, 3.42, 3.25, 7.65, 3.72, M["uph"])
box("HUB_FIX_ART_MASTER", 0.02, 8.70, 4.50, 0.06, 9.70, 5.30, M["teal"])

# ================= MASTER BATH =================
box("HUB_FIX_MBATH_SHOWER_TRAY", 3.58, 9.72, 3.00, 4.38, 10.52, 3.04, M["porcel"])
box("HUB_FIX_MBATH_SHOWER_GLASS", 4.38, 9.72, 3.04, 4.40, 10.52, 4.14, M["glass"])
box("HUB_FIX_MBATH_SHOWER_RAIL", 4.37, 9.72, 4.14, 4.41, 10.52, 4.18, M["metal_b"])
cyl("HUB_FIX_MBATH_SHOWER_HEAD_ARM", 3.98, 10.40, 4.30, 4.34, 0.015, M["metal_k"], seg=8)
cyl("HUB_FIX_MBATH_SHOWER_HEAD", 3.98, 10.12, 4.26, 4.30, 0.09, M["metal_k"], seg=14)
box("HUB_FIX_MBATH_WC_BASE", 4.55, 10.05, 3.00, 4.95, 10.42, 3.40, M["porcel"])
box("HUB_FIX_MBATH_WC_TANK", 4.55, 10.42, 3.40, 4.95, 10.52, 3.80, M["porcel"])
box("HUB_FIX_MBATH_VANITY", 3.58, 8.58, 3.00, 4.78, 9.18, 3.85, M["cabinet"])
box("HUB_FIX_MBATH_VANITY_TOP", 3.54, 8.54, 3.85, 4.82, 9.22, 3.89, M["quartz"])
cyl("HUB_FIX_MBATH_BASIN", 4.18, 8.88, 3.89, 4.01, 0.17, M["porcel"], seg=16)
cyl("HUB_FIX_MBATH_FAUCET", 4.18, 8.66, 3.89, 4.10, 0.014, M["metal_b"], seg=8)
box("HUB_FIX_MBATH_MIRROR", 3.70, 8.51, 4.30, 4.70, 8.54, 5.30, M["mirror"])

# ================= WIC =================
box("HUB_FIX_WIC_SHELF_W", 3.52, 6.70, 3.00, 3.92, 8.30, 5.30, M["cabinet"])
for i in range(4):
    box("HUB_FIX_WIC_SHELF_%d" % i, 3.92, 6.72, 3.45+i*0.42, 4.30, 8.28, 3.48+i*0.42, M["teak"])
box("HUB_FIX_WIC_TALL_E", 4.88, 6.70, 3.00, 5.28, 8.30, 5.30, M["cabinet"])

# ================= BEDROOM 2 =================
box("HUB_FIX_HEADBOARD_B2", 5.65, 6.52, 3.00, 7.15, 6.60, 4.10, M["ipe"])
box("HUB_FURN_BED2_BASE", 5.75, 6.60, 3.00, 7.15, 8.60, 3.42, M["ipe"])
box("HUB_FURN_BED2_MATTRESS", 5.79, 6.64, 3.42, 7.11, 8.56, 3.62, M["linen"])
box("HUB_FURN_BED2_DUVET", 5.79, 7.10, 3.62, 7.11, 8.56, 3.70, M["uph"])
box("HUB_FURN_BED2_PILLOW_A", 5.85, 6.68, 3.62, 6.40, 7.08, 3.76, M["linen"])
box("HUB_FURN_BED2_PILLOW_B", 6.50, 6.68, 3.62, 7.05, 7.08, 3.76, M["linen"])
box("HUB_FURN_NIGHTSTAND_B2", 5.42, 6.62, 3.00, 5.72, 6.92, 3.45, M["teak"])
box("HUB_FIX_WARDROBE_B2", 5.42, 8.90, 3.00, 5.92, 10.40, 5.20, M["cabinet"])
box("HUB_FURN_DESK_B2_TOP", 5.85, 10.15, 3.70, 6.95, 10.55, 3.74, M["teak"])
box("HUB_FURN_DESK_B2_LEG_A", 5.87, 10.17, 3.00, 5.91, 10.53, 3.70, M["metal_k"])
box("HUB_FURN_DESK_B2_LEG_B", 6.87, 10.17, 3.00, 6.91, 10.53, 3.70, M["metal_k"])
box("HUB_FURN_CHAIR_B2_SEAT", 6.20, 9.72, 3.00, 6.60, 10.12, 3.44, M["uph"])
box("HUB_FURN_CHAIR_B2_BACK", 6.20, 9.72, 3.44, 6.60, 9.76, 3.80, M["uph"])

# ================= BATH 1 + LAUNDRY (GF, double-height south) =================
box("HUB_FIX_B1_SHOWER_TRAY", 4.32, 0.12, 0.00, 5.52, 1.32, 0.04, M["porcel"])
box("HUB_FIX_B1_SHOWER_GLASS", 5.52, 0.12, 0.04, 5.54, 1.32, 2.14, M["glass"])
box("HUB_FIX_B1_SHOWER_RAIL", 5.51, 0.12, 2.14, 5.55, 1.32, 2.18, M["metal_b"])
cyl("HUB_FIX_B1_SHOWER_ARM", 4.30, 0.72, 2.06, 2.10, 0.015, M["metal_k"], seg=8)
cyl("HUB_FIX_B1_SHOWER_HEAD", 4.62, 0.72, 2.02, 2.06, 0.09, M["metal_k"], seg=14)
box("HUB_FIX_B1_WC_BASE", 4.30, 1.85, 0.00, 4.70, 2.22, 0.40, M["porcel"])
box("HUB_FIX_B1_WC_TANK", 4.30, 2.22, 0.40, 4.70, 2.32, 0.80, M["porcel"])
box("HUB_FIX_B1_VANITY", 5.55, 2.45, 0.00, 6.45, 3.05, 0.85, M["cabinet"])
box("HUB_FIX_B1_VANITY_TOP", 5.51, 2.41, 0.85, 6.49, 3.09, 0.89, M["quartz"])
cyl("HUB_FIX_B1_BASIN", 6.00, 2.75, 0.89, 1.01, 0.17, M["porcel"], seg=16)
cyl("HUB_FIX_B1_FAUCET", 6.00, 2.53, 0.89, 1.10, 0.014, M["metal_b"], seg=8)
box("HUB_FIX_B1_MIRROR", 5.60, 3.17, 1.20, 6.40, 3.20, 2.00, M["mirror"])
box("HUB_FIX_LAUNDRY_WASHER", 5.85, 0.15, 0.00, 6.45, 0.75, 0.85, M["appl"])
box("HUB_FIX_LAUNDRY_DRYER", 5.85, 0.15, 0.85, 6.45, 0.75, 1.70, M["appl"])
box("HUB_FIX_LAUNDRY_SINK", 5.90, 1.35, 0.00, 6.45, 1.85, 0.85, M["porcel"])
cyl("HUB_FIX_LAUNDRY_FAUCET", 6.17, 1.45, 0.85, 1.06, 0.014, M["metal_b"], seg=8)

# ================= BEDROOM 1 / FLEX (GF) =================
box("HUB_FIX_HEADBOARD_B1", 2.25, 3.10, 0.00, 3.25, 3.18, 1.10, M["ipe"])
box("HUB_FURN_BED1_BASE", 2.30, 1.10, 0.00, 3.20, 3.10, 0.40, M["ipe"])
box("HUB_FURN_BED1_MATTRESS", 2.34, 1.14, 0.40, 3.16, 3.06, 0.58, M["linen"])
box("HUB_FURN_BED1_PILLOW", 2.40, 2.66, 0.58, 3.10, 3.02, 0.70, M["linen"])
box("HUB_FURN_DESK_B1_TOP", 2.30, 0.12, 0.70, 3.90, 0.72, 0.74, M["teak"])
box("HUB_FURN_DESK_B1_LEG_A", 2.32, 0.14, 0.00, 2.36, 0.70, 0.70, M["metal_k"])
box("HUB_FURN_DESK_B1_LEG_B", 3.82, 0.14, 0.00, 3.86, 0.70, 0.70, M["metal_k"])
box("HUB_FURN_CHAIR_B1_SEAT", 3.35, 0.80, 0.00, 3.75, 1.20, 0.44, M["uph"])
box("HUB_FURN_CHAIR_B1_BACK", 3.35, 1.16, 0.44, 3.75, 1.20, 0.80, M["uph"])
box("HUB_FIX_SHELF_B1", 3.40, 2.60, 0.00, 4.05, 3.15, 1.80, M["cabinet"])

# ================= HALLS / FOYER / STUDY joinery =================
box("HUB_FIX_COAT_HOOKS_LOBBY", 2.08, 0.20, 1.50, 2.10, 1.20, 1.70, M["teak"])
box("HUB_FIX_CONSOLE_HALL_M", 1.20, 3.32, 0.00, 2.40, 3.65, 0.78, M["teak"])
box("HUB_FIX_MIRROR_HALL_M", 1.30, 3.30, 1.00, 2.30, 3.33, 2.00, M["mirror"])
box("HUB_FIX_DESK_STUDY_TOP", 6.40, 4.25, 0.00, 7.15, 4.85, 0.74, M["teak"])
box("HUB_FIX_DESK_STUDY_LEG_A", 6.42, 4.27, 0.00, 6.46, 4.83, 0.74, M["metal_k"])
box("HUB_FIX_DESK_STUDY_LEG_B", 7.07, 4.27, 0.00, 7.11, 4.83, 0.74, M["metal_k"])
box("HUB_FURN_CHAIR_STUDY_SEAT", 6.55, 3.82, 0.00, 6.95, 4.22, 0.44, M["uph"])
box("HUB_FURN_CHAIR_STUDY_BACK", 6.55, 3.82, 0.44, 6.95, 3.86, 0.80, M["uph"])
box("HUB_FIX_BOOKSHELF_STUDY", 4.75, 4.50, 0.00, 5.55, 4.88, 1.80, M["cabinet"])
for i in range(3):
    box("HUB_FIX_BOOKSHELF_BOARD_%d" % i, 5.55, 4.52, 0.45+i*0.45, 5.90, 4.86, 0.48+i*0.45, M["teak"])
box("HUB_FIX_CONSOLE_FOYER", 6.88, 9.85, 0.00, 7.18, 10.45, 0.45, M["teak"])
box("HUB_FIX_SHOE_CAB_HALL_G", 6.98, 5.60, 0.00, 7.18, 6.80, 1.80, M["cabinet"])
box("HUB_FIX_ART_HALL_M", 2.80, 3.30, 1.30, 3.60, 3.33, 2.10, M["teal"])
box("HUB_FIX_ART_STUDY", 5.80, 3.30, 1.30, 6.40, 3.33, 2.10, M["teal"])

# ================= LIVING / DINING FURNITURE (2F, void-safe) =================
box("HUB_FURN_RUG", 1.15, 1.30, 3.00, 3.65, 3.30, 3.015, M["uph2"])
box("HUB_FURN_SOFA_BASE", 1.30, 2.35, 3.00, 3.50, 3.25, 3.42, M["uph"])
box("HUB_FURN_SOFA_BACK", 1.30, 3.07, 3.42, 3.50, 3.25, 3.72, M["uph"])
box("HUB_FURN_SOFA_ARM_W", 1.30, 2.35, 3.42, 1.48, 3.07, 3.62, M["uph"])
box("HUB_FURN_SOFA_ARM_E", 3.32, 2.35, 3.42, 3.50, 3.07, 3.62, M["uph"])
box("HUB_FURN_SOFA_CUSHION_A", 1.52, 2.42, 3.42, 2.38, 3.02, 3.52, M["uph"])
box("HUB_FURN_SOFA_CUSHION_B", 2.42, 2.42, 3.42, 3.28, 3.02, 3.52, M["uph"])
box("HUB_FURN_COFFEE_TABLE", 1.90, 1.45, 3.00, 2.90, 2.05, 3.35, M["teak"])
box("HUB_FURN_ARMCHAIR_1_SEAT", 3.85, 2.30, 3.00, 4.50, 2.95, 3.42, M["uph"])
box("HUB_FURN_ARMCHAIR_1_BACK", 4.42, 2.30, 3.42, 4.50, 2.95, 3.72, M["uph"])
box("HUB_FURN_ARMCHAIR_2_SEAT", 4.85, 2.30, 3.00, 5.50, 2.95, 3.42, M["uph"])
box("HUB_FURN_ARMCHAIR_2_BACK", 5.42, 2.30, 3.42, 5.50, 2.95, 3.72, M["uph"])
cyl("HUB_FURN_FLOORLAMP_POLE", 1.25, 4.65, 3.00, 4.55, 0.015, M["metal_k"], seg=8)
cyl("HUB_FURN_FLOORLAMP_SHADE", 1.25, 4.65, 4.35, 4.55, 0.11, M["lamp"], seg=14)
# dining table REMOVED (R16 user ruling): the kitchen island doubles as the dining
# table with stools at it - a standalone table here is wrong.

# ================= PLANTS =================
def plant(name, cx, cy, z, r, h, leafmat, potmat=None):
    pm = potmat or M["conc_l"]
    cyl(name + "_POT", cx, cy, z, z+0.30, r*0.55, pm, seg=12)
    cyl(name + "_LEAF_A", cx, cy, z+0.28, z+h*0.75, r*0.8, leafmat, seg=9)
    cyl(name + "_LEAF_B", cx+r*0.4, cy+r*0.3, z+0.28, z+h*0.55, r*0.55, leafmat, seg=8)
    cyl(name + "_LEAF_C", cx-r*0.35, cy-r*0.3, z+0.28, z+h*0.62, r*0.6, leafmat, seg=8)

plant("HUB_FURN_PLANT_MONSTERA", 6.80, 2.60, 3.00, 0.28, 1.30, M["foliage_d"])
plant("HUB_FURN_PLANT_HALL_U", 3.10, 6.35, 3.00, 0.24, 1.40, M["foliage_m"])
plant("HUB_FURN_PLANT_BED1", 3.78, 2.88, 0.00, 0.20, 1.00, M["foliage_s"])
plant("HUB_FURN_PLANT_FOYER", 6.28, 9.42, 0.00, 0.18, 1.05, M["foliage_m"])
plant("HUB_FURN_PLANT_TERRACE_W", 0.55, -0.85, 3.00, 0.26, 1.20, M["foliage_d"])
plant("HUB_FURN_PLANT_TERRACE_E", 6.65, -0.85, 3.00, 0.26, 1.20, M["foliage_d"])
plant("HUB_FURN_PLANT_PATIO", 0.55, -2.85, -0.05, 0.30, 1.30, M["foliage_s"])

# ================= TERRACE / PATIO FURNITURE =================
for i, lx in enumerate((0.70, 1.60)):
    box("HUB_FURN_LOUNGER_%d_SEAT" % i, lx, -1.30, 3.30, lx+0.65, -0.55, 3.42, M["uph"])
    box("HUB_FURN_LOUNGER_%d_BACK" % i, lx, -1.30, 3.42, lx+0.65, -1.12, 3.85, M["uph"])
    box("HUB_FURN_LOUNGER_%d_LEG_A" % i, lx+0.05, -1.25, 3.00, lx+0.09, -0.60, 3.30, M["metal_k"])
    box("HUB_FURN_LOUNGER_%d_LEG_B" % i, lx+0.56, -1.25, 3.00, lx+0.60, -0.60, 3.30, M["metal_k"])
box("HUB_FURN_TERRACE_TABLE", 2.70, -1.15, 3.00, 3.30, -0.55, 3.35, M["teak"])
box("HUB_FURN_PATIO_TABLE", 1.60, -2.80, 0.68, 3.20, -2.00, 0.72, M["teak"])
box("HUB_FURN_PATIO_LEG_A", 1.65, -2.75, -0.05, 1.70, -2.05, 0.68, M["metal_k"])
box("HUB_FURN_PATIO_LEG_B", 3.10, -2.75, -0.05, 3.15, -2.05, 0.68, M["metal_k"])
for i, (cx, cy) in enumerate(((1.70, -3.18), (2.60, -3.18), (1.70, -1.72), (2.60, -1.72))):
    box("HUB_FURN_PATIO_CHAIR_%d" % i, cx, cy, -0.05, cx+0.42, cy+0.40, 0.42, M["uph2"])
box("HUB_FURN_GRILL_CART", 0.30, -2.90, -0.05, 0.90, -2.30, 0.80, M["metal_k"])

# ================= CAR (scale reference, west bay) =================
def wheel(name, cx, cy, cz, r, w, mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=w)
    bmesh.ops.rotate(bm, cent=(0,0,0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=bm.verts)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    C_HERO.objects.link(obj)
    return obj

box("HUB_GARAGE_CAR_BODY", 0.60, 6.30, 0.35, 2.30, 10.30, 0.95, M["car"])
box("HUB_GARAGE_CAR_CABIN", 0.75, 7.70, 0.95, 2.15, 9.50, 1.42, M["car"])
box("HUB_GARAGE_CAR_GLASS_F", 0.78, 9.30, 1.00, 2.12, 9.48, 1.40, M["glass"])
box("HUB_GARAGE_CAR_GLASS_R", 0.78, 7.72, 1.00, 2.12, 7.90, 1.40, M["glass"])
wheel("HUB_GARAGE_CAR_WHEEL_0", 0.62, 7.10, 0.32, 0.32, 0.24, M["metal_k"])
wheel("HUB_GARAGE_CAR_WHEEL_1", 2.28, 7.10, 0.32, 0.32, 0.24, M["metal_k"])
wheel("HUB_GARAGE_CAR_WHEEL_2", 0.62, 9.50, 0.32, 0.32, 0.24, M["metal_k"])
wheel("HUB_GARAGE_CAR_WHEEL_3", 2.28, 9.50, 0.32, 0.32, 0.24, M["metal_k"])
