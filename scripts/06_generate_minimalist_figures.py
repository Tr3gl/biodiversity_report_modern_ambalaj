"""
Script 06: Minimalist, Publication-Grade Scientific Figures (300 DPI)
for Modern Ambalaj 2025-2026 Biodiversity Assessment (English Review Draft).

Style: Clean academic journal aesthetic (Science of The Total Environment / Ecological Indicators):
  - Pure white background, thin 0.7 pt axes, top/right spines removed
  - Muted, colorblind-safe scientific palette (slate, steel blue, terracotta, sage, ochre)
  - Crisp contour outlines for QGIS masks (no opaque neon blobs)
  - Tightly zoomed spatial frames around Modern Ambalaj roofs & control zones

Outputs saved to both:
  - figures_modern/
  - C:/Users/AdminSAF/.gemini/antigravity/brain/098e22e7-c578-41d8-a7ac-c9374cc0eb26/figures_modern/
"""

import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap

# Global minimalist publication rcParams
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.5,
    "axes.linewidth": 0.7,
    "axes.edgecolor": "#333333",
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.fontsize": 7.8,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 300,
})

OUT_LOCAL = "figures_modern"
OUT_ART = r"C:\Users\AdminSAF\.gemini\antigravity\brain\098e22e7-c578-41d8-a7ac-c9374cc0eb26\figures_modern"
os.makedirs(OUT_LOCAL, exist_ok=True)
os.makedirs(OUT_ART, exist_ok=True)

# Muted scientific palette
C_SLATE  = "#2C3E50"
C_BLUE   = "#3B6E8C"
C_TERRA  = "#B84A39"
C_SAGE   = "#4A7C59"
C_OCHRE  = "#C48B28"
C_GRAY   = "#7F8C8D"
C_LGRAY  = "#E6E9EC"


def save_fig(fig, filename):
    p1 = os.path.join(OUT_LOCAL, filename)
    p2 = os.path.join(OUT_ART, filename)
    fig.savefig(p1, dpi=300, bbox_inches="tight")
    shutil.copy2(p1, p2)
    plt.close(fig)
    print(f"Saved -> {p1}")


def clean_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", linewidth=0.5, color="#DCDFE4", alpha=0.8)
    ax.set_axisbelow(True)


# =============================================================================
# FIG 1: WRI Aqueduct 4.0 Multi-Indicator Water Risk Heatmap (All 7 Sites)
# =============================================================================
def make_fig1_aqueduct():
    df = pd.read_csv(os.path.join("data", "gbif_obis", "aqueduct4_all_sites.csv"))
    order = [
        "Kayseri_OSB", "Manisa_OSB", "Bursa_Nilufer",
        "Eskisehir_OSB", "Corlu_Ergene", "Gebze_Kocaeli", "Sakarya_Arifiye"
    ]
    labels_map = {
        "Kayseri_OSB":     "Kayseri OSB (Report: Med*)",
        "Manisa_OSB":      "Manisa OSB (Report: High)",
        "Bursa_Nilufer":   "Bursa / Nilufer (Report: Med)",
        "Eskisehir_OSB":   "Eskisehir OSB (Report: High)",
        "Corlu_Ergene":    "Corlu / Ergene (Report: High)",
        "Gebze_Kocaeli":   "Gebze / Kocaeli (Report: Low*)",
        "Sakarya_Arifiye": "Sakarya / Arifiye (Report: Low*)",
    }
    df = df.set_index("site").loc[order].reset_index()

    cols = ["bws_mean", "bwd_mean", "rfr_max", "drr_mean", "cep_mean", "phys_qty_mean", "overall_tot_mean"]
    col_labels = [
        "Baseline\nWater Stress", "Water\nDepletion", "Riverine Flood\n(Max Sub-basin)",
        "Drought\nRisk", "Coastal\nEutrophication", "Physical\nQuantity", "Overall\nRisk Score"
    ]
    mat = df[cols].values.astype(float)

    # Custom muted scientific heatmap (cream -> ochre -> terracotta)
    cmap = LinearSegmentedColormap.from_list("sci_risk", ["#F5F7F6", "#D9E4DD", "#F2DFB6", "#D98A54", "#9E342A"])

    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    im = ax.imshow(mat, cmap=cmap, vmin=0.5, vmax=4.6, aspect="auto")

    ax.set_xticks(np.arange(len(col_labels)))
    ax.set_xticklabels(col_labels)
    ax.set_yticks(np.arange(len(df)))
    ax.set_yticklabels([labels_map[s] for s in df["site"]])
    ax.tick_params(length=0)

    # Thin white cell separators
    for edge in np.arange(-0.5, len(col_labels), 1):
        ax.axvline(edge, color="white", linewidth=1.2)
    for edge in np.arange(-0.5, len(df), 1):
        ax.axhline(edge, color="white", linewidth=1.2)
    for sp in ax.spines.values():
        sp.set_visible(False)

    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            txt_color = "white" if val >= 3.45 else "#1F2933"
            weight = "bold" if (val >= 3.0 or j == len(cols) - 1) else "normal"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", color=txt_color, fontsize=8.3, fontweight=weight)

    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    cbar.outline.set_linewidth(0.5)
    cbar.set_label("WRI Aqueduct 4.0 Score (0–5)", fontsize=8)
    cbar.set_ticks([1, 2, 3, 4])
    cbar.set_ticklabels(["1 (Low)", "2 (Low-Med)", "3 (High)", "4 (Ext. High)"])

    ax.set_title("Multi-Indicator Water Risk Profile Across Modern Ambalaj Facilities (WRI Aqueduct 4.0)", pad=10, loc="left")
    fig.text(0.01, -0.04, "*Discrepancy vs. single-metric water stress map in Modern Ambalaj 2024–2025 Sustainability Report (p. 55). Scale: 0–1 Low, 1–2 Low-Med, 2–3 Med-High, 3–4 High, 4–5 Ext. High.",
             fontsize=7, color="#555555")
    save_fig(fig, "fig1_aqueduct_water_risk.png")


# =============================================================================
# FIG 2: Sakarya Zoomed-In Thermal BACI (2021 vs 2024 vs 2025 + dLST + Context)
# =============================================================================
def make_fig2_sakarya_zoom():
    z21 = np.load(os.path.join("data", "composites", "sakarya_2021_summer.npz"))
    z24 = np.load(os.path.join("data", "composites", "sakarya_2024_summer.npz"))
    z25 = np.load(os.path.join("data", "composites", "sakarya_2025_summer.npz"))

    roof = z24["roof_mask"]
    ctrl = z24["control_mask"]
    ys, xs = np.where(roof)
    cy, cx = int(ys.mean()), int(xs.mean())

    # Tight 1.1 km x 1.1 km zoom around Modern Ambalaj Sakarya roof (110 x 110 px at 10 m)
    half = 55
    r0, r1 = max(0, cy - half), min(roof.shape[0], cy + half)
    c0, c1 = max(0, cx - half), min(roof.shape[1], cx + half)

    fig = plt.figure(figsize=(10.2, 7.0))
    gs = fig.add_gridspec(2, 3, width_ratios=[1, 1, 0.78], wspace=0.14, hspace=0.48)

    lst_cmap  = LinearSegmentedColormap.from_list("sci_lst",  ["#2B5C8F", "#74ADD1", "#F7F3D7", "#E68A4A", "#9E2A2B"])
    dlst_cmap = LinearSegmentedColormap.from_list("sci_dlst", ["#2B5C8F", "#92C5DE", "#F7F7F7", "#F4A582", "#B2182B"])

    dlst_24_21 = z24["lst"][r0:r1, c0:c1] - z21["lst"][r0:r1, c0:c1]

    panels = [
        (0, 0, z21["lst"][r0:r1, c0:c1], lst_cmap,  28.0, 52.0, "a) LST (°C) — Summer 2021 (Pre-OSB Lot)\nParcel: 39.0 °C (-4.5 °C vs. urban/OSB)"),
        (0, 1, z24["lst"][r0:r1, c0:c1], lst_cmap,  28.0, 52.0, "b) LST (°C) — Summer 2024 (Post Cool Roof)\nRoof: 48.7 °C (+4.5 °C vs. urban/OSB)"),
        (1, 0, z25["lst"][r0:r1, c0:c1], lst_cmap,  28.0, 52.0, "c) LST (°C) — Summer 2025 (Full Operation)\nRoof: 48.5 °C (+5.0 °C vs. urban/OSB)"),
        (1, 1, dlst_24_21,               dlst_cmap, -6.0, 14.0, "d) Net Thermal Shift ΔLST (2024 − 2021)\nLocalized roof shift: +9.6 °C (OSB zoned)"),
    ]

    roof_crop = roof[r0:r1, c0:c1].astype(float)
    im_lst = im_dlst = None

    for row_i, col_i, arr, cmap, vmin, vmax, title in panels:
        ax = fig.add_subplot(gs[row_i, col_i])
        im = ax.imshow(arr, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
        if (row_i, col_i) == (0, 0):
            im_lst = im
        if (row_i, col_i) == (1, 1):
            im_dlst = im
        ax.contour(roof_crop, levels=[0.5], colors=["#111111"], linewidths=1.35)
        ax.contour(roof_crop, levels=[0.5], colors=["white"], linewidths=0.5, linestyles="--")
        ax.set_title(title, fontsize=8.1, loc="left", pad=5)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_linewidth(0.6)
            sp.set_color("#444444")
        ax.plot([8, 28], [arr.shape[0] - 8, arr.shape[0] - 8], color="white", lw=2.5)
        ax.plot([8, 28], [arr.shape[0] - 8, arr.shape[0] - 8], color="#111111", lw=1.2)
        ax.text(18, arr.shape[0] - 11.5, "200 m", ha="center", va="bottom", fontsize=7,
                color="#111111", bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.8))

    # Right column: full corridor context map (LST 2024) showing roof_mask, urban/OSB & oxbow control_mask
    ax_ctx = fig.add_subplot(gs[:, 2])
    ax_ctx.imshow(z24["lst"], cmap=lst_cmap, vmin=28.0, vmax=52.0, interpolation="nearest")
    ax_ctx.contour(roof.astype(float), levels=[0.5], colors=["#111111"], linewidths=1.2)
    ax_ctx.contour(ctrl.astype(float), levels=[0.5], colors=["#FFFFFF"], linewidths=1.2)
    rect = patches.Rectangle((c0, r0), c1 - c0, r1 - r0, linewidth=0.9, edgecolor="#111111", facecolor="none", linestyle="--")
    ax_ctx.add_patch(rect)
    ax_ctx.text(cx + 15, cy - 30, "Main hall (5.48 ha)\n48.7 °C (indicative LST)", fontsize=6.9, color="#111111",
                bbox=dict(facecolor="white", alpha=0.84, edgecolor="#444444", lw=0.5, pad=1.5))
    cy_c, cx_c = np.where(ctrl)
    ax_ctx.text(int(cx_c.mean()) + 35, int(cy_c.mean()), "Oxbow ambient\nwater ref. (18.2 ha)\n30.8 °C", fontsize=7.0, color="#111111",
                bbox=dict(facecolor="white", alpha=0.84, edgecolor="#444444", lw=0.5, pad=1.5))
    ax_ctx.set_title("e) Corridor Context (LST 2024)\nPlant vs. OSB & Ambient Water Ref.", fontsize=8.0, loc="left", pad=5)
    ax_ctx.set_xticks([])
    ax_ctx.set_yticks([])
    for sp in ax_ctx.spines.values():
        sp.set_linewidth(0.6)
        sp.set_color("#444444")
    ax_ctx.plot([25, 125], [z24["lst"].shape[0] - 25, z24["lst"].shape[0] - 25], color="white", lw=2.5)
    ax_ctx.plot([25, 125], [z24["lst"].shape[0] - 25, z24["lst"].shape[0] - 25], color="#111111", lw=1.2)
    ax_ctx.text(75, z24["lst"].shape[0] - 35, "1 km", ha="center", va="bottom", fontsize=7.2,
                color="#111111", bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.8))

    # Compact horizontal colorbars
    cax1 = fig.add_axes([0.14, 0.535, 0.45, 0.015])
    cb1 = fig.colorbar(im_lst, cax=cax1, orientation="horizontal")
    cb1.outline.set_linewidth(0.5)
    cb1.set_label("Landsat 8/9 Land Surface Temperature — Panels a, b, c, e (°C)", fontsize=7.4, labelpad=1)
    cb1.ax.tick_params(labelsize=7, length=2)

    cax2 = fig.add_axes([0.14, 0.048, 0.45, 0.015])
    cb2 = fig.colorbar(im_dlst, cax=cax2, orientation="horizontal")
    cb2.outline.set_linewidth(0.5)
    cb2.set_label("Net Surface Temperature Shift ΔLST (2024 − 2021) — Panel d (°C)", fontsize=7.4, labelpad=1)
    cb2.ax.tick_params(labelsize=7, length=2)

    fig.suptitle("Sakarya / Arifiye (Modern Ambalaj): Thermal BACI Transformation vs. Urban/OSB Matrix (10 m Grid)",
                 fontsize=9.8, fontweight="bold", x=0.06, ha="left", y=0.97)
    save_fig(fig, "fig2_sakarya_zoomed_satellite.png")


# =============================================================================
# FIG 3: Corlu Spatial Masks + Multi-Year Urban/OSB SUHI & Forest Drought Trends
# =============================================================================
def make_fig3_corlu_and_trends():
    z24 = np.load(os.path.join("data", "composites", "corlu_2024_summer.npz"))
    df  = pd.read_csv(os.path.join("data", "summary", "summary_metrics.csv"))

    roof = z24["roof_mask"]
    ctrl = z24["control_mask"]
    r0, r1, c0, c1 = 35, 145, 50, 160

    ndvi_cmap = LinearSegmentedColormap.from_list("sci_ndvi", ["#8C510A", "#DFC27D", "#F5F5F5", "#80CDC1", "#1B7837"])
    lst_cmap  = LinearSegmentedColormap.from_list("sci_lst",  ["#2B5C8F", "#74ADD1", "#F7F3D7", "#E68A4A", "#9E2A2B"])

    fig = plt.figure(figsize=(10.8, 6.2))
    gs = fig.add_gridspec(2, 2, width_ratios=[0.85, 1.32], wspace=0.44, hspace=0.40)

    # Top-left: Corlu zoomed LST + masks (Roof vs Urban/OSB vs Forest)
    ax1 = fig.add_subplot(gs[0, 0])
    im1 = ax1.imshow(z24["lst"][r0:r1, c0:c1], cmap=lst_cmap, vmin=34.0, vmax=52.0, interpolation="nearest")
    ax1.contour(roof[r0:r1, c0:c1].astype(float), levels=[0.5], colors=["#111111"], linewidths=1.3)
    ax1.contour(ctrl[r0:r1, c0:c1].astype(float), levels=[0.5], colors=["white"], linewidths=1.3)
    ax1.set_title("a) Corlu — Zoomed LST °C (Summer 2024)\nRoof: 48.6 °C | OSB: 47.1 °C | Forest: 40.8 °C",
                  fontsize=7.9, loc="left", pad=5)
    ax1.set_xticks([]); ax1.set_yticks([])
    for sp in ax1.spines.values():
        sp.set_linewidth(0.6); sp.set_color("#444444")
    ax1.plot([8, 28], [102, 102], color="white", lw=2.5)
    ax1.plot([8, 28], [102, 102], color="#111111", lw=1.2)
    ax1.text(18, 99, "200 m", ha="center", va="bottom", fontsize=6.8, color="#111111",
             bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.6))
    cb1 = fig.colorbar(im1, ax=ax1, fraction=0.044, pad=0.03)
    cb1.outline.set_linewidth(0.5); cb1.set_label("LST (°C)", fontsize=7.5)

    # Bottom-left: Corlu untouched forest control vegetation map (drought stress context)
    ax2 = fig.add_subplot(gs[1, 0])
    im2 = ax2.imshow(z24["ndvi"][r0:r1, c0:c1], cmap=ndvi_cmap, vmin=-0.1, vmax=0.80, interpolation="nearest")
    ax2.contour(roof[r0:r1, c0:c1].astype(float), levels=[0.5], colors=["#111111"], linewidths=1.1, linestyles="--")
    ax2.contour(ctrl[r0:r1, c0:c1].astype(float), levels=[0.5], colors=["#1B7837"], linewidths=1.4)
    ax2.set_title("b) Corlu — Control Forest Condition (2024)\nGreen: Untouched forest (2.3 ha; drought stress)",
                  fontsize=7.9, loc="left", pad=5)
    ax2.set_xticks([]); ax2.set_yticks([])
    for sp in ax2.spines.values():
        sp.set_linewidth(0.6); sp.set_color("#444444")
    ax2.plot([8, 28], [102, 102], color="white", lw=2.5)
    ax2.plot([8, 28], [102, 102], color="#111111", lw=1.2)
    ax2.text(18, 99, "200 m", ha="center", va="bottom", fontsize=6.8, color="#111111",
             bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.6))
    cb2 = fig.colorbar(im2, ax=ax2, fraction=0.044, pad=0.03)
    cb2.outline.set_linewidth(0.5); cb2.set_label("NDVI (Forest)", fontsize=7.5)

    # Prepare multi-year summer series including Roof vs Urban/OSB Sealed Matrix
    sak = df[(df["site"] == "sakarya") & (df["period"].str.endswith("_summer"))].copy()
    sak["year"] = sak["period"].str[:4].astype(int)
    sak["dT_vs_urban"] = sak["lst_roof_C"] - sak["lst_sealed_bg_C"]
    cor = df[(df["site"] == "corlu") & (df["period"].str.endswith("_summer"))].copy()
    cor["year"] = cor["period"].str[:4].astype(int)
    cor["dT_vs_urban"] = cor["lst_roof_C"] - cor["lst_sealed_bg_C"]

    # Top-right: Roof vs Surrounding Urban/OSB Sealed Matrix & Vegetation (BACI dT)
    ax3 = fig.add_subplot(gs[0, 1])
    ax3.axvspan(2022.0, 2023.4, color="#F3ECEB", alpha=0.85, label="Sakarya plant construction")
    ax3.axhline(0.0, color="#666666", lw=0.85, ls=":")
    ax3.plot(sak["year"], sak["dT_vs_urban"],    marker="o", ms=5.2, lw=1.9, color=C_TERRA, label="Sakarya: Roof vs. Urban/OSB matrix (-4.5 -> +5.0 °C)")
    ax3.plot(cor["year"], cor["dT_vs_urban"],    marker="^", ms=5.0, lw=1.6, ls="--", color=C_BLUE, label="Corlu: Roof vs. Urban/OSB matrix (+2.9 -> -0.2 °C)")
    ax3.plot(sak["year"], sak["dT_roof_vs_veg"], marker="s", ms=4.5, lw=1.4, color=C_SLATE, label="Sakarya: Roof vs. local vegetation (+4.6 -> +12.2 °C)")
    ax3.set_ylabel("Summer ΔT (°C)")
    ax3.set_ylim(-6.5, 16.5)
    ax3.set_xticks([2019, 2020, 2021, 2022, 2023, 2024, 2025])
    ax3.set_title("c) Plant Roof vs. Surrounding Urban/OSB Sealed Matrix & Vegetation (ΔT)", fontsize=8.3, loc="left", pad=5)
    clean_axes(ax3)
    ax3.legend(loc="upper left", ncol=1, fontsize=6.9)

    # Bottom-right: Untouched Natural Control Drought Monitoring (NO parcel NDVI!)
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.plot(cor["year"], cor["ndvi_control"], marker="^", ms=5.2, lw=1.8, color=C_SAGE,  label="Corlu: Untouched forest NDVI (0.60 -> 0.40)")
    ax4.plot(sak["year"], sak["ndmi_veg"],     marker="s", ms=4.8, lw=1.5, color=C_BLUE,  label="Sakarya: Natural vegetation moisture (NDMI)")
    ax4.plot(cor["year"], cor["ndmi_veg"],     marker="D", ms=4.8, lw=1.6, ls="--", color=C_OCHRE, label="Corlu: Natural vegetation moisture (NDMI -> 0.09)")
    ax4.set_ylabel("Natural Vegetation Index")
    ax4.set_xlabel("Year (Peak Summer Composite, Jul 15 – Aug 31)")
    ax4.set_ylim(0.02, 0.88)
    ax4.set_xticks([2019, 2020, 2021, 2022, 2023, 2024, 2025])
    ax4.set_title("d) Untouched Natural Vegetation Drought Monitoring (Control Forest NDVI & NDMI)", fontsize=8.3, loc="left", pad=5)
    clean_axes(ax4)
    ax4.legend(loc="upper right", ncol=1, fontsize=6.9)

    fig.suptitle("Corlu / Ergene Spatial Masks and Multi-Year Urban/OSB SUHI & Drought Time Series (2019–2025)",
                 fontsize=9.8, fontweight="bold", x=0.05, ha="left", y=0.98)
    save_fig(fig, "fig3_corlu_and_baci_trends.png")


# =============================================================================
# FIG 4: 5-Site Biodiversity, Endemism (DKMP + IUCN EOO) & Invasives Gradient
# =============================================================================
def make_fig4_biodiversity():
    sites = ["Eskisehir\n(Irano-Tur.)", "Manisa\n(Medit.)", "Sakarya\n(Euxine)", "Zonguldak PM6\n(Upstream)", "Corlu\n(Thrace)"]
    dkmp_endemics = [221, 124, 80, 17, 11]        # Official DKMP provincial endemic flora (Sakarya 72-88 midpoint 80)
    eoo_inside    = [13, 4, 6, 1, 0]              # Live strict TR endemics with factory_inside_EOO == True
    strict_80km   = [26, 10, 25, 11, 3]           # Live strict TR endemics <= 80 km

    inv_15 = [45, 29, 44, 9, 11]
    inv_30 = [50, 86, 80, 20, 40]
    inv_50 = [55, 119, 100, 37, 66]
    inv_80 = [70, 175, 144, 47, 124]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.1), gridspec_kw={"wspace": 0.28})
    x = np.arange(len(sites))

    # Panel A: Official Provincial Endemism + Strict EOO overlap (secondary axis for clean readability)
    b1 = ax1.bar(x - 0.18, dkmp_endemics, width=0.34, color=C_SLATE, alpha=0.88, label="DKMP Provincial Endemic Flora")
    ax1.set_ylabel("Official Provincial Endemic Plants (DKMP)", color=C_SLATE)
    ax1.set_xticks(x); ax1.set_xticklabels(sites, fontsize=7.8)
    ax1.set_ylim(0, 255)
    clean_axes(ax1)

    ax1_r = ax1.twinx()
    b2 = ax1_r.bar(x + 0.18, eoo_inside, width=0.34, color=C_TERRA, alpha=0.90, label="Strict TR Endemics (Factory inside IUCN EOO)")
    ax1_r.set_ylabel("Strict TR Endemics Overlapping Facility EOO", color=C_TERRA)
    ax1_r.set_ylim(0, 16)
    ax1_r.spines["top"].set_visible(False)
    ax1_r.spines["right"].set_color(C_TERRA)
    ax1_r.tick_params(axis="y", colors=C_TERRA)

    for rect, val in zip(b1, dkmp_endemics):
        ax1.text(rect.get_x() + rect.get_width()/2, val + 4, f"{val}", ha="center", va="bottom", fontsize=7.5, color=C_SLATE)
    for rect, val in zip(b2, eoo_inside):
        ax1_r.text(rect.get_x() + rect.get_width()/2, val + 0.3, f"{val}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=C_TERRA)

    lines = [b1, b2]
    ax1.legend(lines, ["Provincial Endemic Flora (DKMP)", "Strict TR Endemics (Inside EOO)"], loc="upper right", fontsize=7.3)
    ax1.set_title("a) Biogeographical Endemism & IUCN EOO Overlap", loc="left", pad=8)

    # Panel B: Invasive Alien Species accumulation across radii (15 -> 30 -> 50 -> 80 km)
    radii = [15, 30, 50, 80]
    series = [
        ("Manisa OSB", inv_15[1], inv_30[1], inv_50[1], inv_80[1], C_TERRA, "o"),
        ("Sakarya / Arifiye", inv_15[2], inv_30[2], inv_50[2], inv_80[2], C_SLATE, "s"),
        ("Corlu / Ergene", inv_15[4], inv_30[4], inv_50[4], inv_80[4], C_BLUE, "^"),
        ("Eskisehir OSB", inv_15[0], inv_30[0], inv_50[0], inv_80[0], C_SAGE, "D"),
        ("Zonguldak PM6", inv_15[3], inv_30[3], inv_50[3], inv_80[3], C_OCHRE, "v"),
    ]
    for name, v15, v30, v50, v80, col, mk in series:
        ax2.plot(radii, [v15, v30, v50, v80], marker=mk, ms=5, lw=1.6, color=col, label=name)

    ax2.set_xlabel("Buffer Radius Around Facility (km)")
    ax2.set_ylabel("Recorded Invasive Alien Species (iNaturalist)")
    ax2.set_xticks(radii)
    ax2.set_ylim(0, 195)
    clean_axes(ax2)
    ax2.legend(loc="upper left", fontsize=7.5)
    ax2.set_title("b) Invasive Alien Species Pressure by Radius", loc="left", pad=8)

    fig.suptitle("Cross-Site Biodiversity Sensitivity Across Modern Ambalaj Operations & Upstream Nodes",
                 fontsize=10, fontweight="bold", x=0.05, ha="left", y=1.02)
    save_fig(fig, "fig4_biodiversity_5sites.png")


# =============================================================================
# FIG 5: Minimalist Original Bow-Tie + TNFD LEAP Risk Management Diagram (Sec 4)
# =============================================================================
def make_fig5_bowtie():
    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")

    def draw_box(x, y, w, h, text, fc="white", ec=C_SLATE, lw=0.9, fs=7.2, fw="normal", tc="#1F2933"):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=0.8",
                                     facecolor=fc, edgecolor=ec, linewidth=lw)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, fontweight=fw, color=tc, linespacing=1.25)

    # Top TNFD LEAP stage header bar (subtle minimalist line labels)
    stages = [
        (1, 21, "TNFD: EVALUATE\nDirect & Upstream Drivers"),
        (24, 17, "PREVENTIVE BARRIERS\n(Avoid / Minimize)"),
        (43, 14, "CENTRAL RISK\n(Assess)"),
        (59, 17, "MITIGATION & NbS\n(Restore / Buffer)"),
        (78, 21, "TNFD: LOCATE\nPathway-Filtered Receptors"),
    ]
    for sx, sw, stxt in stages:
        ax.text(sx + sw/2, 58.2, stxt, ha="center", va="center", fontsize=7.6, fontweight="bold", color=C_SLATE)
        ax.plot([sx + 0.5, sx + sw - 0.5], [54.6, 54.6], color="#BDC3C7", lw=0.9)

    # Left: 5 IPBES-aligned Drivers
    threats = [
        "1. Pluvial Runoff & Roof Heat\nSakarya 5.48 ha hall (6.4 ha closed)\n~1.16–1.35 m³/s storm surge",
        "2. Water Stress & Zero Reuse\n0 m³ reused; 106k m³ GW\nScope 3 MK Corlu 2.87M m³ + coal",
        "3. Chemical Sludge & Fire Runoff\n2,702 t/yr hazardous sludge\nCorrugated/trim-scrap fire risk",
        "4. Invasive Hitchhikers\nExport/import WPM (TR 1.05%*)\n1,509 t/yr pallet waste; ~1k trucks/d",
        "5. Forest & Agri Supply Chain\n14% virgin fiber (~121.5k t/yr)\nStarch share: ~1.8–2.7k ha maize",
    ]
    prev_barriers = [
        "Active-Controlled Cistern\n+ Bifacial PV & Cool-Roof Wash",
        "Closed-Loop WWTP Reuse\n(0% -> 30%) + ZDHC / Ink R&D",
        "110% Chemical Bunding +\nFire-Runoff Shut-Off Valve",
        "ISPM-15 Export/Import Check +\nCardboard Pallets + Clean Pads",
        "EUDR Standalone-Box DDS +\nPPWR Food-Contact PFAS-Free",
    ]
    mit_barriers = [
        "2,500 m² Stormwater Polishing\nBuffer (NOT ecological trap)",
        "Biochar Bioswales on Truck\nAprons (NbS-2: 6PPD-q / TSS)",
        "Climate-Matched Native Belt +\nPollinator Meadow + <2700 K / UV",
        "Perimeter Pest Traps (Arifiye\n& Corlu) + NZ Container Hygiene",
        "WFD Diatom / Lab Monitoring\n+ SYGM Flood & IDF Calibration",
    ]
    receptors = [
        "Lower Sakarya & Poyrazlar Lake\nL. kosswigi (0 km range); 9 fish spp.\nHanlikoy Sit (1.67 km); 88 birds",
        "Ergene Basin & Marmara ÖÇKB\n40–70 m GW drop; HMMM* screen\nB. marmarensis & Demirel (2023)",
        "Portfolio Screening Basins\nEskisehir (221 plants, 8 fish)\nManisa -> Gediz Ramsar (43.5 km)",
        "Arifiye Hazelnut Orchards\nA. chinensis (200 adults, 2024)\nH. halys (8,490 eggs, 17 orchards)",
        "Global Hotspots & Market Access\nSE USA / Brazil endemics\nEUDR Dec 2026 & PPWR",
    ]

    ys = [44.5, 34.0, 23.5, 13.0, 2.5]
    bh = 8.2

    # Central knot
    draw_box(43.2, 21.5, 13.6, 13.0,
             "CUMULATIVE\nBIODIVERSITY &\nECOSYSTEM\nDEGRADATION\n\n(ESRS E4 / TSRS 1)",
             fc="#F9F1F0", ec=C_TERRA, lw=1.4, fs=7.4, fw="bold", tc=C_TERRA)

    for y, t_txt, p_txt, m_txt, r_txt in zip(ys, threats, prev_barriers, mit_barriers, receptors):
        draw_box(1.0,  y, 21.0, bh, t_txt, fc="#F8F9FA", ec=C_SLATE, lw=0.75, fs=6.5)
        draw_box(24.0, y, 17.2, bh, p_txt, fc="#F2F7F4", ec=C_SAGE,  lw=0.80, fs=6.1)
        draw_box(58.8, y, 17.2, bh, m_txt, fc="#F2F6FA", ec=C_BLUE,  lw=0.80, fs=6.1)
        draw_box(78.0, y, 21.0, bh, r_txt, fc="#FAF6F0", ec=C_OCHRE, lw=0.75, fs=6.5)

        yc = y + bh/2
        # Arrows: Driver -> Preventive -> Knot -> Mitigation -> Receptor
        ax.annotate("", xy=(23.9, yc), xytext=(22.1, yc), arrowprops=dict(arrowstyle="->", color="#666666", lw=0.75))
        ax.annotate("", xy=(43.1, 28.0 + (yc - 28.0)*0.22), xytext=(41.3, yc),
                    arrowprops=dict(arrowstyle="->", color="#666666", lw=0.75))
        ax.annotate("", xy=(58.7, yc), xytext=(56.9, 28.0 + (yc - 28.0)*0.22),
                    arrowprops=dict(arrowstyle="->", color="#666666", lw=0.75))
        ax.annotate("", xy=(77.9, yc), xytext=(76.1, yc), arrowprops=dict(arrowstyle="->", color="#666666", lw=0.75))

    ax.set_title("Integrated Bow-Tie & TNFD LEAP Biodiversity Risk Management Framework — Modern Ambalaj (2025–2026)",
                 fontsize=9.8, fontweight="bold", loc="left", pad=6)
    save_fig(fig, "fig5_bowtie_tnfd_risk_diagram.png")


# =============================================================================
# FIG 6: Quantitative Biodiversity Risk Matrix + NbS Engineering Flow Schematic
# =============================================================================
def make_fig6_risk_and_nbs():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 5.0), gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.16})

    # --- Panel A: Clean 5x5 Risk Matrix (numbered markers + clean key below -> ZERO overlaps!) ---
    grid = np.zeros((5, 5))
    for r in range(5):
        for c in range(5):
            grid[r, c] = (r + 1) * (c + 1)
    rmap = LinearSegmentedColormap.from_list("rmat", ["#EDF4EE", "#F7F1D5", "#F2CEAA", "#DC8E78"])
    ax1.imshow(grid, origin="lower", cmap=rmap, extent=[0.5, 5.5, 0.5, 5.5], aspect="auto", alpha=0.85)
    for v in [1.5, 2.5, 3.5, 4.5]:
        ax1.axhline(v, color="white", lw=1.0)
        ax1.axvline(v, color="white", lw=1.0)

    # (Likelihood y [1-5 int], Weighted Consequence x [0.5*(C_imp+C_fin)], Code, Short description)
    # Tiny deterministic visual offset (+/-0.14) only where risks share exact (L, C_w)
    risks = [
        (4.16, 4.00, "R1", "Virgin fiber (14%) & EUDR standalone boxes (16.0)"),
        (4.00, 3.84, "R2", "Zero water reuse (0 m³) in stressed basins (16.0)"),
        (3.84, 4.14, "R3", "Upstream MK Corlu GW & coal — Scope 3 (16.0)"),
        (4.00, 3.42, "R4", "Invasive pests via export/import WPM & trucks (14.0)"),
        (3.00, 4.50, "R5", "Sakarya pluvial surge & outfall backwater (13.5)"),
        (4.00, 3.00, "R6", "Hazardous sludge (2,702 t), PPWR & HMMM* (12.0)"),
        (3.00, 4.00, "R7", "Corrugated/trim-scrap fires & fire-runoff (12.0)"),
        (3.14, 3.00, "R8", "Indicative roof microclimate & albedo aging (9.0)"),
        (2.86, 3.00, "R9", "Corn starch share (~1.8–2.7k ha maize) (9.0)"),
        (3.00, 2.50, "R10", "Noise, ALAN & glass strikes — flyway (7.5)"),
    ]
    for l_val, c_val, code, _ in risks:
        ax1.scatter(c_val, l_val, s=195, color=C_SLATE, edgecolor="white", linewidth=0.9, zorder=4)
        ax1.text(c_val, l_val, code, fontsize=6.4, fontweight="bold", color="white",
                 ha="center", va="center", zorder=5)

    ax1.set_xlim(0.5, 5.5); ax1.set_ylim(0.5, 5.5)
    ax1.set_xticks([1, 2, 3, 4, 5]); ax1.set_yticks([1, 2, 3, 4, 5])
    ax1.set_xlabel("Weighted Consequence C_w = (C_imp + C_fin)/2 (1–5)")
    ax1.set_ylabel("Likelihood / Exposure Frequency L (1–5)")
    ax1.set_title("a) Pathway-Filtered Risk Matrix (Score = L × C_w)", loc="left", pad=8)
    for sp in ax1.spines.values():
        sp.set_linewidth(0.7); sp.set_color("#444444")

    # Clean two-column legend directly under Panel A
    left_key  = "\n".join([f"{c}: {d}" for _, _, c, d in risks[:5]])
    right_key = "\n".join([f"{c}: {d}" for _, _, c, d in risks[5:]])
    fig.text(0.10, -0.09, left_key,  fontsize=6.5, color="#222222", va="top", linespacing=1.35)
    fig.text(0.32, -0.09, right_key, fontsize=6.5, color="#222222", va="top", linespacing=1.35)

    # --- Panel B: Clean Minimalist NbS Engineering Flow Schematic (Sakarya Flagship) ---
    ax2.set_xlim(0, 100); ax2.set_ylim(0, 100)
    ax2.axis("off")

    def nbs_box(x, y, w, h, title, body, ec=C_SLATE, fc="white"):
        p = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                   facecolor=fc, edgecolor=ec, linewidth=0.95)
        ax2.add_patch(p)
        ax2.text(x + w/2, y + h - 2.8, title, ha="center", va="top", fontsize=6.8, fontweight="bold", color=ec)
        ax2.text(x + w/2, y + h/2 - 2.5, body, ha="center", va="center", fontsize=6.0, color="#222222", linespacing=1.28)

    nbs_box(1, 70, 45, 25, "SOURCE: Roof (5.48 ha Hall / 6.4 ha Closed)",
            "MGM rain: 842.3 mm/yr -> 41.5–48.5k m³/yr\n80 mm/h stress test: ~1.16–1.35 m³/s\nWhite TPO/PVC cool roof (~0.15 aging drop)",
            ec=C_TERRA, fc="#FCF7F6")

    nbs_box(52, 70, 47, 25, "NbS-1a: Active Cistern & Bifacial PV",
            "Modular tank (2,500–3,000 m³; pre-storm drain)\nReuse ~35–50% demand + cleans PV & cool roof\nBifacial PV shades roof & uses white albedo",
            ec=C_BLUE, fc="#F4F8FB")

    nbs_box(1, 37, 45, 25, "NbS-2: Biochar Swales + 110% Bunds",
            "20,000 m² yard (~1,000 trucks/day)\nCaptures 6PPD-q tire dust, oil & TSS\nEmergency fire-runoff shut-off valve",
            ec=C_OCHRE, fc="#FBF8F2")

    nbs_box(52, 37, 47, 25, "NbS-1b: Polishing Basin (2,500 m²)",
            "Native macrophytes (Phragmites, Typha, Iris)\nPolishes overflow & buffers pluvial backwater\nTreatment buffer ONLY (avoids ecological trap)",
            ec=C_SAGE, fc="#F3F8F5")

    nbs_box(3, 3, 94, 24, "NbS-3: Climate-Matched Native Belt + Pollinator Meadow + Bird-Safe",
            "Euxine natives (Sakarya) / drought oaks Q. pubescens, Q. frainetto, C. orientalis (Corlu)\n"
            "UV bird-safe office glass + shielded <2700 K LEDs (seasonal dimming Mar–May / Aug–Oct)\n"
            "Export/import ISPM-15 gate check + dock pheromone traps & >=30% turf-to-meadow conversion",
            ec=C_SLATE, fc="#F7F8F9")

    # Clean orthogonal arrows
    ax2.annotate("", xy=(51.5, 82.5), xytext=(46.5, 82.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))
    ax2.annotate("", xy=(75.5, 62.5), xytext=(75.5, 69.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))
    ax2.annotate("", xy=(51.5, 49.5), xytext=(46.5, 49.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))
    ax2.annotate("", xy=(75.5, 27.5), xytext=(75.5, 36.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))
    ax2.annotate("", xy=(23.5, 27.5), xytext=(23.5, 36.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))

    ax2.set_title("b) Integrated Nature-based Solutions (NbS) Blueprint — Sakarya", loc="left", pad=8)
    save_fig(fig, "fig6_risk_matrix_and_nbs.png")


if __name__ == "__main__":
    make_fig1_aqueduct()
    make_fig2_sakarya_zoom()
    make_fig3_corlu_and_trends()
    make_fig4_biodiversity()
    make_fig5_bowtie()
    make_fig6_risk_and_nbs()
    print("\nALL 6 MINIMALIST SCIENTIFIC FIGURES GENERATED!")
