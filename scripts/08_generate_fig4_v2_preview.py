"""
Script 08: Minimalist Preview Figure (fig4_biodiversity_v2_4sites.png)
Generated strictly from clean, reproducible data/biodiversity_v2/ outputs.
Does NOT overwrite legacy fig4_biodiversity_5sites.png or modify any report .md files.
"""

import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 8.3,
    "axes.titlesize": 9.0,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.2,
    "axes.linewidth": 0.7,
    "axes.edgecolor": "#333333",
    "xtick.labelsize": 7.8,
    "ytick.labelsize": 7.8,
    "legend.fontsize": 7.2,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 300,
})

C_SLATE = "#2C3E50"
C_BLUE  = "#3B6E8C"
C_TERRA = "#B84A39"
C_SAGE  = "#4A7C59"
C_OCHRE = "#C48B28"
C_LIGHT = "#BFD1DC"

OUT_LOCAL = os.path.join("figures_modern", "fig4_biodiversity_v2_4sites.png")
OUT_ART = r"C:\Users\AdminSAF\.gemini\antigravity\brain\098e22e7-c578-41d8-a7ac-c9374cc0eb26\figures_modern\fig4_biodiversity_v2_4sites.png"

def clean_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", linewidth=0.5, color="#DCDFE4", alpha=0.8)
    ax.set_axisbelow(True)


def main():
    df = pd.read_csv(os.path.join("data", "biodiversity_v2", "sites_summary_4plants.csv"))
    order = ["Eskisehir_OSB", "Manisa_OSB", "Sakarya_Arifiye", "Corlu_Ergene"]
    df = df.set_index("site").loc[order].reset_index()

    labels = [
        "Eskisehir\n(Irano-Tur.)",
        "Manisa\n(Medit.)",
        "Sakarya\n(Euxine)",
        "Corlu\n(Thrace)",
    ]
    x = np.arange(len(labels))

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.2, 4.4), gridspec_kw={"wspace": 0.46})

    # --- Panel A: Official DKMP Provincial Endemic Flora + Clean IUCN Species (50 km land-clipped) ---
    b1 = ax1.bar(x - 0.18, df["dkmp_endemic_flora"], width=0.34, color=C_SLATE, alpha=0.88,
                 label="DKMP Provincial Endemic Flora")
    ax1.set_ylabel("Official Provincial Endemic Plants (DKMP)", color=C_SLATE)
    ax1.set_xticks(x); ax1.set_xticklabels(labels)
    ax1.set_ylim(0, 265)
    clean_axes(ax1)

    ax1_r = ax1.twinx()
    b2 = ax1_r.bar(x + 0.18, df["iucn_clean_species_50km"], width=0.34, color=C_TERRA, alpha=0.88,
                   label="Clean IUCN Species (50 km, >=2000)")
    b2_ex = ax1_r.bar(x + 0.18, df["iucn_species_with_exact_coord"], width=0.34, color="#6E1D15", alpha=0.95,
                      label="Subset w/ Exact Coord (<=5 km)")
    ax1_r.set_ylabel("Clean GBIF IUCN Species (50 km Land)", color=C_TERRA)
    ax1_r.set_ylim(0, 62)
    ax1_r.spines["top"].set_visible(False)
    ax1_r.spines["right"].set_color(C_TERRA)
    ax1_r.tick_params(axis="y", colors=C_TERRA)

    for rect, val in zip(b1, df["dkmp_endemic_flora"]):
        ax1.text(rect.get_x() + rect.get_width()/2, val + 4, f"{int(val)}", ha="center", va="bottom", fontsize=7.3, color=C_SLATE)
    for rect, tot, ex in zip(b2, df["iucn_clean_species_50km"], df["iucn_species_with_exact_coord"]):
        ax1_r.text(rect.get_x() + rect.get_width()/2, tot + 1.2, f"{int(tot)}\n({int(ex)})",
                   ha="center", va="bottom", fontsize=6.7, fontweight="bold", color=C_TERRA, linespacing=1.05)

    ax1.legend([b1, b2, b2_ex],
               ["DKMP Endemic Flora", "IUCN Spp. 50 km (All >=2000)", "IUCN Spp. Exact (<=5 km)"],
               loc="upper right", fontsize=6.6)
    ax1.set_title("a) Endemism (DKMP) & Clean IUCN Species", loc="left", pad=8)

    # --- Panel B: Observer Effort Bias (50 km vs 15 km records & % within 5 km) ---
    rec50_k = df["gbif_records_50km_2000_2026"] / 1000.0
    rec15_k = df["gbif_records_15km_2000_2026"] / 1000.0
    p1 = ax2.bar(x - 0.19, rec50_k, width=0.34, color=C_BLUE, alpha=0.88, label="50 km Circle (k records)")
    p2 = ax2.bar(x + 0.19, rec15_k, width=0.34, color=C_SAGE, alpha=0.90, label="15 km Core (k records)")
    ax2.set_ylabel("GBIF Records 2000–2026 (Thousands)")
    ax2.set_xticks(x); ax2.set_xticklabels(labels)
    ax2.set_ylim(0, 124)
    clean_axes(ax2)

    for r50, r15, v50, v15, pct5 in zip(p1, p2, rec50_k, rec15_k, df["pct_records_within_5km"]):
        ax2.text(r50.get_x() + r50.get_width()/2, v50 + 2.0, f"{v50:.1f}k", ha="center", va="bottom", fontsize=7.0, color=C_BLUE)
        ax2.text(r15.get_x() + r15.get_width()/2 + 0.03, v15 + 2.0, f"{v15:.1f}k\n({pct5:.2f}%\n<5 km)",
                 ha="center", va="bottom", fontsize=6.0, color="#2D5239", linespacing=1.05)

    ax2.legend(loc="upper right", fontsize=6.9)
    ax2.set_title("b) Observer Effort Bias (50 km vs. 15 km)", loc="left", pad=8)

    # --- Panel C: iNat Research-Grade Introduced vs. GRIIS Turkiye Confirmed IAS (50 km & 15 km) ---
    w = 0.20
    c1 = ax3.bar(x - 1.5*w, df["inat_introduced_rg_50km"], width=w, color=C_LIGHT, edgecolor=C_BLUE, lw=0.6,
                 label="iNat RG Introduced (50 km)")
    c2 = ax3.bar(x - 0.5*w, df["griis_ias_rg_50km"], width=w, color=C_TERRA, alpha=0.92,
                 label="GRIIS Turkiye IAS (50 km)")
    c3 = ax3.bar(x + 0.5*w, df["inat_introduced_rg_15km"], width=w, color="#E9D8B4", edgecolor=C_OCHRE, lw=0.6,
                 label="iNat RG Introduced (15 km)")
    c4 = ax3.bar(x + 1.5*w, df["griis_ias_rg_15km"], width=w, color=C_OCHRE, alpha=0.95,
                 label="GRIIS Turkiye IAS (15 km)")
    ax3.set_ylabel("Confirmed Species Count (Research-Grade)")
    ax3.set_xticks(x); ax3.set_xticklabels(labels)
    ax3.set_ylim(0, 114)
    clean_axes(ax3)

    for bars, col in [(c1, C_BLUE), (c2, C_TERRA), (c3, "#8A6218"), (c4, "#7A4F08")]:
        for rect in bars:
            h = rect.get_height()
            ax3.text(rect.get_x() + rect.get_width()/2, h + 1.4, f"{int(h)}", ha="center", va="bottom", fontsize=6.4, color=col)

    ax3.legend(loc="upper right", fontsize=6.6, ncol=1)
    ax3.set_title("c) Introduced (iNat RG) vs. GRIIS Turkiye IAS", loc="left", pad=8)

    fig.suptitle("Modern Ambalaj (4 In-Scope Plants): Land-Clipped Biodiversity, Observer Effort & GRIIS Invasive Audit (2000–2026)",
                 fontsize=9.8, fontweight="bold", x=0.04, ha="left", y=1.01)
    fig.text(0.04, -0.05,
             "Notes: Equal land-clipped 15 km / 50 km circles (Natural Earth 10m); Zonguldak PM6 excluded (sister entity). GBIF filtered to year >= 2000, SPECIES rank, no fossils/botanic gardens; "
             "iNaturalist filtered to quality_grade=research & captive=false, cross-checked against GRIIS Turkiye (GBIF dataset acaa145f).",
             fontsize=6.6, color="#555555")

    os.makedirs(os.path.dirname(OUT_LOCAL), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_ART), exist_ok=True)
    fig.savefig(OUT_LOCAL, dpi=300, bbox_inches="tight")
    shutil.copy2(OUT_LOCAL, OUT_ART)
    plt.close(fig)
    print(f"Saved preview figure -> {OUT_LOCAL}")


if __name__ == "__main__":
    main()
