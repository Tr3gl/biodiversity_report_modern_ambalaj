# Modern Ambalaj (2025–2026) — Biodiversity, Spatial Analysis & NbS Open Data and Code Repository

**Course:** İstanbul Üniversitesi-Cerrahpaşa, Department of Environmental Engineering — *Doğa ve Biyoçeşitlilik* (Prof. Dr. Nüket Sivri)  
**Working Group:** Grup 1 — Modern Ambalaj *Biyoçeşitlilik Çalışma Grubu* (Kaan Erdem Özgen, Abdul Semih Kurçenli, Linar Safiullin, Arin Kisin)

This repository openly archives all **reproducible Python pipelines, QGIS spatial masks (`.gpkg`), satellite thermal/vegetation composites (`.npz`), primary API biodiversity & water-risk datasets (GBIF, OBIS, iNaturalist, GRIIS Türkiye, WRI Aqueduct 4.0, EMODnet), and publication-grade figures (TR & EN, 300 DPI)** supporting the Modern Ambalaj (2025–2026) Biodiversity & Ecosystem Assessment.

> **Copyright Note:** Full-text third-party publisher PDFs (Elsevier, Springer, Taylor & Francis, Wiley, etc.) and corporate sustainability report PDFs are intentionally excluded from this public repository. Every cited paper, regulation, and official report is indexed with its verified DOI or official URL in [`sources/SOURCES_INDEX.md`](sources/SOURCES_INDEX.md).

---

## Repository Structure

```text
.
├── data/
│   ├── biodiversity_v2/         # Clean land-clipped (15 km & 50 km, 2000–2026) 4-plant biodiversity,
│   │                            #   Observer Effort, GRIIS Türkiye IAS, iNat/IUCN range polygons,
│   │                            #   4-basin freshwater fish audit, and Marmara TEDDDAŞ (sea+100 m) outputs
│   ├── composites/              # Cloud-masked Sentinel-2 L2A & Landsat 8/9 C2 L2 summer composites (.npz, 2019–2025)
│   ├── gpkg/                    # QGIS spatial masks: Sakarya & Çorlu main hall roofs and ambient/forest control zones
│   ├── gbif_obis/               # WRI Aqueduct 4.0 live sub-basin & province water-risk extracts + raw API caches
│   └── summary/                 # Multi-year satellite thermal (LST / ΔT) & drought (NDVI / NDMI) summary CSV
├── figures_modern_tr/           # Final 300-DPI Turkish figures (Şekil 1 – Şekil 6) used in the report
├── figures_modern/              # Final 300-DPI English figures (Fig. 1 – Fig. 6)
├── sources/
│   ├── 04_primary_datasets_and_gis/  # Mirrored GIS masks (.gpkg) & primary dataset archive
│   ├── 05_analysis_code/             # Numbered reproducible Python pipeline (Scripts 01–10)
│   ├── SOURCES_INDEX.md              # Complete bibliography & verified DOI / URL index
│   └── GBIF_Species_Inventory_and_Code.md
└── scripts/                     # Full working analysis scripts
```

---

## Key Analysis Pipelines (`sources/05_analysis_code/`)

| Script | Purpose |
| :--- | :--- |
| `04_fetch_aqueduct4_live.py` | Live WRI Aqueduct 4.0 multi-indicator extraction (`bws`, `bwd`, `rfr`, `drr`, `cep`, `overall`) across all 7 in-scope Modern Ambalaj facilities |
| `05_satellite_analysis_sakarya_corlu.py` | Cloud-masked Sentinel-2 L2A & Landsat 8/9 C2 L2 summer composites (2019–2025) using the QGIS `.gpkg` masks |
| `06_generate_minimalist_figures.py` | Generates English 300-DPI figures (`figures_modern/`) |
| `07_clean_biodiversity_pipeline.py` | Reproducible 4-plant (Sakarya, Çorlu, Eskişehir, Manisa) land-clipped `15/50 km` GBIF (`2000–2026`, `SPECIES` rank), iNaturalist (`research`, `captive=false`), **GRIIS Türkiye** IAS cross-check (`doi:10.15468/r88y8n`), Observer Effort (`% <5 km`), and official iNat/IUCN range-polygon overlap (`z=8`) |
| `08_generate_fig4_v2_preview.py` | Generates the 4-site biodiversity, observer effort, and GRIIS IAS panel (`fig4`) |
| `09_marmara_and_freshwater_fish_audit.py` | 4-basin Turkish freshwater fish audit (`Çiçek et al., 2023`) + Sea of Marmara TEDDDAŞ outfall (`40.9800° N, 28.0050° E`, `-45.25 m` EMODnet depth, `sea + 100 m` coastal buffer, OBIS sampling bias & marine endemics) |
| `10_generate_turkish_figures.py` | Regenerates all 6 publication-grade figures in Turkish (`figures_modern_tr/`) |

---

## Reproducing the Figures Locally

```bash
pip install numpy pandas matplotlib requests
python sources/05_analysis_code/10_generate_turkish_figures.py
```

All GIS masks (`sakarya_roof.gpkg`, `sakarya_control.gpkg`, `corlu_roof.gpkg`, `corlu_control.gpkg`) can be inspected directly in **QGIS** under `data/gpkg/`.
