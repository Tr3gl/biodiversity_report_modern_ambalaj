"""
Script 10: Turkish Publication-Grade Scientific Figures (300 DPI)
Regenerates ALL 6 figures in Turkish (figures_modern_tr/) with full Turkish diacritics,
synced 1:1 with Modern_Ambalaj_Biodiversity_Report_TR_FINAL.md.
"""

import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 8.4,
    "axes.titlesize": 9.2,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.3,
    "axes.linewidth": 0.7,
    "axes.edgecolor": "#333333",
    "xtick.labelsize": 7.8,
    "ytick.labelsize": 7.8,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.fontsize": 7.4,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 300,
})

OUT_LOCAL = "figures_modern_tr"
OUT_ART = r"C:\Users\AdminSAF\.gemini\antigravity\brain\098e22e7-c578-41d8-a7ac-c9374cc0eb26\figures_modern_tr"
os.makedirs(OUT_LOCAL, exist_ok=True)
os.makedirs(OUT_ART, exist_ok=True)

C_SLATE = "#2C3E50"
C_BLUE  = "#3B6E8C"
C_TERRA = "#B84A39"
C_SAGE  = "#4A7C59"
C_OCHRE = "#C48B28"
C_LIGHT = "#BFD1DC"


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
# ŞEKİL 1: WRI Aqueduct 4.0 Çok Göstergeli Su Riski Isı Haritası (7 Tesis)
# =============================================================================
def make_fig1_aqueduct():
    df = pd.read_csv(os.path.join("data", "gbif_obis", "aqueduct4_all_sites.csv"))
    order = [
        "Kayseri_OSB", "Manisa_OSB", "Bursa_Nilufer",
        "Eskisehir_OSB", "Corlu_Ergene", "Gebze_Kocaeli", "Sakarya_Arifiye"
    ]
    labels_map = {
        "Kayseri_OSB":     "Kayseri OSB (Rapor: Orta*)",
        "Manisa_OSB":      "Manisa OSB (Rapor: Çok Yüksek)",
        "Bursa_Nilufer":   "Bursa / Nilüfer (Rapor: Orta)",
        "Eskisehir_OSB":   "Eskişehir OSB (Rapor: Çok Yüksek)",
        "Corlu_Ergene":    "Çorlu / Ergene (Rapor: Çok Yüksek)",
        "Gebze_Kocaeli":   "Gebze / Kocaeli (Rapor: Düşük*)",
        "Sakarya_Arifiye": "Sakarya / Arifiye (Rapor: Düşük*)",
    }
    df = df.set_index("site").loc[order].reset_index()

    cols = ["bws_mean", "bwd_mean", "rfr_max", "drr_mean", "cep_mean", "phys_qty_mean", "overall_tot_mean"]
    col_labels = [
        "Temel Su\nStresi (bws)", "Su Tükenmesi\n(bwd)", "Akarsu Taşkın\n(Maks. Alt Havza)",
        "Kuraklık\nRiski (drr)", "Kıyısal\nÖtrofikasyon", "Fiziksel\nSu Miktarı", "Genel Risk\nSkoru (0–5)"
    ]
    mat = df[cols].values.astype(float)

    cmap = LinearSegmentedColormap.from_list("sci_risk", ["#F5F7F6", "#D9E4DD", "#F2DFB6", "#D98A54", "#9E342A"])

    fig, ax = plt.subplots(figsize=(9.0, 4.3))
    im = ax.imshow(mat, cmap=cmap, vmin=0.5, vmax=4.6, aspect="auto")

    ax.set_xticks(np.arange(len(col_labels)))
    ax.set_xticklabels(col_labels, fontsize=7.6)
    ax.set_yticks(np.arange(len(df)))
    ax.set_yticklabels([labels_map[s] for s in df["site"]], fontsize=7.8)
    ax.tick_params(length=0)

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
    cbar.set_label("WRI Aqueduct 4.0 Skoru (0–5)", fontsize=8)
    cbar.set_ticks([1, 2, 3, 4])
    cbar.set_ticklabels(["1 (Düşük)", "2 (Düşük-Orta)", "3 (Yüksek)", "4 (Çok Yüksek)"])

    ax.set_title("Modern Ambalaj Kapsam İçi 7 Tesisi İçin Çok Göstergeli Su Riski Profili (WRI Aqueduct 4.0)", pad=10, loc="left")
    fig.text(0.01, -0.04,
             "*Modern Ambalaj 2024–2025 Sürdürülebilirlik Raporu'ndaki (s. 55) tek göstergeli su stresi haritasıyla fark. Ölçek: 0–1 Düşük, 1–2 Düşük-Orta, 2–3 Orta-Yüksek, 3–4 Yüksek, 4–5 Aşırı Yüksek.",
             fontsize=6.8, color="#555555")
    save_fig(fig, "fig1_aqueduct_water_risk_tr.png")


# =============================================================================
# ŞEKİL 2: Sakarya / Arifiye Yakınlaştırılmış Gösterge Termal Analiz (LST)
# =============================================================================
def make_fig2_sakarya_zoom():
    z21 = np.load(os.path.join("data", "composites", "sakarya_2021_summer.npz"))
    z24 = np.load(os.path.join("data", "composites", "sakarya_2024_summer.npz"))
    z25 = np.load(os.path.join("data", "composites", "sakarya_2025_summer.npz"))

    roof = z24["roof_mask"]
    ctrl = z24["control_mask"]
    ys, xs = np.where(roof)
    cy, cx = int(ys.mean()), int(xs.mean())

    half = 55
    r0, r1 = max(0, cy - half), min(roof.shape[0], cy + half)
    c0, c1 = max(0, cx - half), min(roof.shape[1], cx + half)

    fig = plt.figure(figsize=(10.4, 7.1))
    gs = fig.add_gridspec(2, 3, width_ratios=[1, 1, 0.78], wspace=0.14, hspace=0.48)

    lst_cmap  = LinearSegmentedColormap.from_list("sci_lst",  ["#2B5C8F", "#74ADD1", "#F7F3D7", "#E68A4A", "#9E2A2B"])
    dlst_cmap = LinearSegmentedColormap.from_list("sci_dlst", ["#2B5C8F", "#92C5DE", "#F7F7F7", "#F4A582", "#B2182B"])

    dlst_24_21 = z24["lst"][r0:r1, c0:c1] - z21["lst"][r0:r1, c0:c1]

    panels = [
        (0, 0, z21["lst"][r0:r1, c0:c1], lst_cmap,  28.0, 52.0, "a) LST (°C) — Yaz 2021 (İnşaat Öncesi OSB Parseli)\nParsel: 39,0 °C (kentsel/OSB'ye göre −4,5 °C)"),
        (0, 1, z24["lst"][r0:r1, c0:c1], lst_cmap,  28.0, 52.0, "b) LST (°C) — Yaz 2024 (Serin Çatı Sonrası)\nÇatı: 48,7 °C (kentsel/OSB'ye göre +4,5 °C)"),
        (1, 0, z25["lst"][r0:r1, c0:c1], lst_cmap,  28.0, 52.0, "c) LST (°C) — Yaz 2025 (Tam Kapasite İşletme)\nÇatı: 48,5 °C (kentsel/OSB'ye göre +5,0 °C)"),
        (1, 1, dlst_24_21,               dlst_cmap, -6.0, 14.0, "d) Net Termal Değişim ΔLST (2024 − 2021)\nYerel çatı artışı: +9,6 °C (imarlı OSB parseli)"),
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
        ax.set_title(title, fontsize=7.9, loc="left", pad=5)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_linewidth(0.6); sp.set_color("#444444")
        ax.plot([8, 28], [arr.shape[0] - 8, arr.shape[0] - 8], color="white", lw=2.5)
        ax.plot([8, 28], [arr.shape[0] - 8, arr.shape[0] - 8], color="#111111", lw=1.2)
        ax.text(18, arr.shape[0] - 11.5, "200 m", ha="center", va="bottom", fontsize=7,
                color="#111111", bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.8))

    ax_ctx = fig.add_subplot(gs[:, 2])
    ax_ctx.imshow(z24["lst"], cmap=lst_cmap, vmin=28.0, vmax=52.0, interpolation="nearest")
    ax_ctx.contour(roof.astype(float), levels=[0.5], colors=["#111111"], linewidths=1.2)
    ax_ctx.contour(ctrl.astype(float), levels=[0.5], colors=["#FFFFFF"], linewidths=1.2)
    rect = patches.Rectangle((c0, r0), c1 - c0, r1 - r0, linewidth=0.9, edgecolor="#111111", facecolor="none", linestyle="--")
    ax_ctx.add_patch(rect)
    ax_ctx.text(cx + 15, cy - 30, "Ana hol (5,48 ha)\n48,7 °C (gösterge LST)", fontsize=6.8, color="#111111",
                bbox=dict(facecolor="white", alpha=0.84, edgecolor="#444444", lw=0.5, pad=1.5))
    cy_c, cx_c = np.where(ctrl)
    ax_ctx.text(int(cx_c.mean()) + 35, int(cy_c.mean()), "Eski nehir yatağı\nsu ref. (18,2 ha)\n30,8 °C", fontsize=6.8, color="#111111",
                bbox=dict(facecolor="white", alpha=0.84, edgecolor="#444444", lw=0.5, pad=1.5))
    ax_ctx.set_title("e) Koridor Bağlamı (LST 2024)\nTesis, OSB ve Ortam Su Referansı", fontsize=7.9, loc="left", pad=5)
    ax_ctx.set_xticks([]); ax_ctx.set_yticks([])
    for sp in ax_ctx.spines.values():
        sp.set_linewidth(0.6); sp.set_color("#444444")
    ax_ctx.plot([25, 125], [z24["lst"].shape[0] - 25, z24["lst"].shape[0] - 25], color="white", lw=2.5)
    ax_ctx.plot([25, 125], [z24["lst"].shape[0] - 25, z24["lst"].shape[0] - 25], color="#111111", lw=1.2)
    ax_ctx.text(75, z24["lst"].shape[0] - 35, "1 km", ha="center", va="bottom", fontsize=7.2,
                color="#111111", bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.8))

    cax1 = fig.add_axes([0.14, 0.535, 0.45, 0.015])
    cb1 = fig.colorbar(im_lst, cax=cax1, orientation="horizontal")
    cb1.outline.set_linewidth(0.5)
    cb1.set_label("Landsat 8/9 Yüzey Sıcaklığı (LST, doğal 100 m bant) — Paneller a, b, c, e (°C)", fontsize=7.3, labelpad=1)
    cb1.ax.tick_params(labelsize=7, length=2)

    cax2 = fig.add_axes([0.14, 0.048, 0.45, 0.015])
    cb2 = fig.colorbar(im_dlst, cax=cax2, orientation="horizontal")
    cb2.outline.set_linewidth(0.5)
    cb2.set_label("Net Yüzey Sıcaklığı Değişimi ΔLST (2024 − 2021) — Panel d (°C)", fontsize=7.3, labelpad=1)
    cb2.ax.tick_params(labelsize=7, length=2)

    fig.suptitle("Sakarya / Arifiye (Modern Ambalaj): Gösterge Termal Değişim ve Kentsel/OSB Karşılaştırması (10 m Grid)",
                 fontsize=9.6, fontweight="bold", x=0.06, ha="left", y=0.97)
    save_fig(fig, "fig2_sakarya_zoomed_satellite_tr.png")


# =============================================================================
# ŞEKİL 3: Çorlu Mekânsal Maskeleri + Çok Yıllık ΔT ve Doğal Orman Kuraklık Eğilimi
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

    ax1 = fig.add_subplot(gs[0, 0])
    im1 = ax1.imshow(z24["lst"][r0:r1, c0:c1], cmap=lst_cmap, vmin=34.0, vmax=52.0, interpolation="nearest")
    ax1.contour(roof[r0:r1, c0:c1].astype(float), levels=[0.5], colors=["#111111"], linewidths=1.3)
    ax1.contour(ctrl[r0:r1, c0:c1].astype(float), levels=[0.5], colors=["white"], linewidths=1.3)
    ax1.set_title("a) Çorlu — Yakınlaştırılmış LST °C (Yaz 2024)\nÇatı: 48,6 °C | OSB: 47,1 °C | Orman: 40,8 °C",
                  fontsize=7.8, loc="left", pad=5)
    ax1.set_xticks([]); ax1.set_yticks([])
    for sp in ax1.spines.values():
        sp.set_linewidth(0.6); sp.set_color("#444444")
    ax1.plot([8, 28], [102, 102], color="white", lw=2.5)
    ax1.plot([8, 28], [102, 102], color="#111111", lw=1.2)
    ax1.text(18, 99, "200 m", ha="center", va="bottom", fontsize=6.8, color="#111111",
             bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.6))
    cb1 = fig.colorbar(im1, ax=ax1, fraction=0.044, pad=0.03)
    cb1.outline.set_linewidth(0.5); cb1.set_label("LST (°C)", fontsize=7.5)

    ax2 = fig.add_subplot(gs[1, 0])
    im2 = ax2.imshow(z24["ndvi"][r0:r1, c0:c1], cmap=ndvi_cmap, vmin=-0.1, vmax=0.80, interpolation="nearest")
    ax2.contour(roof[r0:r1, c0:c1].astype(float), levels=[0.5], colors=["#111111"], linewidths=1.1, linestyles="--")
    ax2.contour(ctrl[r0:r1, c0:c1].astype(float), levels=[0.5], colors=["#1B7837"], linewidths=1.4)
    ax2.set_title("b) Çorlu — Kontrol Ormanı Durumu (2024)\nYeşil: Müdahalesiz orman (2,3 ha; kuraklık stresi)",
                  fontsize=7.8, loc="left", pad=5)
    ax2.set_xticks([]); ax2.set_yticks([])
    for sp in ax2.spines.values():
        sp.set_linewidth(0.6); sp.set_color("#444444")
    ax2.plot([8, 28], [102, 102], color="white", lw=2.5)
    ax2.plot([8, 28], [102, 102], color="#111111", lw=1.2)
    ax2.text(18, 99, "200 m", ha="center", va="bottom", fontsize=6.8, color="#111111",
             bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.6))
    cb2 = fig.colorbar(im2, ax=ax2, fraction=0.044, pad=0.03)
    cb2.outline.set_linewidth(0.5); cb2.set_label("NDVI (Orman)", fontsize=7.5)

    sak = df[(df["site"] == "sakarya") & (df["period"].str.endswith("_summer"))].copy()
    sak["year"] = sak["period"].str[:4].astype(int)
    sak["dT_vs_urban"] = sak["lst_roof_C"] - sak["lst_sealed_bg_C"]
    cor = df[(df["site"] == "corlu") & (df["period"].str.endswith("_summer"))].copy()
    cor["year"] = cor["period"].str[:4].astype(int)
    cor["dT_vs_urban"] = cor["lst_roof_C"] - cor["lst_sealed_bg_C"]

    ax3 = fig.add_subplot(gs[0, 1])
    ax3.axvspan(2022.0, 2023.4, color="#F3ECEB", alpha=0.85, label="Sakarya tesis inşaatı")
    ax3.axhline(0.0, color="#666666", lw=0.85, ls=":")
    ax3.plot(sak["year"], sak["dT_vs_urban"],    marker="o", ms=5.2, lw=1.9, color=C_TERRA, label="Sakarya: Çatı vs. Kentsel/OSB matrisi (−4,5 → +5,0 °C)")
    ax3.plot(cor["year"], cor["dT_vs_urban"],    marker="^", ms=5.0, lw=1.6, ls="--", color=C_BLUE, label="Çorlu: Çatı vs. Kentsel/OSB matrisi (+2,9 → −0,2 °C)")
    ax3.plot(sak["year"], sak["dT_roof_vs_veg"], marker="s", ms=4.5, lw=1.4, color=C_SLATE, label="Sakarya: Çatı vs. yerel bitki örtüsü (+4,6 → +12,2 °C)")
    ax3.set_ylabel("Yaz ΔT (°C)")
    ax3.set_ylim(-6.5, 16.5)
    ax3.set_xticks([2019, 2020, 2021, 2022, 2023, 2024, 2025])
    ax3.set_title("c) Tesis Çatısı vs. Çevre Kentsel/OSB Geçirimsiz Matrisi ve Bitki Örtüsü (ΔT)", fontsize=8.1, loc="left", pad=5)
    clean_axes(ax3)
    ax3.legend(loc="upper left", ncol=1, fontsize=6.7)

    ax4 = fig.add_subplot(gs[1, 1])
    ax4.plot(cor["year"], cor["ndvi_control"], marker="^", ms=5.2, lw=1.8, color=C_SAGE,  label="Çorlu: Müdahalesiz orman NDVI (0,60 → 0,40)")
    ax4.plot(sak["year"], sak["ndmi_veg"],     marker="s", ms=4.8, lw=1.5, color=C_BLUE,  label="Sakarya: Doğal bitki örtüsü nemi (NDMI)")
    ax4.plot(cor["year"], cor["ndmi_veg"],     marker="D", ms=4.8, lw=1.6, ls="--", color=C_OCHRE, label="Çorlu: Doğal bitki örtüsü nemi (NDMI → 0,09)")
    ax4.set_ylabel("Doğal Bitki Örtüsü İndeksi")
    ax4.set_xlabel("Yıl (Yaz Dönemi Kompoziti, 15 Temmuz – 31 Ağustos)")
    ax4.set_ylim(0.02, 0.88)
    ax4.set_xticks([2019, 2020, 2021, 2022, 2023, 2024, 2025])
    ax4.set_title("d) Müdahalesiz Doğal Bitki Örtüsü Kuraklık İzlemesi (Kontrol Ormanı NDVI & NDMI)", fontsize=8.1, loc="left", pad=5)
    clean_axes(ax4)
    ax4.legend(loc="upper right", ncol=1, fontsize=6.7)

    fig.suptitle("Çorlu / Ergene Mekânsal Maskeleri ve Çok Yıllık Gösterge Kentsel/OSB LST Anomalileri ile Kuraklık Eğilimleri (2019–2025)",
                 fontsize=9.4, fontweight="bold", x=0.05, ha="left", y=0.98)
    save_fig(fig, "fig3_corlu_and_baci_trends_tr.png")


# =============================================================================
# ŞEKİL 4: 4 Değerlendirilen Tesis — Biyoçeşitlilik, Gözlemci Çabası & GRIIS İYT
# =============================================================================
def make_fig4_biodiversity_4sites():
    df = pd.read_csv(os.path.join("data", "biodiversity_v2", "sites_summary_4plants.csv"))
    order = ["Eskisehir_OSB", "Manisa_OSB", "Sakarya_Arifiye", "Corlu_Ergene"]
    df = df.set_index("site").loc[order].reset_index()

    labels = [
        "Eskişehir\n(İran-Tur.)",
        "Manisa\n(Akdeniz)",
        "Sakarya\n(Öksin)",
        "Çorlu\n(Trakya)",
    ]
    x = np.arange(len(labels))

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.4, 4.5), gridspec_kw={"wspace": 0.46})

    b1 = ax1.bar(x - 0.18, df["dkmp_endemic_flora"], width=0.34, color=C_SLATE, alpha=0.88,
                 label="DKMP İl Endemik Florası")
    ax1.set_ylabel("Resmî İl Endemik Bitki Sayısı (DKMP)", color=C_SLATE)
    ax1.set_xticks(x); ax1.set_xticklabels(labels)
    ax1.set_ylim(0, 268)
    clean_axes(ax1)

    ax1_r = ax1.twinx()
    b2 = ax1_r.bar(x + 0.18, df["iucn_clean_species_50km"], width=0.34, color=C_TERRA, alpha=0.88,
                   label="Temiz IUCN Türleri (50 km, ≥2000)")
    b2_ex = ax1_r.bar(x + 0.18, df["iucn_species_with_exact_coord"], width=0.34, color="#6E1D15", alpha=0.95,
                      label="Kesin Koordinatlı Alt Küme (≤5 km)")
    ax1_r.set_ylabel("Temiz GBIF IUCN Türü (50 km Kara)", color=C_TERRA)
    ax1_r.set_ylim(0, 64)
    ax1_r.spines["top"].set_visible(False)
    ax1_r.spines["right"].set_color(C_TERRA)
    ax1_r.tick_params(axis="y", colors=C_TERRA)

    for rect, val in zip(b1, df["dkmp_endemic_flora"]):
        ax1.text(rect.get_x() + rect.get_width()/2, val + 4, f"{int(val)}", ha="center", va="bottom", fontsize=7.3, color=C_SLATE)
    for rect, tot, ex in zip(b2, df["iucn_clean_species_50km"], df["iucn_species_with_exact_coord"]):
        ax1_r.text(rect.get_x() + rect.get_width()/2, tot + 1.2, f"{int(tot)}\n({int(ex)})",
                   ha="center", va="bottom", fontsize=6.7, fontweight="bold", color=C_TERRA, linespacing=1.05)

    ax1.legend([b1, b2, b2_ex],
               ["DKMP Endemik Flora", "IUCN Tür 50 km (≥2000)", "Kesin Koordinat (≤5 km)"],
               loc="upper right", fontsize=6.5)
    ax1.set_title("a) Endemizm (DKMP) ve Temiz IUCN Türleri", loc="left", pad=8)

    rec50_k = df["gbif_records_50km_2000_2026"] / 1000.0
    rec15_k = df["gbif_records_15km_2000_2026"] / 1000.0
    p1 = ax2.bar(x - 0.19, rec50_k, width=0.34, color=C_BLUE, alpha=0.88, label="50 km Daire (bin kayıt)")
    p2 = ax2.bar(x + 0.19, rec15_k, width=0.34, color=C_SAGE, alpha=0.90, label="15 km Çekirdek (bin kayıt)")
    ax2.set_ylabel("GBIF Kayıtları 2000–2026 (Bin)")
    ax2.set_xticks(x); ax2.set_xticklabels(labels)
    ax2.set_ylim(0, 126)
    clean_axes(ax2)

    for r50, r15, v50, v15, pct5 in zip(p1, p2, rec50_k, rec15_k, df["pct_records_within_5km"]):
        ax2.text(r50.get_x() + r50.get_width()/2, v50 + 2.0, f"{v50:.1f}b", ha="center", va="bottom", fontsize=7.0, color=C_BLUE)
        ax2.text(r15.get_x() + r15.get_width()/2 + 0.03, v15 + 2.0, f"{v15:.1f}b\n(%{pct5:.2f}\n<5 km)",
                 ha="center", va="bottom", fontsize=5.9, color="#2D5239", linespacing=1.05)

    ax2.legend(loc="upper right", fontsize=6.8)
    ax2.set_title("b) Gözlemci Çabası Yanlılığı (50 km vs. 15 km)", loc="left", pad=8)

    w = 0.20
    c1 = ax3.bar(x - 1.5*w, df["inat_introduced_rg_50km"], width=w, color=C_LIGHT, edgecolor=C_BLUE, lw=0.6,
                 label="iNat RG Yabancı (50 km)")
    c2 = ax3.bar(x - 0.5*w, df["griis_ias_rg_50km"], width=w, color=C_TERRA, alpha=0.92,
                 label="GRIIS Türkiye İYT (50 km)")
    c3 = ax3.bar(x + 0.5*w, df["inat_introduced_rg_15km"], width=w, color="#E9D8B4", edgecolor=C_OCHRE, lw=0.6,
                 label="iNat RG Yabancı (15 km)")
    c4 = ax3.bar(x + 1.5*w, df["griis_ias_rg_15km"], width=w, color=C_OCHRE, alpha=0.95,
                 label="GRIIS Türkiye İYT (15 km)")
    ax3.set_ylabel("Doğrulanmış Tür Sayısı (Research-Grade)")
    ax3.set_xticks(x); ax3.set_xticklabels(labels)
    ax3.set_ylim(0, 114)
    clean_axes(ax3)

    for bars, col in [(c1, C_BLUE), (c2, C_TERRA), (c3, "#8A6218"), (c4, "#7A4F08")]:
        for rect in bars:
            h = rect.get_height()
            ax3.text(rect.get_x() + rect.get_width()/2, h + 1.4, f"{int(h)}", ha="center", va="bottom", fontsize=6.4, color=col)

    ax3.legend(loc="upper right", fontsize=6.5, ncol=1)
    ax3.set_title("c) Yabancı (iNat RG) vs. GRIIS Türkiye İYT", loc="left", pad=8)

    fig.suptitle("Modern Ambalaj (Değerlendirilen 4 Tesis): Kara-Maskeli Biyoçeşitlilik, Gözlemci Çabası ve GRIIS İstilacı Tür Denetimi (2000–2026)",
                 fontsize=9.5, fontweight="bold", x=0.04, ha="left", y=1.01)
    fig.text(0.04, -0.05,
             "Notlar: Eşit kara-maskeli 15 km / 50 km daireler (Natural Earth 10m); Zonguldak PM6 hariçtir (kardeş şirket). GBIF: yıl ≥ 2000, SPECIES düzeyi, fosil/botanik bahçesi hariç; "
             "iNaturalist: quality_grade=research & captive=false, GRIIS Türkiye (GBIF veri seti acaa145f) ile çapraz doğrulanmıştır.",
             fontsize=6.5, color="#555555")
    save_fig(fig, "fig4_biodiversity_4sites_tr.png")


# =============================================================================
# ŞEKİL 5: Bütünleşik Papyon (Bow-Tie) & TNFD LEAP Risk Yönetimi Çerçevesi
# =============================================================================
def make_fig5_bowtie():
    fig, ax = plt.subplots(figsize=(10.8, 5.5))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")

    def draw_box(x, y, w, h, text, fc="white", ec=C_SLATE, lw=0.9, fs=7.0, fw="normal", tc="#1F2933"):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=0.8",
                                     facecolor=fc, edgecolor=ec, linewidth=lw)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, fontweight=fw, color=tc, linespacing=1.24)

    stages = [
        (1, 21, "TNFD: DEĞERLENDİR (EVALUATE)\nDoğrudan ve Üst Akım Baskılar"),
        (24, 17.2, "ÖNLEYİCİ BARİYERLER\n(Önle / Azalt)"),
        (43.2, 13.6, "MERKEZİ RİSK\n(Assess)"),
        (58.8, 17.2, "AZALTIM VE DTÇ (NbS)\n(Onar / Tamponla)"),
        (78, 21, "TNFD: KONUMLANDIR (LOCATE)\nYolak-Filtreli Alıcı Ortamlar"),
    ]
    for sx, sw, stxt in stages:
        ax.text(sx + sw/2, 58.2, stxt, ha="center", va="center", fontsize=7.2, fontweight="bold", color=C_SLATE)
        ax.plot([sx + 0.5, sx + sw - 0.5], [54.6, 54.6], color="#BDC3C7", lw=0.9)

    threats = [
        "1. Yağış Akışı ve Çatı Isısı\nSakarya 5,48 ha hol (6,4 ha kapalı)\n~1,16–1,35 m³/sn fırtına debisi",
        "2. Su Stresi ve Sıfır Geri Kullanım\n0 m³ geri kullanım; 106 bin m³ YAS\nKapsam 3 MK Çorlu 2,87M m³ + kömür",
        "3. Tehlikeli Çamur ve Yangın Suyu\n2.702 t/yıl tehlikeli arıtma çamuru\nOluklu/kırpıntı stok yangını riski",
        "4. İstilacı Taşınım (Biyogüvenlik)\nİhracat/ithalat ahşap ambalaj (%1,05*)\n1.509 t/yıl palet atığı; ~1.000 TIR/gün",
        "5. Orman ve Tarım Tedarik Zinciri\n%14 birincil elyaf (~121,5 bin t/yıl)\nNişasta payı: ~1,8–2,7 bin ha mısır",
    ]
    prev_barriers = [
        "Aktif Kontrollü Sarnıç +\nÇift Yüzlü Çatı GES & Yıkama",
        "Kapalı Devre AAT Geri Kullanım\n(%0 → %30) + ZDHC / Mürekkep Ar-Ge",
        "%110 Kimyasal Taşma Havuzu +\nAcil Yangın Suyu Kapatma Vanası",
        "İhracat/İthalat ISPM-15 Kontrol +\nOluklu Palet + Konteyner Hijyeni",
        "EUDR Boş Kutu DDS Teyidi +\nPPWR Gıda Temaslı PFAS-Free",
    ]
    mit_barriers = [
        "2.500 m² Yağmur Suyu Arıtma\nTampon Havuzu (yalnızca arıtma)",
        "TIR Apronlarında Biyokömürlü\nBiyokanallar (NbS-2: 6PPD-q / AKM)",
        "İklime Uyumlu Yerel Ağaç Kuşağı +\nPolinatör Çayırı + <2700 K / UV Cam",
        "Çevre Zararlı Tuzakları (Arifiye &\nÇorlu) + NZ Konteyner Hijyen Sistemi",
        "WFD Diyatom / Lab İzleme +\nSYGM Taşkın ve MGM IDF Kalibrasyonu",
    ]
    receptors = [
        "Aşağı Sakarya ve Poyrazlar Gölü\nL. kosswigi (0 km); 9 endemik balık\nHanlıköy Sit (1,67 km); 88 kuş türü",
        "Ergene Havzası ve Marmara ÖÇKB\n40–70 m YAS düşüşü; HMMM* tarama\nB. marmarensis & Demirel (2023)",
        "Bölgesel Tarama Havzaları\nEskişehir (221 bitki, 8 balık)\nManisa → Gediz Ramsar (38,3 km)",
        "Arifiye Fındık Bahçeleri\nA. chinensis (200 ergin, 2024)\nH. halys (8.490 yumurta, 17 bahçe)",
        "Küresel Sıcak Noktalar & Pazar\nGD ABD / Brezilya endemikleri\nEUDR Ara 2026 ve AB PPWR",
    ]

    ys = [44.5, 34.0, 23.5, 13.0, 2.5]
    bh = 8.2

    draw_box(43.2, 21.5, 13.6, 13.0,
             "KÜMÜLATİF\nBİYOÇEŞİTLİLİK VE\nEKOSİSTEM\nBOZUNUMU\n\n(ESRS E4 / TSRS 1)",
             fc="#F9F1F0", ec=C_TERRA, lw=1.4, fs=7.1, fw="bold", tc=C_TERRA)

    for y, t_txt, p_txt, m_txt, r_txt in zip(ys, threats, prev_barriers, mit_barriers, receptors):
        draw_box(1.0,  y, 21.0, bh, t_txt, fc="#F8F9FA", ec=C_SLATE, lw=0.75, fs=6.2)
        draw_box(24.0, y, 17.2, bh, p_txt, fc="#F2F7F4", ec=C_SAGE,  lw=0.80, fs=5.9)
        draw_box(58.8, y, 17.2, bh, m_txt, fc="#F2F6FA", ec=C_BLUE,  lw=0.80, fs=5.9)
        draw_box(78.0, y, 21.0, bh, r_txt, fc="#FAF6F0", ec=C_OCHRE, lw=0.75, fs=6.2)

        yc = y + bh/2
        ax.annotate("", xy=(23.9, yc), xytext=(22.1, yc), arrowprops=dict(arrowstyle="->", color="#666666", lw=0.75))
        ax.annotate("", xy=(43.1, 28.0 + (yc - 28.0)*0.22), xytext=(41.3, yc),
                    arrowprops=dict(arrowstyle="->", color="#666666", lw=0.75))
        ax.annotate("", xy=(58.7, yc), xytext=(56.9, 28.0 + (yc - 28.0)*0.22),
                    arrowprops=dict(arrowstyle="->", color="#666666", lw=0.75))
        ax.annotate("", xy=(77.9, yc), xytext=(76.1, yc), arrowprops=dict(arrowstyle="->", color="#666666", lw=0.75))

    ax.set_title("Modern Ambalaj (2025–2026) Bütünleşik Papyon (Bow-Tie) ve TNFD LEAP Biyoçeşitlilik Risk Yönetimi Çerçevesi",
                 fontsize=9.5, fontweight="bold", loc="left", pad=6)
    save_fig(fig, "fig5_bowtie_tnfd_risk_diagram_tr.png")


# =============================================================================
# ŞEKİL 6: Nicel Biyoçeşitlilik Risk Matrisi + Doğa Temelli Çözümler (NbS) Şeması
# =============================================================================
def make_fig6_risk_and_nbs():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 5.1), gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.16})

    grid = np.zeros((5, 5))
    for r in range(5):
        for c in range(5):
            grid[r, c] = (r + 1) * (c + 1)
    rmap = LinearSegmentedColormap.from_list("rmat", ["#EDF4EE", "#F7F1D5", "#F2CEAA", "#DC8E78"])
    ax1.imshow(grid, origin="lower", cmap=rmap, extent=[0.5, 5.5, 0.5, 5.5], aspect="auto", alpha=0.85)
    for v in [1.5, 2.5, 3.5, 4.5]:
        ax1.axhline(v, color="white", lw=1.0)
        ax1.axvline(v, color="white", lw=1.0)

    risks = [
        (4.16, 4.00, "R1", "Birincil elyaf (%14) ve EUDR boş kutu (16,0)"),
        (4.00, 3.84, "R2", "Sıfır su geri kullanımı (0 m³) — stresli havza (16,0)"),
        (3.84, 4.14, "R3", "Üst akım MK Çorlu YAS & kömür — Kapsam 3 (16,0)"),
        (4.00, 3.42, "R4", "İhracat/ithalat ahşap ambalaj & istilacılar (14,0)"),
        (3.00, 4.50, "R5", "Sakarya yağış taşkını & deşarj geri tepmesi (13,5)"),
        (4.00, 3.00, "R6", "Tehlikeli çamur (2.702 t), PPWR & HMMM* (12,0)"),
        (3.00, 4.00, "R7", "Oluklu/kırpıntı yangını & yangın suyu akışı (12,0)"),
        (3.14, 3.00, "R8", "Gösterge çatı mikroiklimi & albedo yaşlanması (9,0)"),
        (2.86, 3.00, "R9", "Mısır nişastası payı (~1,8–2,7 bin ha) (9,0)"),
        (3.00, 2.50, "R10", "Gürültü, ALAN & cam — Aşağı Sakarya kuşları (7,5)"),
    ]
    for l_val, c_val, code, _ in risks:
        ax1.scatter(c_val, l_val, s=195, color=C_SLATE, edgecolor="white", linewidth=0.9, zorder=4)
        ax1.text(c_val, l_val, code, fontsize=6.4, fontweight="bold", color="white",
                 ha="center", va="center", zorder=5)

    ax1.set_xlim(0.5, 5.5); ax1.set_ylim(0.5, 5.5)
    ax1.set_xticks([1, 2, 3, 4, 5]); ax1.set_yticks([1, 2, 3, 4, 5])
    ax1.set_xlabel("Ağırlıklı Etki C_w = (C_imp + C_fin)/2 (1–5)")
    ax1.set_ylabel("Olasılık / Maruziyet Sıklığı L (1–5)")
    ax1.set_title("a) Yolak-Filtreli Risk Matrisi (Skor = L × C_w)", loc="left", pad=8)
    for sp in ax1.spines.values():
        sp.set_linewidth(0.7); sp.set_color("#444444")

    left_key  = "\n".join([f"{c}: {d}" for _, _, c, d in risks[:5]])
    right_key = "\n".join([f"{c}: {d}" for _, _, c, d in risks[5:]])
    fig.text(0.08, -0.09, left_key,  fontsize=6.3, color="#222222", va="top", linespacing=1.35)
    fig.text(0.32, -0.09, right_key, fontsize=6.3, color="#222222", va="top", linespacing=1.35)

    ax2.set_xlim(0, 100); ax2.set_ylim(0, 100)
    ax2.axis("off")

    def nbs_box(x, y, w, h, title, body, ec=C_SLATE, fc="white"):
        p = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                   facecolor=fc, edgecolor=ec, linewidth=0.95)
        ax2.add_patch(p)
        ax2.text(x + w/2, y + h - 2.8, title, ha="center", va="top", fontsize=6.6, fontweight="bold", color=ec)
        ax2.text(x + w/2, y + h/2 - 2.5, body, ha="center", va="center", fontsize=5.8, color="#222222", linespacing=1.28)

    nbs_box(1, 70, 45, 25, "KAYNAK: Çatı (5,48 ha Hol / 6,4 ha Kapalı)",
            "MGM yağışı: 842,3 mm/yıl → 41,5–48,5 bin m³/yıl\n80 mm/sa stres testi: ~1,16–1,35 m³/sn\nBeyaz TPO/PVC serin çatı (~0,15 yaşlanma kaybı)",
            ec=C_TERRA, fc="#FCF7F6")

    nbs_box(52, 70, 47, 25, "NbS-1a: Aktif Sarnıç ve Çift Yüzlü GES",
            "Modüler tank (2.500–3.000 m³; fırtına öncesi tahliye)\n~26–37 bin m³/yıl (%35–50 talep) + GES/çatı yıkama\nÇift yüzlü GES çatıyı gölgeler ve yansımayı kullanır",
            ec=C_BLUE, fc="#F4F8FB")

    nbs_box(1, 37, 45, 25, "NbS-2: Biyokömür Kanallar + %110 Havuz",
            "20.000 m² apron (~1.000 TIR/gün)\n6PPD-q lastik tozu, hidrokarbon ve AKM tutumu\nAcil yangın suyu kapatma sürgülü vanası",
            ec=C_OCHRE, fc="#FBF8F2")

    nbs_box(52, 37, 47, 25, "NbS-1b: Arıtma Tampon Havuzu (2.500 m²)",
            "Yerel makrofitler (Phragmites, Typha, Iris, Carex)\nTaşma suyunu arıtır, geri tepmeyi sönümler\nYalnızca arıtma tamponu (ekolojik tuzak önlenir)",
            ec=C_SAGE, fc="#F3F8F5")

    nbs_box(3, 3, 94, 24, "NbS-3: İklime Uyumlu Yerel Ağaç Kuşağı + Polinatör Çayırı + Kuş Dostu Yerleşke",
            "Öksin yerel türler (Sakarya) / kuraklığa dayanıklı Q. pubescens, Q. frainetto, C. orientalis (Çorlu)\n"
            "UV kuş dostu ofis camı + tam perdeli <2700 K LED (mevsimsel kısma: Mar–May / Ağu–Eki)\n"
            "İhracat/ithalat ISPM-15 kapı kontrolü + rıhtım feromon tuzakları + ≥%30 çim → polinatör çayırı",
            ec=C_SLATE, fc="#F7F8F9")

    ax2.annotate("", xy=(51.5, 82.5), xytext=(46.5, 82.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))
    ax2.annotate("", xy=(75.5, 62.5), xytext=(75.5, 69.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))
    ax2.annotate("", xy=(51.5, 49.5), xytext=(46.5, 49.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))
    ax2.annotate("", xy=(75.5, 27.5), xytext=(75.5, 36.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))
    ax2.annotate("", xy=(23.5, 27.5), xytext=(23.5, 36.5), arrowprops=dict(arrowstyle="->", color=C_SLATE, lw=1.0))

    ax2.set_title("b) Bütünleşik Doğa Temelli Çözümler (NbS) Mühendislik Şeması — Sakarya", loc="left", pad=8)
    save_fig(fig, "fig6_risk_matrix_and_nbs_tr.png")


if __name__ == "__main__":
    make_fig1_aqueduct()
    make_fig2_sakarya_zoom()
    make_fig3_corlu_and_trends()
    make_fig4_biodiversity_4sites()
    make_fig5_bowtie()
    make_fig6_risk_and_nbs()
    print("\nALL 6 TURKISH FIGURES GENERATED!")
