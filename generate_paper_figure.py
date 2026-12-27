import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams["figure.dpi"] = 300

# Figure 1: 45-degree two-way slab load distribution (IS 456 Fig. 7)
lx, ly = 3.0, 4.0
fig, ax = plt.subplots(figsize=(6.2, 4.4))
ax.add_patch(patches.Rectangle((0, 0), ly, lx, fill=False, edgecolor="#1f77b4", linewidth=2.5))
m1, m2 = lx / 2.0, ly - lx / 2.0
polys = [
    (patches.Polygon([[0, 0], [0, lx], [m1, lx / 2]], closed=True, facecolor="#f28e8e", alpha=0.65, edgecolor="black"), "Tri\n2.25 m²", m1 * 0.35, lx / 2),
    (patches.Polygon([[ly, 0], [ly, lx], [m2, lx / 2]], closed=True, facecolor="#f28e8e", alpha=0.65, edgecolor="black"), "Tri\n2.25 m²", ly - m1 * 0.35, lx / 2),
    (patches.Polygon([[0, 0], [ly, 0], [m2, lx / 2], [m1, lx / 2]], closed=True, facecolor="#8ab8e6", alpha=0.65, edgecolor="black"), "Trap: 3.75 m²", ly / 2, lx * 0.19),
    (patches.Polygon([[0, lx], [ly, lx], [m2, lx / 2], [m1, lx / 2]], closed=True, facecolor="#8ab8e6", alpha=0.65, edgecolor="black"), "Trap: 3.75 m²", ly / 2, lx * 0.81),
]
for poly, label, tx, ty in polys:
    ax.add_patch(poly)
    ax.text(tx, ty, label, ha="center", va="center", fontsize=8.5, fontweight="bold")
for cx, cy in [(0, 0), (ly, 0), (0, lx), (ly, lx)]:
    ax.plot(cx, cy, "s", color="#7a1c1c", markersize=9)
ax.set_xlim(-0.3, ly + 0.3)
ax.set_ylim(-0.3, lx + 0.3)
ax.set_xlabel("Longer Span, Ly (m)")
ax.set_ylabel("Shorter Span, Lx (m)")
ax.set_title("Fig. 1: Two-Way Slab Load Distribution (IS 456:2000, Fig. 7)")
ax.set_aspect("equal")
plt.tight_layout()
plt.savefig("fig1_load_distribution.png")
plt.close()

# Figure 2: Footing load & seismic base shear comparison
labels = ["Footing Load\n(Factored, kN)", "Seismic Weight W\n(kN)", "Base Shear VB\n(Zone II, kN)"]
red_vals = [117.05, 182.42, 4.56]
aac_vals = [70.48, 120.33, 3.01]
x = range(len(labels))
w = 0.35

fig, ax = plt.subplots(figsize=(6.5, 4.2))
b1 = ax.bar([i - w / 2 for i in x], red_vals, width=w, label="Red Brick (18.85 kN/m³)", color="#c0392b")
b2 = ax.bar([i + w / 2 for i in x], aac_vals, width=w, label="AAC Block (6.0 kN/m³)", color="#27ae60")
ax.set_xticks(list(x))
ax.set_xticklabels(labels)
ax.set_ylabel("Force / Weight (kN)")
ax.set_title("Fig. 2: Red Brick vs. AAC Block Structural Demand")
ax.legend()
for bars in (b1, b2):
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 3, f"{h:.1f}", ha="center", va="bottom", fontsize=8)
plt.tight_layout()
plt.savefig("fig2_brick_vs_aac.png")
plt.close()
print("Saved fig1_load_distribution.png and fig2_brick_vs_aac.png")