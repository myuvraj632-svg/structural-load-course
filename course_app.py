import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import math

st.set_page_config(
    page_title="Structural Load Transfer Course — Interactive Lab",
    layout="wide",
    page_icon="🏗️",
)

st.title("🏗️ Visual Structural Engineering Course: Single-Room Load Transfer")
st.caption("Based on IS 875 (Part 1 & 2):1987 • IS 456:2000 • SP 16:1980 • IS 1893 (Part 1):2002 • IS 13920:1993")

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.header("📐 Room Geometry & Material")
    lx = st.slider("Shorter Span, Lx (m)", 2.5, 6.0, 3.0, 0.5)
    ly = st.slider("Longer Span, Ly (m)", lx, 8.0, 4.0, 0.5)
    height = st.slider("Clear Height (m)", 2.7, 4.2, 3.0, 0.1)
    slab_mm = st.slider("Slab Thickness (mm)", 100, 200, 125, 5)
    beam_b, beam_d = 0.23, 0.30
    col_b, col_d = 0.23, 0.30

    st.divider()
    wall_type = st.radio(
        "Wall Material (IS 875 Part 1)",
        ["Red Brick (18.85 kN/m³)", "AAC Block (6.0 kN/m³)"],
    )
    ll_type = st.selectbox(
        "Occupancy / Live Load (IS 875 Part 2)",
        ["Flat Roof with Access (1.5 kN/m²)", "Residential Room Floor (2.0 kN/m²)"],
    )
    st.divider()
    st.header("🌍 Seismic Settings (IS 1893)")
    zone_map = {
        "Zone II (Z=0.10) — Jaipur": 0.10,
        "Zone III (Z=0.16)": 0.16,
        "Zone IV (Z=0.24) — Delhi": 0.24,
        "Zone V (Z=0.36)": 0.36,
    }
    zone_label = st.selectbox("Seismic Zone", list(zone_map.keys()))
    Z = zone_map[zone_label]
    frame_type = st.radio("Frame Type", ["SMRF (R = 5.0, IS 13920)", "OMRF (R = 3.0)"])
    R = 5.0 if "5.0" in frame_type else 3.0

# --- CALCULATIONS ---
slab_t = slab_mm / 1000.0
gamma_rcc, gamma_plaster = 25.0, 20.4
ll = 1.5 if "1.5" in ll_type else 2.0

dl_slab_total = (slab_t * gamma_rcc) + (0.025 * gamma_plaster) + (0.012 * gamma_plaster)
wu_slab = 1.5 * (dl_slab_total + ll)

ratio = ly / lx
is_two_way = ratio < 2.0

if is_two_way:
    area_short = 0.5 * lx * (lx / 2.0)
    area_long = 0.5 * (ly + (ly - lx)) * (lx / 2.0)
else:
    area_short = 0.0
    area_long = (lx / 2.0) * ly

wu_on_short_beam_slab = area_short * wu_slab
wu_on_long_beam_slab = area_long * wu_slab

wu_beam_per_m = 1.5 * (beam_b * beam_d * gamma_rcc)
total_wu_short_beam = wu_on_short_beam_slab + wu_beam_per_m * lx
total_wu_long_beam = wu_on_long_beam_slab + wu_beam_per_m * ly

wu_col_self = 1.5 * (col_b * col_d * height * gamma_rcc)

w_plaster_m = 0.024 * height * gamma_plaster
w_wall_red_m = 0.23 * height * 18.85 + w_plaster_m
w_wall_aac_m = 0.23 * height * 6.0 + w_plaster_m
w_wall_selected_m = w_wall_red_m if "Red Brick" in wall_type else w_wall_aac_m

wall_len_per_col = (lx / 2.0) + (ly / 2.0)
wu_col_frame_only = (total_wu_short_beam / 2.0) + (total_wu_long_beam / 2.0) + wu_col_self
wu_footing_selected = wu_col_frame_only + wall_len_per_col * (1.5 * w_wall_selected_m)
wu_footing_red = wu_col_frame_only + wall_len_per_col * (1.5 * w_wall_red_m)
wu_footing_aac = wu_col_frame_only + wall_len_per_col * (1.5 * w_wall_aac_m)

# Seismic Weight W (unfactored full DL of roof + half walls & columns; 0% roof LL per IS 1893 Cl. 7.3.2)
perimeter = 2 * (lx + ly)
W_roof_dl = (lx * ly * dl_slab_total) + (perimeter * beam_b * beam_d * gamma_rcc)
W_half_cols = 0.5 * 4 * (col_b * col_d * height * gamma_rcc)
W_red_seismic = W_roof_dl + W_half_cols + (0.5 * perimeter * w_wall_red_m)
W_aac_seismic = W_roof_dl + W_half_cols + (0.5 * perimeter * w_wall_aac_m)

Ta = (0.09 * height) / math.sqrt(lx)
Sa_g = 2.50 if Ta <= 0.55 else (1.36 / Ta)
Ah = (Z * 1.0 * Sa_g) / (2.0 * R)
VB_red = Ah * W_red_seismic
VB_aac = Ah * W_aac_seismic

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Visual Load Path (Slab → Footing)",
    "2️⃣ Red Brick vs AAC Comparison",
    "3️⃣ Real-Life Forces (M22/M33 & Bending)",
    "4️⃣ Seismic Base Shear & IS 13920",
])

with tab1:
    c1, c2 = st.columns([1.2, 1.0])
    with c1:
        st.subheader("IS 456:2000 Fig. 7 — Slab Load Distribution Plan")
        fig, ax = plt.subplots(figsize=(6, 4.5))
        ax.add_patch(patches.Rectangle((0, 0), ly, lx, fill=False, edgecolor="#1f77b4", linewidth=3))

        if is_two_way:
            mid_y1, mid_y2 = lx / 2.0, ly - lx / 2.0
            for poly in [
                patches.Polygon([[0, 0], [0, lx], [mid_y1, lx / 2.0]], closed=True, facecolor="#ff9999", alpha=0.6, edgecolor="black"),
                patches.Polygon([[ly, 0], [ly, lx], [mid_y2, lx / 2.0]], closed=True, facecolor="#ff9999", alpha=0.6, edgecolor="black"),
                patches.Polygon([[0, 0], [ly, 0], [mid_y2, lx / 2.0], [mid_y1, lx / 2.0]], closed=True, facecolor="#99ccff", alpha=0.6, edgecolor="black"),
                patches.Polygon([[0, lx], [ly, lx], [mid_y2, lx / 2.0], [mid_y1, lx / 2.0]], closed=True, facecolor="#99ccff", alpha=0.6, edgecolor="black"),
            ]:
                ax.add_patch(poly)
            ax.text(ly / 2.0, lx * 0.2, f"Trapezoidal\n{area_long:.2f} m²\n({wu_on_long_beam_slab:.1f} kN)", ha="center", va="center", fontsize=9, fontweight="bold")
            ax.text(ly / 2.0, lx * 0.8, f"Trapezoidal\n{area_long:.2f} m²\n({wu_on_long_beam_slab:.1f} kN)", ha="center", va="center", fontsize=9, fontweight="bold")
            ax.text(mid_y1 * 0.38, lx / 2.0, f"Tri\n{area_short:.2f} m²", ha="center", va="center", fontsize=8, fontweight="bold")
            ax.text(ly - mid_y1 * 0.38, lx / 2.0, f"Tri\n{area_short:.2f} m²", ha="center", va="center", fontsize=8, fontweight="bold")
            ax.set_title(f"Two-Way Slab (Ly/Lx = {ratio:.2f} < 2.0) — 45° Lines")
        else:
            ax.axhline(lx / 2.0, color="red", linestyle="--", linewidth=2)
            ax.text(ly / 2.0, lx * 0.25, f"One-Way Half Load\n{area_long:.2f} m²", ha="center", va="center", fontsize=10, fontweight="bold")
            ax.text(ly / 2.0, lx * 0.75, f"One-Way Half Load\n{area_long:.2f} m²", ha="center", va="center", fontsize=10, fontweight="bold")
            ax.set_title(f"One-Way Slab (Ly/Lx = {ratio:.2f} ≥ 2.0)")

        for cx, cy in [(0, 0), (ly, 0), (0, lx), (ly, lx)]:
            ax.plot(cx, cy, "s", color="darkred", markersize=11)

        ax.set_xlim(-0.4, ly + 0.4)
        ax.set_ylim(-0.4, lx + 0.4)
        ax.set_xlabel("Longer Span, Ly (m)")
        ax.set_ylabel("Shorter Span, Lx (m)")
        ax.set_aspect("equal")
        st.pyplot(fig)

    with c2:
        st.subheader("Step-by-Step Load Summary (Factored, ×1.5)")
        st.metric("1. Slab Factored Load (wu)", f"{wu_slab:.2f} kN/m²", f"DL: {dl_slab_total:.2f} + LL: {ll:.2f}")
        st.metric("2. Total Load on 1 Short Beam", f"{total_wu_short_beam:.2f} kN", f"Slab: {wu_on_short_beam_slab:.2f} + Self-wt: {wu_beam_per_m*lx:.2f}")
        st.metric("3. Total Load on 1 Long Beam", f"{total_wu_long_beam:.2f} kN", f"Slab: {wu_on_long_beam_slab:.2f} + Self-wt: {wu_beam_per_m*ly:.2f}")
        st.metric("4. Total Load on 1 Corner Footing", f"{wu_footing_selected:.2f} kN", f"Includes {wall_type.split('(')[0].strip()} wall")

with tab2:
    st.subheader("Red Brick vs. AAC Block — Impact on Foundation Load")
    savings = wu_footing_red - wu_footing_aac
    pct = (savings / wu_footing_red) * 100.0 if wu_footing_red > 0 else 0
    m1, m2, m3 = st.columns(3)
    m1.metric("1 Footing (Red Brick)", f"{wu_footing_red:.2f} kN")
    m2.metric("1 Footing (AAC Block)", f"{wu_footing_aac:.2f} kN")
    m3.metric("Weight Saved per Footing", f"{savings:.2f} kN", f"-{pct:.1f}% lighter!")

    fig2, ax2 = plt.subplots(figsize=(7, 3.5))
    bars = ax2.bar(
        ["Red Brick (18.85 kN/m³)", "AAC Block (6.0 kN/m³)"],
        [wu_footing_red, wu_footing_aac],
        color=["#c0392b", "#27ae60"],
        width=0.5,
    )
    ax2.set_ylabel("Factored Load on 1 Footing (kN)")
    ax2.set_title("Lower Dead Load = Lower Footing & Seismic Force")
    for bar in bars:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2.0, h + 2, f"{h:.1f} kN", ha="center", fontweight="bold")
    st.pyplot(fig2)

with tab3:
    st.subheader("Real-Life Structural Behaviour (IS 456 & IS 13920)")
    colA, colB = st.columns(2)
    with colA:
        st.markdown("### ↔️ In-Plane vs Out-of-Plane")
        st.info(
            "**In-Plane Bending (Strong):** Force pushes parallel to the wall's length (like pushing a book edge-on). Shear walls resist earthquakes this way.\n\n"
            "**Out-of-Plane Bending (Weak):** Force pushes perpendicular to the wall's flat face. If not tied to columns/beams, the wall can topple."
        )
        st.markdown("### 🔄 M22 vs M33 Moments in Columns")
        st.success(
            "**M22:** Bending moment about the column's local 2-axis.\n\n"
            "**M33:** Bending moment about the column's local 3-axis.\n\n"
            "Corner columns carry **Biaxial Bending (M22 + M33)** from both the Short and Long beams."
        )
    with colB:
        st.markdown("### 📏 Minimum Eccentricity (IS 456 Cl. 25.4)")
        e_x = max((height * 1000.0) / 500.0 + (col_d * 1000.0) / 30.0, 20.0)
        e_y = max((height * 1000.0) / 500.0 + (col_b * 1000.0) / 30.0, 20.0)
        st.write(f"For a **{height:.1f} m** tall column (`230 × 300 mm`):")
        st.write(f"* Along `300 mm` side ($e_{{\\min,x}}$): **`{e_x:.1f} mm`**")
        st.write(f"* Along `230 mm` side ($e_{{\\min,y}}$): **`{e_y:.1f} mm`**")
        st.warning("Even if a column looks perfectly centered on the drawing, IS 456 requires designing for at least **20 mm** eccentricity.")

with tab4:
    st.subheader("IS 1893 (Part 1):2002 — Seismic Base Shear ($V_B = A_h \\cdot W$)")
    s1, s2, s3 = st.columns(3)
    s1.metric("Fundamental Period (Ta)", f"{Ta:.3f} s", f"Sa/g = {Sa_g:.2f}")
    s2.metric("Seismic Coefficient (Ah)", f"{Ah:.4f}", f"{Ah*100:.2f}% of W")
    s3.metric("Base Shear Saved (AAC vs Red)", f"{VB_red - VB_aac:.2f} kN")

    c_red, c_aac = st.columns(2)
    c_red.error(f"**Red Brick Building**\n\nSeismic Weight ($W$): **{W_red_seismic:.1f} kN**\n\nBase Shear ($V_B$): **{VB_red:.2f} kN**")
    c_aac.success(f"**AAC Block Building**\n\nSeismic Weight ($W$): **{W_aac_seismic:.1f} kN**\n\nBase Shear ($V_B$): **{VB_aac:.2f} kN**")

    st.markdown("### 🛡️ Key Ductile Detailing Rules (IS 13920:1993)")
    st.write("* **135° Hooks (Cl. 3.4 & 6.3.1):** Every stirrup/hoop must have a 135° hook with `10d` (min `75 mm`) extension into the core.")
    st.write("* **Confining Zone (Cl. 6.3.5 & 7.4.6):** Closely spaced hoops (`≤ 100 mm c/c` in columns) near joints where hinges form.")
    st.write("* **Lap Splices (Cl. 6.2.6 & 7.2.1):** Keep column laps only in the central half of column height; never lap inside beam-column joints.")