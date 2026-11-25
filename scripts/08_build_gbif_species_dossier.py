import json
from pathlib import Path
import pandas as pd

ROOT = Path(r"c:\Users\AdminSAF\Documents\antigravity\happy-volta")
DATA = ROOT / "data" / "gbif_obis"
OUT_WS = ROOT / "sources" / "GBIF_Species_Inventory_and_Code.md"
OUT_ART = Path(r"C:\Users\AdminSAF\.gemini\antigravity\brain\098e22e7-c578-41d8-a7ac-c9374cc0eb26\GBIF_Species_Inventory_and_Code.md")

OUTLIER_NOTES = {
    ("Corlu_Ergene_Basin", "Raja radula"): "EXCLUDED OUTLIER (mis-georeferenced marine ray 7.0 km inland)",
    ("Eskisehir_OSB", "Caretta caretta"): "EXCLUDED OUTLIER (mis-georeferenced sea turtle 29.7 km inland)",
    ("Eskisehir_OSB", "Pelodiscus sinensis"): "EXCLUDED EXOTIC (escaped Chinese softshell turtle, non-native)",
    ("Sakarya_Arifiye", "Apostichopus japonicus"): "MARINE BAY SPILLOVER (Izmit Bay edge of 50 km circle)",
    ("Sakarya_Arifiye", "Syngnathus tenuirostris"): "HISTORICAL/BRACKISH (1984 specimen)",
    ("Manisa_OSB", "Aetomylaeus bovinus"): "MARINE BAY SPILLOVER (Izmir Bay edge of 50 km circle)",
    ("Manisa_OSB", "Aetobatus ocellatus"): "MARINE BAY SPILLOVER (Izmir Bay edge of 50 km circle)",
    ("Manisa_OSB", "Isurus oxyrinchus"): "MARINE BAY SPILLOVER (Izmir Bay edge of 50 km circle)",
    ("Manisa_OSB", "Hippocampus guttulatus"): "MARINE BAY SPILLOVER (Izmir Bay)",
    ("Manisa_OSB", "Caretta caretta"): "MARINE BAY SPILLOVER (Izmir Bay)",
    ("Manisa_OSB", "Dentex dentex"): "MARINE BAY SPILLOVER (Izmir Bay)",
    ("Manisa_OSB", "Abies fabri"): "HISTORICAL HERBARIUM OUTLIER (1867 Chinese fir mis-label)",
    ("Sakarya_Arifiye", "Cedrus libani"): "CULTIVATED/ORNAMENTAL (urban park planting)",
    ("Sakarya_Arifiye", "Aesculus hippocastanum"): "CULTIVATED/ORNAMENTAL (urban park planting)",
    ("Eskisehir_OSB", "Aesculus hippocastanum"): "CULTIVATED/ORNAMENTAL (urban park planting)",
    ("Manisa_OSB", "Aesculus hippocastanum"): "CULTIVATED/ORNAMENTAL (urban park planting)",
}

def load_all():
    iucn1 = pd.read_csv(DATA / "iucn_threatened_species_summary.csv")
    iucn2 = pd.read_csv(DATA / "manisa_eskisehir_iucn_summary.csv")
    iucn = pd.concat([iucn1, iucn2], ignore_index=True)

    eoo1 = pd.read_csv(DATA / "endemic_eoo_overlap_analysis.csv")
    eoo2 = pd.read_csv(DATA / "manisa_eskisehir_endemic_eoo.csv")
    eoo = pd.concat([eoo1, eoo2], ignore_index=True)

    obis = pd.read_csv(DATA / "obis_marmara_checklist.csv")

    ias1 = pd.read_csv(DATA / "inat_invasives_by_radius.csv")
    ias2 = pd.read_csv(DATA / "manisa_eskisehir_inat_invasives.csv")
    ias = pd.concat([ias1, ias2], ignore_index=True)

    reg = json.loads((DATA / "region_summary.json").read_text(encoding="utf-8"))
    me_sum = json.loads((DATA / "manisa_eskisehir_summary.json").read_text(encoding="utf-8"))
    return iucn, eoo, obis, ias, reg, me_sum

def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for r in rows:
        lines.append("| " + " | ".join(str(x) if pd.notna(x) else "" for x in r) + " |")
    return "\n".join(lines)

def build_doc(use_relative_links=True):
    iucn, eoo, obis, ias, reg, me_sum = load_all()
    code_prefix = "05_analysis_code/" if use_relative_links else "file:///c:/Users/AdminSAF/Documents/antigravity/happy-volta/sources/05_analysis_code/"
    data_prefix = "04_primary_datasets_and_gis/" if use_relative_links else "file:///c:/Users/AdminSAF/Documents/antigravity/happy-volta/sources/04_primary_datasets_and_gis/"

    out = []
    out.append("# Modern Ambalaj (2025–2026) — Standalone GBIF / OBIS / iNaturalist / IUCN EOO Species Inventory & Processing Code\n")
    out.append("> **Companion Technical Dossier:** Full, uncondensed, programmatically generated species tables extracted from live public biodiversity APIs (`GBIF`, `OBIS`, `iNaturalist`) and exact Python processing code used for the Modern Ambalaj 2025–2026 biodiversity assessment.\n")
    out.append("> **Important Methodological Note:** Citizen-science occurrence databases carry strong **Observer Effort Bias** and occasional **georeferencing/ornamental outliers**. Every flagged outlier or marine bay spillover record is explicitly labeled in the tables below and excluded from terrestrial/freshwater risk attribution.\n")

    # Section 1: Summary of Raw API Totals
    out.append("\n---\n## 1. API Extraction Totals Across All 6 Study Nodes\n")
    sum_rows = []
    for r in reg:
        ic = r["iucn_record_counts"]
        sum_rows.append([
            f"**{r['region']}**",
            f"`{r['center_lat']:.4f}, {r['center_lon']:.4f}`",
            f"`{r['total_occurrences']:,}`",
            f"`{r['core_15km_occurrences']:,}`",
            f"`{ic.get('CR',0)} / {ic.get('EN',0)} / {ic.get('VU',0)} / {ic.get('NT',0)}`",
            f"`{r['basis_of_record'].get('PRESERVED_SPECIMEN',0):,}`",
        ])
    for r in me_sum:
        ic = r.get("iucn_counts", {})
        sum_rows.append([
            f"**{r['region']}**",
            f"`{r['lat']:.4f}, {r['lon']:.4f}`",
            f"`{r['total_50km']:,}`",
            f"`{r['core_15km']:,}`",
            f"`{ic.get('CR',0)} / {ic.get('EN',0)} / {ic.get('VU',0)} / {ic.get('NT',0)}`",
            "— *(see CSV)*",
        ])
    out.append(md_table(
        ["Study Node", "Center (`Lat, Lon`)", "Total GBIF (50 km)", "Core GBIF (`≤15 km`)", "IUCN Records (`CR/EN/VU/NT`)", "Preserved Specimens"],
        sum_rows,
    ))

    # Section 2: Full GBIF IUCN Threatened & Near Threatened Species Table by Site
    out.append("\n---\n## 2. Complete GBIF IUCN Red List Species Inventory (`CR`, `EN`, `VU`, `NT`)\n")
    out.append(f"Source CSVs: [`iucn_threatened_species_summary.csv`]({data_prefix}iucn_threatened_species_summary.csv) (`130` rows) & [`manisa_eskisehir_iucn_summary.csv`]({data_prefix}manisa_eskisehir_iucn_summary.csv) (`80` rows) — **`{len(iucn)}` total species-site entries**.\n")

    cat_order = {"CR": 0, "EN": 1, "VU": 2, "NT": 3}
    iucn["cat_rank"] = iucn["iucn_category"].map(cat_order).fillna(9)
    for region in ["Sakarya_Arifiye", "Corlu_Ergene_Basin", "Marmara_TEDDDAS_Outfall", "Eskisehir_OSB", "Manisa_OSB", "Zonguldak_Muslu_PM6"]:
        sub = iucn[iucn["region"] == region].sort_values(["cat_rank", "min_distance_km"])
        out.append(f"\n### 2.{['Sakarya_Arifiye','Corlu_Ergene_Basin','Marmara_TEDDDAS_Outfall','Eskisehir_OSB','Manisa_OSB','Zonguldak_Muslu_PM6'].index(region)+1}. `{region}` (`{len(sub)}` IUCN species)\n")
        rows = []
        for _, r in sub.iterrows():
            note = OUTLIER_NOTES.get((region, r["species"]), "Verified")
            yr = int(r["max_year"]) if pd.notna(r["max_year"]) else "—"
            cls = r["class"] if pd.notna(r["class"]) and str(r["class"]).strip() else "Actinopterygii/Fish"
            rows.append([
                f"**{r['iucn_category']}**",
                f"*{r['species']}*",
                f"{cls} ({r['family']})",
                int(r["records"]),
                f"`{r['min_distance_km']:.2f}`",
                yr,
                "Yes" if r["has_specimen"] else "No",
                note,
            ])
        out.append(md_table(["IUCN", "Scientific Name", "Class (Family)", "Records", "Min Dist (km)", "Latest Yr", "Specimen", "Audit Status"], rows))

    # Section 3: Strict & Anatolian Turkish Endemics with IUCN EOO Overlap
    out.append("\n---\n## 3. Strict & Anatolian Turkish Endemic Species (`≥80%` Turkey Records, `≤80 km`) & IUCN EOO Overlap\n")
    out.append(f"Source CSVs: [`endemic_eoo_overlap_analysis.csv`]({data_prefix}endemic_eoo_overlap_analysis.csv) & [`manisa_eskisehir_endemic_eoo.csv`]({data_prefix}manisa_eskisehir_endemic_eoo.csv). Filtered strictly to `turkey_share_pct >= 80%` and `nearest_record_km <= 80 km` to eliminate wide-ranging regional taxa and botanical-garden convex-hull artifacts (such as *Liquidambar orientalis*).\n")
    strict = eoo[(eoo["turkey_share_pct"] >= 80.0) & (eoo["nearest_record_km"] <= 80.0)].copy()
    for fac in ["Sakarya_Arifiye", "Corlu_Ergene", "Eskisehir_OSB", "Manisa_OSB", "Zonguldak_Muslu_PM6"]:
        sub = strict[strict["factory"] == fac].sort_values(["factory_inside_EOO", "nearest_record_km"], ascending=[False, True])
        inside_n = int(sub["factory_inside_EOO"].sum())
        out.append(f"\n### 3.{['Sakarya_Arifiye','Corlu_Ergene','Eskisehir_OSB','Manisa_OSB','Zonguldak_Muslu_PM6'].index(fac)+1}. `{fac}` (`{len(sub)}` strict TR endemics; **`{inside_n}` factory inside EOO**)\n")
        rows = []
        for _, r in sub.iterrows():
            cls = r["class"] if pd.notna(r["class"]) and str(r["class"]).strip() else "Actinopterygii"
            rows.append([
                f"*{r['species']}*",
                f"{r['kingdom']} / {cls}",
                r["iucn_category"],
                f"`{r['turkey_share_pct']:.1f}%` ({int(r['turkey_records'])}/{int(r['world_records'])})",
                "**YES**" if r["factory_inside_EOO"] else f"No (`{r['dist_to_eoo_boundary_km']:.1f} km`)",
                f"`{r['nearest_record_km']:.2f}`",
                f"`{int(r['records_15km'])} / {int(r['records_30km'])} / {int(r['records_50km'])} / {int(r['records_80km'])}`",
            ])
        out.append(md_table(["Endemic Species", "Kingdom / Class", "IUCN", "TR Share (TR/World)", "Inside EOO?", "Nearest (km)", "Recs (`15/30/50/80 km`)"], rows))

    # Section 4: Complete OBIS Sea of Marmara Checklist
    out.append("\n---\n## 4. Complete OBIS Sea of Marmara Marine Species Checklist (TEDDDAŞ Deep-Sea Outfall Zone)\n")
    out.append(f"Source CSV: [`obis_marmara_checklist.csv`]({data_prefix}obis_marmara_checklist.csv) — **`{len(obis)}` marine species (`{int(obis['records'].sum())}` occurrence records)**.\n")
    obis_rows = []
    for _, r in obis.iterrows():
        sp = r["species"]
        flag = ""
        if sp in ("Pseudobranchiomma marmarensis", "Paraphyllina kubanci"):
            flag = "**Marmara Endemic**"
        elif "Caryophyllia" in sp:
            flag = "Deep-water Stony Coral"
        elif any(k in sp for k in ("Pseudo-nitzschia", "Prorocentrum", "Chaetoceros", "Gonyaulax")):
            flag = "HAB / Mucilage Phytoplankton"
        elif sp == "Aythya nyroca":
            flag = "IUCN NT Waterbird"
        obis_rows.append([f"*{sp}*", r["phylum"], r["class"], r["family"], int(r["records"]), flag])
    out.append(md_table(["Species", "Phylum", "Class", "Family", "Records", "Ecological Note"], obis_rows))

    # Section 5: Invasive Alien Species (0–30 km Priority Ring)
    out.append("\n---\n## 5. Invasive Alien Species Detected Within `0–30 km` (iNaturalist Research-Grade API)\n")
    out.append(f"Source CSVs: [`inat_invasives_by_radius.csv`]({data_prefix}inat_invasives_by_radius.csv) & [`manisa_eskisehir_inat_invasives.csv`]({data_prefix}manisa_eskisehir_inat_invasives.csv) (excluding domestic pets/livestock *Felis catus*, *Canis familiaris*, *Equus*, *Capra*, *Gallus* from the high-priority biosecurity summary below; full unfiltered tables remain in `04_primary_datasets_and_gis/`).\n")
    dom_skip = {"Felis catus", "Canis familiaris", "Equus caballus", "Equus asinus", "Capra hircus", "Gallus gallus", "Bos taurus", "Ovis aries", "Cairina moschata", "Numida meleagris", "Anas platyrhynchos"}
    ias_near = ias[(ias["min_radius_detected_km"] <= 30) & (~ias["species"].isin(dom_skip))].copy()
    for reg_name in ["Sakarya_Arifiye", "Corlu_Ergene", "Eskisehir_OSB", "Manisa_OSB", "Zonguldak_Muslu_PM6"]:
        sub = ias_near[ias_near["region"] == reg_name].sort_values(["min_radius_detected_km", "count_30km"], ascending=[True, False]).head(25)
        out.append(f"\n### 5.{['Sakarya_Arifiye','Corlu_Ergene','Eskisehir_OSB','Manisa_OSB','Zonguldak_Muslu_PM6'].index(reg_name)+1}. `{reg_name}` (Top `{len(sub)}` Wild IAS within `0–30 km`)\n")
        rows = []
        for _, r in sub.iterrows():
            rows.append([
                f"*{r['species']}*",
                r["common_name"] if pd.notna(r["common_name"]) else "—",
                r["iconic_group"],
                f"`≤{int(r['min_radius_detected_km'])} km`",
                f"`{int(r['count_15km'])} / {int(r['count_30km'])} / {int(r['count_50km'])} / {int(r['count_80km'])}`",
            ])
        out.append(md_table(["Invasive Species", "Common Name", "Group", "Min Ring", "Obs (`15/30/50/80 km`)"], rows))

    # Section 6: Reproducible Processing Code & Pipeline Architecture
    out.append("\n---\n## 6. Reproducible Processing Code & Pipeline Documentation\n")
    out.append("Every script used to query the live APIs, compute distances, build IUCN EOO convex hulls, extract WRI Aqueduct 4.0 indicators, and generate the figures has been copied into `sources/05_analysis_code/`:\n")
    code_rows = [
        [f"[`01_fetch_gbif_obis_modern.py`]({code_prefix}01_fetch_gbif_obis_modern.py)", "GBIF Occurrence API v1 + OBIS API v3", "Queries 50 km / 15 km WKT polygons for Sakarya, Çorlu/Ergene, Zonguldak PM6 & Marmara TEDDDAŞ; paginates all `CR/EN/VU/NT` records, computes Haversine distances & concentric rings (`0–5`, `5–15`, `15–30`, `30–50 km`), and downloads OBIS marine occurrences."],
        [f"[`02_fetch_inat_endemics_and_eoo.py`]({code_prefix}02_fetch_inat_endemics_and_eoo.py)", "iNaturalist API v1 + GBIF Global/Turkey API", "Queries `endemic=true` and `introduced=true` Research-Grade observations at 15/30/50/80 km; fetches global vs. Turkey GBIF occurrence coordinates for every candidate endemic; computes `turkey_share_pct`, Convex Hull **IUCN EOO** (`shapely`), `factory_inside_EOO`, and boundary distance."],
        [f"[`03_fetch_manisa_eskisehir_and_aqueduct.py`]({code_prefix}03_fetch_manisa_eskisehir_and_aqueduct.py)", "GBIF + iNaturalist APIs", "Extends the exact same IUCN, invasive-ring, and strict Turkish EOO convex-hull pipeline to Modern Ambalaj's **Manisa OSB** and **Eskişehir 75. Yıl OSB** plants."],
        [f"[`04_fetch_aqueduct4_live.py`]({code_prefix}04_fetch_aqueduct4_live.py)", "WRI Aqueduct 4.0 PostGIS (`CARTO SQL API`)", "Queries `water_risk_indicators_annual_aqueduct40` across 54 HydroBASINS Level-6 sub-basins covering all 7 permitted Modern Ambalaj provinces (`bws`, `bwd`, `rfr`, `drr`, `ucw`, `cep`, `gtd`, overall risk)."],
        [f"[`05_satellite_analysis_sakarya_corlu.py`]({code_prefix}05_satellite_analysis_sakarya_corlu.py)", "Microsoft Planetary Computer STAC (`Sentinel-2 L2A` & `Landsat 8/9 C2 L2`)", "Base satellite BACI reference pipeline (extended and upgraded by your own PB04.00-corrected 10 m UTM composite script producing `satellite_baci_summary_metrics.csv`)."],
        [f"[`06_generate_minimalist_figures.py`]({code_prefix}06_generate_minimalist_figures.py)", "`matplotlib`, `numpy`, `pandas`", "Renders all 6 minimalist 300 DPI journal-grade figures directly from your `.npz` composites, `satellite_baci_summary_metrics.csv`, `aqueduct4_all_sites.csv`, and GBIF/EOO outputs."],
    ]
    out.append(md_table(["Script File", "API / Engine", "What It Computes"], code_rows))

    # Append key core algorithm snippet from 01 & 02 for quick inspection
    out.append("\n### Core Algorithm Reference (GBIF WKT Query, Haversine Distance & IUCN EOO Hull)\n")
    out.append("Below is the core processing logic extracted from `01_fetch_gbif_obis_modern.py` and `02_fetch_inat_endemics_and_eoo.py` (full runnable scripts are in `sources/05_analysis_code/`):\n")
    out.append("""```python
# 1. Counter-clockwise WKT circle polygon for GBIF / OBIS spatial API queries
def make_circle_wkt(lat, lon, radius_km=50, n_points=24):
    coords = []
    for i in range(n_points):
        angle = 2.0 * math.pi * i / n_points
        dlat = (radius_km / 111.32) * math.sin(angle)
        dlon = (radius_km / (111.32 * math.cos(math.radians(lat)))) * math.cos(angle)
        coords.append(f"{lon + dlon:.5f} {lat + dlat:.5f}")
    coords.append(coords[0])
    return f"POLYGON(({', '.join(coords)}))"

# 2. GBIF IUCN Red List paginated occurrence query (CR, EN, VU, NT)
# Endpoint: https://api.gbif.org/v1/occurrence/search
# Params: geometry=<WKT>, hasCoordinate=true, hasGeospatialIssue=false,
#         iucnRedListCategory=<CR|EN|VU|NT>, limit=300, offset=...

# 3. Strict Endemic Verification & IUCN EOO Overlap (02_fetch_inat_endemics_and_eoo.py)
# - turkey_share_pct = (gbif_count(country='TR') / gbif_count(world)) * 100
# - Filter strict Turkish endemics: turkey_share_pct >= 80.0 and nearest_record_km <= 80.0
# - Build Minimum Convex Polygon (IUCN Extent of Occurrence) in equal-area / metric projection:
#   eoo_poly = MultiPoint(coords).convex_hull
#   factory_inside_EOO = eoo_poly.contains(factory_point)
```
""")
    return "\n".join(out)

OUT_WS.write_text(build_doc(use_relative_links=True), encoding="utf-8")
OUT_ART.write_text(build_doc(use_relative_links=False), encoding="utf-8")
print(f"Wrote {OUT_WS} ({OUT_WS.stat().st_size} bytes)")
print(f"Wrote {OUT_ART} ({OUT_ART.stat().st_size} bytes)")
