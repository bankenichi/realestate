# hu_a_p3b_decor.py : HERO A interior decoration pass (R16 redo lock; additive,
# before p4 render rig).  Placement inside room rects, clear of door swings /
# window bands / sliders (arcs per notes R16-1).  Built-ins stay p3 scope:
# NO decor wardrobe in bed2 (p3 owns HUA_B2_WARD x3.62..4.20 y5.70..7.30).
# box(name, x0, x1, y0, y1, z0, z1, mat, coll, bevel)  [p1 convention]
import os

C = C_HERO
def extra(name, hx, rough=0.9):
    try:
        extra_mat(name, hx, rough)
    except Exception:
        pass
    return MAT[name]

M_SLATE = extra("Fabric Slate", "#5A6672", 0.95)
M_SAND = extra("Fabric Sand", "#C9BBA8", 0.95)
M_RUG = extra("Rug Warm", "#B98D6F", 1.0)
M_PLANT = extra("Plant Green", "#3F7349", 0.8)
M_RATTAN = extra("Rattan Warm", "#8A6F4D", 0.8)
M_SCREEN = extra("Screen Black", "#141414", 0.4)
M_POT = extra("Pot Clay", "#9C6B4F", 0.8)
M_MIRR = MAT["Mirror Silver"]
LIN = MAT["Linen White"]

def b(name, x0, x1, y0, y1, z0, z1, m):
    box(name, x0, x1, y0, y1, z0, z1, m, C)
def plant(name, cx, cy, z0=0.0):
    cyl(name + "_POT", cx, cy, z0, z0 + 0.35, 0.16, M_POT, C)
    cyl(name + "_CNOPY", cx, cy, z0 + 0.35, z0 + 1.15, 0.28, M_PLANT, C, r2=0.10)

# ---- Living / Dining [0,0,4.1,4.2] (S1 slider x1.00..3.40; W8 west y1.20..2.80;
#      D3 cased x1.00..3.40 north; east wall P_KIT at 4.10 per R18).
#      Walk line from D3 kept x1.75..3.40. ----
b("HUA_DEC_TV_C", 0.10, 0.90, 0.15, 0.55, 0.0, 0.45, M_IPE)
b("HUA_DEC_TV_S", 0.20, 0.80, 0.30, 0.40, 0.45, 1.00, M_SCREEN)
b("HUA_DEC_SOFA_B", 3.35, 4.10, 0.90, 2.70, 0.10, 0.42, M_SLATE)
b("HUA_DEC_SOFA_K", 4.00, 4.10, 0.90, 2.70, 0.42, 0.85, M_SLATE)   # back east
b("HUA_DEC_SOFA_A1", 3.35, 4.00, 0.90, 1.05, 0.42, 0.62, M_SLATE)
b("HUA_DEC_SOFA_A2", 3.35, 4.00, 2.55, 2.70, 0.42, 0.62, M_SLATE)
b("HUA_DEC_COFFEE_P", 2.60, 2.80, 1.70, 1.90, 0.0, 0.35, M_BRONZE)
b("HUA_DEC_COFFEE_T", 2.35, 3.05, 1.40, 2.20, 0.35, 0.40, M_TEAK)
b("HUA_DEC_RUG_L", 2.05, 4.10, 0.80, 2.80, 0.0, 0.02, M_RUG)
b("HUA_DEC_DT_P", 0.95, 1.25, 3.15, 3.45, 0.0, 0.70, M_IPE)
b("HUA_DEC_DT_T", 0.50, 1.70, 2.90, 3.70, 0.70, 0.75, M_TEAK)
for i, (cx, cy, by) in enumerate([(1.10, 3.95, 4.13), (1.10, 2.65, 2.47),
                                  (0.25, 3.30, 0.07), (1.95, 3.30, 2.13)]):
    b("HUA_DEC_CH%d_S" % i, cx - 0.20, cx + 0.20, cy - 0.20, cy + 0.20,
      0.42, 0.46, M_IPE)
    if i < 2:      # N/S chairs: back on +/-y side
        b("HUA_DEC_CH%d_B" % i, cx - 0.20, cx + 0.20, by - 0.04, by,
          0.46, 0.85, M_IPE)
    else:          # W/E chairs: back on -x/+x side
        bx0, bx1 = (by - 0.04, by) if i == 2 else (by, by + 0.04)
        b("HUA_DEC_CH%d_B" % i, bx0, bx1, cy - 0.20, cy + 0.20,
          0.46, 0.85, M_IPE)
    cyl("HUA_DEC_CH%d_L" % i, cx, cy, 0.0, 0.42, 0.05, M_BRONZE, C)
cyl("HUA_DEC_PEND_R", 1.10, 3.30, 2.30, 2.70, 0.012, M_BRONZE, C)
cyl("HUA_DEC_PEND_S", 1.10, 3.30, 2.00, 2.30, 0.16, M_POT, C, r2=0.10)
plant("HUA_DEC_PL_L", 0.45, 3.90)

# ---- Foyer DELETED (R18): its footprint was absorbed by Bedroom 2 (x 0..4.20);
#      the west end of bed2 carries the plant at (1.80,6.05) below.  No decor
#      in the corridor (kept completely clear; D1 entry swings there). ----

# ---- Bedroom 2 [0,5.7,4.2,2.9] (W1 north x2.15..3.55 sill 0.90; D6 arc
#      x2.45..3.25 y5.70..6.50).  Bed head NORTH under W1, head z<=0.88. ----
b("HUA_DEC_BED2_B", 1.95, 3.55, 6.60, 8.50, 0.10, 0.45, M_SAND)
b("HUA_DEC_BED2_M", 2.00, 3.50, 6.65, 8.45, 0.45, 0.60, LIN)
b("HUA_DEC_BED2_H", 1.95, 3.55, 8.50, 8.58, 0.45, 0.88, M_IPE)
b("HUA_DEC_BED2_P1", 2.10, 2.50, 8.00, 8.40, 0.60, 0.72, LIN)
b("HUA_DEC_BED2_P2", 2.95, 3.35, 8.00, 8.40, 0.60, 0.72, LIN)
b("HUA_DEC_NS2", 1.53, 1.90, 8.05, 8.45, 0.0, 0.50, M_LACQ)
plant("HUA_DEC_PL_2", 1.80, 6.05)

# ---- Bedroom 3 / Study [4.3,5.7,2.3,2.9] (W2 north x4.95..6.15 sill 0.90;
#      D7 arc x5.15..5.95 y5.70..6.50).  Bed head NORTH, desk west of arc. ----
b("HUA_DEC_BED3_B", 4.90, 6.50, 6.60, 8.50, 0.10, 0.45, M_SAND)
b("HUA_DEC_BED3_M", 4.95, 6.45, 6.65, 8.45, 0.45, 0.60, LIN)
b("HUA_DEC_BED3_H", 4.90, 6.50, 8.50, 8.58, 0.45, 0.88, M_IPE)
b("HUA_DEC_BED3_P", 5.30, 5.70, 8.00, 8.40, 0.60, 0.72, LIN)
b("HUA_DEC_DSK3_T", 4.35, 4.85, 6.00, 7.50, 0.70, 0.75, M_TEAK)
b("HUA_DEC_DSK3_L1", 4.37, 4.45, 6.05, 7.45, 0.0, 0.70, M_IPE)
b("HUA_DEC_DSK3_L2", 4.75, 4.83, 6.05, 7.45, 0.0, 0.70, M_IPE)
b("HUA_DEC_CH3", 4.40, 4.80, 7.60, 8.00, 0.42, 0.46, M_IPE)
plant("HUA_DEC_PL_3", 6.30, 6.05)

# ---- Master Bedroom [8.5,0,3.7,5.6] (S2 slider x9.20..11.60 south; W10 east
#      y1.20..2.60; D9 arc x8.45..9.35 y4.50..5.40; D10/D11 approach y>=4.70
#      x8.95..11.60).  Bed head WEST wall; dresser SE clear of S2 (x>=11.70). ----
b("HUA_DEC_BEDM_H", 8.52, 8.62, 1.40, 3.20, 0.45, 1.10, M_IPE)
b("HUA_DEC_BEDM_B", 8.62, 10.62, 1.40, 3.20, 0.10, 0.45, M_SAND)
b("HUA_DEC_BEDM_M", 8.62, 10.62, 1.45, 3.15, 0.45, 0.60, LIN)
b("HUA_DEC_BEDM_P1", 8.67, 9.07, 1.55, 1.95, 0.60, 0.72, LIN)
b("HUA_DEC_BEDM_P2", 8.67, 9.07, 2.65, 3.05, 0.60, 0.72, LIN)
b("HUA_DEC_NSM1", 8.55, 8.95, 0.95, 1.35, 0.0, 0.50, M_LACQ)
b("HUA_DEC_NSM2", 8.55, 8.95, 3.25, 3.65, 0.0, 0.50, M_LACQ)
b("HUA_DEC_DRS_M", 11.70, 12.18, 0.10, 0.70, 0.0, 0.80, M_LACQ)
b("HUA_DEC_RUG_M", 9.00, 11.40, 1.40, 3.20, 0.0, 0.02, M_RUG)
plant("HUA_DEC_PL_M", 11.90, 4.95)

# ---- Terrace (clear of S1 x1.00..3.40 / S2 x9.20..11.60 approach bands
#      y>=-1.20 and of p3 planters x0.30..0.90 / x11.50..12.10) ----
for i, lx in enumerate((4.60, 5.60)):
    b("HUA_DEC_LOU%d_B" % i, lx, lx + 0.70, -2.60, -1.50, 0.25, 0.45, M_RATTAN)
    b("HUA_DEC_LOU%d_K" % i, lx, lx + 0.70, -2.60, -2.45, 0.45, 0.80, M_RATTAN)
    b("HUA_DEC_LOU%d_L1" % i, lx + 0.05, lx + 0.12, -2.55, -2.48, 0.0, 0.25,
      M_BRONZE)
    b("HUA_DEC_LOU%d_L2" % i, lx + 0.58, lx + 0.65, -2.55, -2.48, 0.0, 0.25,
      M_BRONZE)
b("HUA_DEC_TT_P", 7.22, 7.38, -1.98, -1.82, 0.0, 0.30, M_BRONZE)
b("HUA_DEC_TT_T", 7.00, 7.60, -2.20, -1.60, 0.30, 0.35, M_RATTAN)
b("HUA_DEC_TC1", 6.65, 6.95, -2.05, -1.75, 0.25, 0.45, M_RATTAN)
b("HUA_DEC_TC2", 7.75, 8.05, -2.05, -1.75, 0.25, 0.45, M_RATTAN)

print("[DECOR_A] objects added: %d" % sum(1 for o in bpy.data.objects if o.name.startswith("HUA_DEC_")))
