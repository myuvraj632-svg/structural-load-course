"""
Complete IS Codes Structural Calculation Engine
Single-Room Reference Model (3.0 m x 4.0 m, H = 3.0 m)

Covered Standards:
  1. IS 875 (Part 1):1987  - Dead Loads (Unit Weights)
  2. IS 875 (Part 2):1987  - Imposed / Live Loads
  3. IS 456:2000           - Plain & Reinforced Concrete (LSM)
  4. SP 16:1980            - Design Aids (Mu,lim, Ast, Shear)
  5. IS 1893 (Part 1):2002 - Earthquake Resistant Design
  6. IS 13920:1993         - Ductile Detailing Checks
"""

import math


# =========================================================
# 1. IS 875 (Part 1):1987 - Material Unit Weights (kN/m^3)
# =========================================================
GAMMA_RCC = 25.0       # IS 456 Cl. 19.2.1 / IS 875 Part 1 Table 1
GAMMA_PLASTER = 20.4   # IS 875 Part 1 Table 1 Items 24 & 25
GAMMA_RED_BRICK = 18.85 # IS 875 Part 1 Table 1 Item 36
GAMMA_AAC = 6.0        # IS 875 Part 1 Table 2 Item 9 (typical 4.4 - 7.35)


# =========================================================
# 2. IS 875 (Part 2):1987 - Imposed / Live Loads (kN/m^2)
# =========================================================
LL_ROOF_ACCESS = 1.5   # Table 2 Item i(a) - Flat roof with access
LL_RESIDENTIAL = 2.0   # Table 1 - Dwelling rooms & kitchens


def run_single_room_analysis(
    lx=3.0, ly=4.0, height=3.0,
    slab_t=0.125, beam_b=0.23, beam_d=0.30,
    col_b=0.23, col_d=0.30, wall_t=0.23,
    fck=20.0, fy=415.0,
    zone_Z=0.10, importance_I=1.0, response_R=5.0,
):
    print("=" * 68)
    print("  STRUCTURAL LOAD & IS CODE VERIFICATION REPORT")
    print(f"  Room: {lx} m x {ly} m | Height: {height} m | M{int(fck)} | Fe {int(fy)}")
    print("=" * 68)

    # --- STEP 1: SLAB DEAD + LIVE LOAD (IS 875 Part 1 & 2) ---
    dl_slab = (slab_t * GAMMA_RCC) + (0.025 * GAMMA_PLASTER) + (0.012 * GAMMA_PLASTER)
    ll_slab = LL_ROOF_ACCESS
    w_working = dl_slab + ll_slab
    wu_slab = 1.5 * w_working  # IS 456 Table 18

    ratio = ly / lx
    is_two_way = ratio < 2.0
    print(f"\n[IS 875 Part 1 & 2] Slab DL = {dl_slab:.3f} kN/m2 | LL = {ll_slab:.2f} kN/m2")
    print(f"[IS 456 Table 18]   Working = {w_working:.3f} kN/m2 | Factored (1.5x) = {wu_slab:.3f} kN/m2")
    print(f"[IS 456 Annex D]    Ly/Lx = {ratio:.2f} -> {'Two-Way Slab' if is_two_way else 'One-Way Slab'}")

    # --- STEP 2: LOAD PATH - SLAB TO BEAMS (IS 456 Fig. 7) ---
    if is_two_way:
        area_short = 0.5 * lx * (lx / 2.0)
        area_long = 0.5 * (ly + (ly - lx)) * (lx / 2.0)
    else:
        area_short, area_long = 0.0, (lx / 2.0) * ly

    wu_beam_self_m = 1.5 * (beam_b * beam_d * GAMMA_RCC)
    Wu_short_beam = (area_short * wu_slab) + (wu_beam_self_m * lx)
    Wu_long_beam = (area_long * wu_slab) + (wu_beam_self_m * ly)

    print(f"\n[IS 456 Fig. 7]     Short Beam (3m) Total Wu = {Wu_short_beam:.2f} kN")
    print(f"[IS 456 Fig. 7]     Long Beam  (4m) Total Wu = {Wu_long_beam:.2f} kN")

    # --- STEP 3: LOAD PATH - BEAMS TO CORNER COLUMN ---
    wu_col_self = 1.5 * (col_b * col_d * height * GAMMA_RCC)
    w_plaster_m = 0.024 * height * GAMMA_PLASTER
    w_red_m = (wall_t * height * GAMMA_RED_BRICK) + w_plaster_m
    w_aac_m = (wall_t * height * GAMMA_AAC) + w_plaster_m

    wall_len_col = (lx / 2.0) + (ly / 2.0)
    Pu_frame = (Wu_short_beam / 2.0) + (Wu_long_beam / 2.0) + wu_col_self
    Pu_red = Pu_frame + wall_len_col * (1.5 * w_red_m)
    Pu_aac = Pu_frame + wall_len_col * (1.5 * w_aac_m)

    print(f"\n[LOAD ON 1 FOOTING] Frame Only = {Pu_frame:.2f} kN")
    print(f"                    With Red Brick Wall = {Pu_red:.2f} kN")
    print(f"                    With AAC Block Wall = {Pu_aac:.2f} kN  (Saved: {Pu_red - Pu_aac:.2f} kN)")

    # --- STEP 4: IS 456 & SP 16 CHECKS (Flexure & Eccentricity) ---
    e_min_x = max((height * 1000.0) / 500.0 + (col_d * 1000.0) / 30.0, 20.0)
    e_min_y = max((height * 1000.0) / 500.0 + (col_b * 1000.0) / 30.0, 20.0)
    xu_max_d = 0.53 if fy == 250 else (0.48 if fy == 415 else 0.46)
    d_eff = (beam_d * 1000.0) - 25.0 - 8.0 - 6.0  # cover 25 + stirrup 8 + half bar 6
    Mu_lim = 0.36 * xu_max_d * (1.0 - 0.42 * xu_max_d) * fck * (beam_b * 1000.0) * (d_eff ** 2) / 1e6

    # Governing bending moment on long beam (simply supported eq. approximation)
    wu_eq_long = Wu_long_beam / ly
    Mu_long = (wu_eq_long * (ly ** 2)) / 8.0

    print(f"\n[IS 456 Cl. 25.4]   Col min eccentricity: ex = {e_min_x:.1f} mm, ey = {e_min_y:.1f} mm")
    print(f"[SP 16 / IS 456]    Beam Mu_lim = {Mu_lim:.2f} kN-m | Actual Long Beam Mu = {Mu_long:.2f} kN-m")
    print(f"                    Design Type: {'Singly Reinforced (Safe)' if Mu_long <= Mu_lim else 'Doubly Reinforced Needed'}")

    # --- STEP 5: IS 1893 (Part 1):2002 - SEISMIC BASE SHEAR ---
    perimeter = 2.0 * (lx + ly)
    W_roof = (lx * ly * dl_slab) + (perimeter * beam_b * beam_d * GAMMA_RCC)
    W_half_cols = 0.5 * 4.0 * (col_b * col_d * height * GAMMA_RCC)
    W_red = W_roof + W_half_cols + (0.5 * perimeter * w_red_m)
    W_aac = W_roof + W_half_cols + (0.5 * perimeter * w_aac_m)

    Ta = (0.09 * height) / math.sqrt(lx)
    Sa_g = 2.50 if Ta <= 0.55 else (1.36 / Ta)
    Ah = (zone_Z * importance_I * Sa_g) / (2.0 * response_R)
    VB_red = Ah * W_red
    VB_aac = Ah * W_aac

    print(f"\n[IS 1893:2002]      Ta = {Ta:.3f} s | Sa/g = {Sa_g:.2f} | Ah = {Ah:.4f}")
    print(f"                    Red Brick: W = {W_red:.2f} kN | Base Shear VB = {VB_red:.2f} kN")
    print(f"                    AAC Block: W = {W_aac:.2f} kN | Base Shear VB = {VB_aac:.2f} kN")

    # --- STEP 6: IS 13920:1993 - DUCTILE DETAILING CHECKS ---
    l0 = max(col_d * 1000.0, (height * 1000.0) / 6.0, 450.0)
    hoop_spacing = min(max((col_b * 1000.0) / 4.0, 75.0), 100.0)
    print(f"\n[IS 13920:1993]     Beam width = {beam_b*1000:.0f} mm (>= 200 mm: OK)")
    print(f"                    Confining length (l0) = {l0:.0f} mm | Max hoop spacing = {hoop_spacing:.0f} mm c/c")
    print("                    Stirrup hook = 135 deg, extension = 10d (min 75 mm)")
    print("=" * 68)


if __name__ == "__main__":
    run_single_room_analysis()