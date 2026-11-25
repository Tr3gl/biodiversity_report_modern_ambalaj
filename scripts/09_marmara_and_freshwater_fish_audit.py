"""
Script 09: Deep API Audit — (A) 4-Basin Freshwater Fishes (incl. LC Endemics & Pre/Post-2000)
           and (B) Sea of Marmara Marine Biodiversity (30 km TEDDDAS Zone vs Whole Marmara)
           + (C) Open-Access / Paywall Status Check for Key Taxonomic Papers.

Saves all outputs to data/biodiversity_v2/ (does NOT modify any report files).
"""

import os
import json
import math
import time
import numpy as np
import pandas as pd
import requests
from matplotlib.path import Path as MplPath

OUT_DIR = os.path.join("data", "biodiversity_v2")
os.makedirs(OUT_DIR, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "IUC-Cerrahpasa-ModernAmbalaj-DeepAudit/1.0"})

SITES = {
    "Sakarya_Arifiye": (40.7145, 30.3805),
    "Corlu_Ergene":    (41.2380, 27.6850),
    "Eskisehir_OSB":   (39.7390, 30.6550),
    "Manisa_OSB":      (38.6165, 27.3650),
}
OUTFALL = (40.9800, 28.0050)  # ~4.5 km offshore Sultankoy/Marmaraereglisi (-45.25 m EMODnet)

# Authoritative NW Anatolia / Thrace / Gediz freshwater fish & lamprey checklist (Cicek et al. 2023)
FRESHWATER_FISH_CHECKLIST = [
    # Strict Turkish / Anatolian Endemics & Threatened
    ("Lampetra lanceolata", "Strict TR Endemic", "CR", "Lower Sakarya / Black Sea"),
    ("Oxynoemacheilus simavicus", "Strict TR Endemic", "CR", "Sakarya / Simav / Susurluk"),
    ("Oxynoemacheilus banarescui", "Strict TR Endemic", "NT", "Western Black Sea / Sakarya"),
    ("Oxynoemacheilus theophilii", "Aegean/W.Anatolia", "LC", "Gediz / Bakircay"),
    ("Alburnus escherichii", "Strict TR Endemic", "LC", "Sakarya / NW Anatolia"),
    ("Alburnus istanbulensis", "Regional Endemic", "LC", "Thrace / Marmara / Ergene"),
    ("Alburnus battalgilae", "Strict TR Endemic", "VU", "Gediz / W. Anatolia"),
    ("Squalius pursakensis", "Strict TR Endemic", "LC", "Sakarya / Porsuk"),
    ("Squalius fellowesii", "Strict TR Endemic", "LC", "Aegean / Gediz"),
    ("Capoeta baliki", "Strict TR Endemic", "LC", "Sakarya / NW Anatolia"),
    ("Capoeta bergamae", "Strict TR Endemic", "NT", "Gediz / Bakircay"),
    ("Chondrostoma holmwoodii", "Strict TR Endemic", "VU", "Gediz / Bakircay"),
    ("Chondrostoma angorense", "Strict TR Endemic", "LC", "Sakarya / Kizilirmak"),
    ("Salmo abanticus", "Strict TR Endemic", "VU", "Lake Abant / Sakarya upper"),
    ("Cobitis simplicispina", "Strict TR Endemic", "LC", "Sakarya / Central Anatolia"),
    ("Cobitis fahirae", "Strict TR Endemic", "LC", "NW Anatolia / Gediz"),
    ("Gobio sakaryaensis", "Strict TR Endemic", "LC", "Sakarya Basin"),
    ("Seminemacheilus lendlii", "Strict TR Endemic", "VU", "Sakarya / Central Anatolia"),
    ("Luciobarbus escherichii", "Euxine-Anatolian", "LC", "Sakarya / NW Anatolia"),
    ("Barbus pergamonensis", "Aegean Endemic", "LC", "Gediz / Bakircay"),
    ("Anguilla anguilla", "Catadromous Native", "CR", "All coastal basins"),
    ("Cyprinus carpio", "Native/Introduced", "VU", "All basins"),
    # Freshwater Invasive Fish (GRIIS Turkiye)
    ("Carassius gibelio", "Invasive (GRIIS)", "LC", "All basins"),
    ("Pseudorasbora parva", "Invasive (GRIIS)", "LC", "All basins"),
    ("Gambusia holbrooki", "Invasive (GRIIS)", "LC", "All basins"),
    ("Lepomis gibbosus", "Invasive (GRIIS)", "LC", "Thrace / NW Anatolia"),
]

# Key Sea of Marmara marine indicators (endemics, cetaceans, seagrasses, corals, threatened, IAS, mucilage)
MARMARA_INDICATORS = [
    ("Tursiops truncatus", "Cetacea", "LC (Med VU)", "Bottlenose dolphin"),
    ("Phocoena phocoena", "Cetacea", "EN (Black Sea/Marmara)", "Harbor porpoise"),
    ("Delphinus delphis", "Cetacea", "EN (Med)", "Short-beaked common dolphin"),
    ("Pinna nobilis", "Bivalvia", "CR", "Noble pen shell (Marmara refuge / MME)"),
    ("Pseudobranchiomma marmarensis", "Polychaeta", "Marmara Endemic", "Renamed Bispira marmarensis (2023)"),
    ("Bispira marmarensis", "Polychaeta", "Marmara Endemic", "Valid 2023 combination"),
    ("Paraphyllina kubanci", "Scyphozoa", "Marmara Endemic", "Deep-water jellyfish"),
    ("Caryophyllia smithii", "Anthozoa", "Protected Coral", "Stony cup coral"),
    ("Savalia savaglia", "Anthozoa", "Protected Coral", "False black coral (Marmara deep)"),
    ("Posidonia oceanica", "Seagrass", "LC (Habitat Priority)", "Neptune grass"),
    ("Zostera marina", "Seagrass", "LC (Habitat Priority)", "Eelgrass"),
    ("Zostera noltei", "Seagrass", "LC (Habitat Priority)", "Dwarf eelgrass"),
    ("Cymodocea nodosa", "Seagrass", "LC (Habitat Priority)", "Little Neptune grass"),
    ("Sciaena umbra", "Teleostei", "NT", "Brown meagre"),
    ("Pomatomus saltatrix", "Teleostei", "VU", "Bluefish (Lufer)"),
    ("Squalus acanthias", "Elasmobranchii", "VU", "Spiny dogfish"),
    ("Raja clavata", "Elasmobranchii", "NT", "Thornback ray"),
    ("Puffinus yelkouan", "Seabird", "VU", "Yelkouan shearwater"),
    ("Rapana venosa", "Marine IAS", "GRIIS IAS", "Veined rapa whelk"),
    ("Mnemiopsis leidyi", "Marine IAS", "GRIIS IAS", "Warty comb jelly"),
    ("Callinectes sapidus", "Marine IAS", "GRIIS IAS", "Blue crab"),
    ("Anadara kagoshimensis", "Marine IAS", "GRIIS IAS", "Invasive ark clam"),
    ("Gonyaulax fragilis", "Mucilage/HAB", "Dinoflagellate", "Key mucilage polysaccharide producer"),
    ("Pseudo-nitzschia seriata", "Mucilage/HAB", "Diatom", "ASP-linked diatom"),
    ("Prorocentrum cordatum", "Mucilage/HAB", "Dinoflagellate", "Eutrophication HAB"),
]

KEY_DOIS = [
    ("Cicek et al. (2023) Freshwater Fishes of Turkiye", "10.55730/1300-0179.3147"),
    ("Cinar & Giangrande (2018) P. marmarensis", "10.1007/s12526-017-0734-z"),
    ("Putignano et al. (2023) Bispira marmarensis", "10.12681/mms.32610"),
    ("Cinar et al. (2021a) Pinna nobilis Marmara", "10.12681/mms.25289"),
    ("Cinar et al. (2021b) Pinna nobilis MME Marmara", "10.12681/mms.27137"),
    ("Cinar et al. (2021c) Marine Alien Species Turkey", "10.1371/journal.pone.0251086"),
    ("GRIIS Turkiye (ISSG/GBIF)", "10.15468/r88y8n"),
    ("Santamouris (2014) Cool Roofs Review", "10.1016/j.solener.2012.07.003"),
]


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def make_circle_wkt(lat, lon, radius_km, n_points=32):
    coords = []
    for i in range(n_points):
        angle = 2.0 * math.pi * i / n_points
        dlat = (radius_km / 111.32) * math.sin(angle)
        dlon = (radius_km / (111.32 * math.cos(math.radians(lat)))) * math.cos(angle)
        coords.append(f"{lon + dlon:.5f} {lat + dlat:.5f}")
    coords.append(coords[0])
    return f"POLYGON(({', '.join(coords)}))"


def api_get(url, params=None, retries=4, timeout=45):
    for a in range(retries):
        try:
            r = SESSION.get(url, params=params, timeout=timeout)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (2 ** a))
                continue
            return None
        except Exception:
            time.sleep(1.2 * (2 ** a))
    return None


def load_masker():
    with open(os.path.join(OUT_DIR, "ne_10m_land_turkey.json"), "r", encoding="utf-8") as f:
        rings = [np.array(r, dtype=np.float64) for r in json.load(f)]
    paths = [MplPath(r) for r in rings]
    bboxes = [(r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()) for r in rings]
    segs_a, segs_b = [], []
    for r in rings:
        m = (r[:, 0] >= 26.4) & (r[:, 0] <= 30.1) & (r[:, 1] >= 40.2) & (r[:, 1] <= 41.3)
        idx = np.where(m[:-1] | m[1:])[0]
        if len(idx) > 0:
            segs_a.append(r[idx])
            segs_b.append(r[idx + 1])
    ma = np.vstack(segs_a)
    mb = np.vstack(segs_b)

    def is_land(lons, lats):
        pts = np.column_stack([lons, lats])
        res = np.zeros(len(pts), dtype=bool)
        for p, (x0, y0, x1, y1) in zip(paths, bboxes):
            in_b = (~res) & (lons >= x0) & (lons <= x1) & (lats >= y0) & (lats <= y1)
            if in_b.any():
                res[in_b] = p.contains_points(pts[in_b])
        return res

    def coast_dist_m(lon, lat):
        cos_lat = math.cos(math.radians(lat))
        ax = (ma[:, 0] - lon) * 111320.0 * cos_lat
        ay = (ma[:, 1] - lat) * 111320.0
        bx = (mb[:, 0] - lon) * 111320.0 * cos_lat
        by = (mb[:, 1] - lat) * 111320.0
        dx, dy = bx - ax, by - ay
        t = np.clip(-(ax * dx + ay * dy) / (dx * dx + dy * dy + 1e-12), 0.0, 1.0)
        return float(np.sqrt(np.min((ax + t * dx) ** 2 + (ay + t * dy) ** 2)))

    return is_land, coast_dist_m


# ===========================================================================
# PART A: FRESHWATER FISH AUDIT ACROSS 4 BASINS (WHO IS WHERE + PRE/POST 2000)
# ===========================================================================
def audit_freshwater_fishes(is_land):
    print("\n================ PART A: FRESHWATER FISHES ACROSS 4 BASINS ================")
    rows = []
    # Match each checklist species to exact GBIF taxonKey once
    for sp, end_status, iucn, exp_basin in FRESHWATER_FISH_CHECKLIST:
        m = api_get("https://api.gbif.org/v1/species/match", {"name": sp, "strict": "true"})
        if not m or not m.get("usageKey"):
            print(f"  [MISS] {sp}")
            continue
        tkey = m.get("speciesKey") or m.get("usageKey")
        matched_name = m.get("species") or m.get("canonicalName") or sp

        # Fetch ALL occurrences of this species inside Turkey (max 3000) to check all 4 basins at once!
        all_recs = []
        offset = 0
        while offset < 3000:
            res = api_get("https://api.gbif.org/v1/occurrence/search", {
                "taxonKey": tkey,
                "country": "TR",
                "hasCoordinate": "true",
                "hasGeospatialIssue": "false",
                "occurrenceStatus": "PRESENT",
                "limit": 300,
                "offset": offset,
            })
            if not res:
                break
            batch = res.get("results", [])
            all_recs.extend(batch)
            if res.get("endOfRecords", True) or not batch:
                break
            offset += len(batch)

        tr_total = len(all_recs)
        tr_post2000 = sum(1 for r in all_recs if (r.get("year") or 0) >= 2000)

        # Evaluate each of the 4 Modern Ambalaj basins (land-clipped 50 km & 15 km)
        basin_info = {}
        if all_recs:
            lons = np.array([r["decimalLongitude"] for r in all_recs], dtype=np.float64)
            lats = np.array([r["decimalLatitude"] for r in all_recs], dtype=np.float64)
            land_ok = is_land(lons, lats)
        else:
            land_ok = np.array([], dtype=bool)

        for sname, (slat, slon) in SITES.items():
            post50, pre50, post15, min_post, latest_yr = 0, 0, 0, 999.0, None
            for r, ok in zip(all_recs, land_ok):
                if not ok:
                    continue
                d = haversine_km(slat, slon, r["decimalLatitude"], r["decimalLongitude"])
                if d <= 50.0:
                    yr = r.get("year") or 0
                    if yr >= 2000:
                        post50 += 1
                        if d <= 15.0:
                            post15 += 1
                        if d < min_post:
                            min_post = d
                        if latest_yr is None or yr > latest_yr:
                            latest_yr = yr
                    else:
                        pre50 += 1
            if post50 > 0:
                basin_info[sname] = f"{post50} (15km:{post15}, min {min_post:.1f}km, {latest_yr})"
            elif pre50 > 0:
                basin_info[sname] = f"PRE-2000 ONLY ({pre50})"
            else:
                basin_info[sname] = "-"

        rows.append({
            "species": sp,
            "gbif_accepted": matched_name,
            "status": end_status,
            "iucn": iucn,
            "expected_basin": exp_basin,
            "TR_total": tr_total,
            "TR_2000_2026": tr_post2000,
            **basin_info,
        })

    df_fish = pd.DataFrame(rows)
    df_fish.to_csv(os.path.join(OUT_DIR, "freshwater_fish_4basins_audit.csv"), index=False, encoding="utf-8-sig")
    print(df_fish[["species", "status", "iucn", "TR_2000_2026", "Sakarya_Arifiye", "Corlu_Ergene", "Eskisehir_OSB", "Manisa_OSB"]].to_string(index=False))

    # Also do a discovery scan: top recorded freshwater fish species (2000-2026) in each 50 km land-clipped basin
    print("\n--- Discovery: ALL GBIF Fish Species (2000-2026, 50 km land-clipped) per Basin ---")
    disc_rows = []
    # GBIF classKeys: Actinopterygii=204, Petromyzonti=102 (also query family/order via phylum Chordata + class)
    for sname, (slat, slon) in SITES.items():
        wkt = make_circle_wkt(slat, slon, 50.0, 28)
        sp_counts = {}
        for ckey in [204, 102]:  # Actinopterygii & Petromyzonti
            res = api_get("https://api.gbif.org/v1/occurrence/search", {
                "geometry": wkt, "classKey": ckey,
                "hasCoordinate": "true", "hasGeospatialIssue": "false",
                "occurrenceStatus": "PRESENT", "year": "2000,2026",
                "limit": 300,
            })
            if not res:
                continue
            batch = res.get("results", [])
            if not batch:
                continue
            lons = np.array([r["decimalLongitude"] for r in batch], dtype=np.float64)
            lats = np.array([r["decimalLatitude"] for r in batch], dtype=np.float64)
            ok_arr = is_land(lons, lats)
            for r, ok in zip(batch, ok_arr):
                if not ok:
                    continue
                sp = (r.get("species") or "").strip()
                if sp:
                    sp_counts[sp] = sp_counts.get(sp, 0) + 1
        top = sorted(sp_counts.items(), key=lambda x: -x[1])
        print(f"  {sname:16s}: {len(top)} fish spp on land (>=2000) | Top 8: {top[:8]}")
        for sp, cnt in top:
            disc_rows.append({"site": sname, "species": sp, "land_records_2000_2026": cnt})
    pd.DataFrame(disc_rows).to_csv(os.path.join(OUT_DIR, "freshwater_fish_discovery_4basins.csv"), index=False, encoding="utf-8-sig")
    return df_fish


# ===========================================================================
# PART B: SEA OF MARMARA — SAMPLING EFFORT + FLAGSHIP INDICATORS (30 km vs WHOLE MARMARA)
# ===========================================================================
def audit_marmara_marine(is_land, coast_dist_m):
    print("\n================ PART B: SEA OF MARMARA DEEP MARINE AUDIT ================")
    marmara_whole_wkt = "POLYGON((26.60 40.30, 29.95 40.30, 29.95 41.15, 26.60 41.15, 26.60 40.30))"
    tedddas_30_wkt = make_circle_wkt(OUTFALL[0], OUTFALL[1], 30.0, 32)
    bosphorus_30_wkt = make_circle_wkt(40.9000, 29.0500, 30.0, 32)   # Istanbul / Princes' Islands benchmark!
    south_marmara_30_wkt = make_circle_wkt(40.5000, 27.6500, 30.0, 32)  # Marmara Islands / Kapidag benchmark!

    # 1. Compare OBIS & GBIF marine sampling density: TEDDDAS vs Princes' Islands vs South Marmara vs Whole Marmara
    zones = [
        ("Whole_Sea_of_Marmara", marmara_whole_wkt),
        ("TEDDDAS_30km_Marmaraereglisi", tedddas_30_wkt),
        ("PrincesIslands_Bosphorus_30km", bosphorus_30_wkt),
        ("MarmaraIslands_South_30km", south_marmara_30_wkt),
    ]
    effort_rows = []
    for zname, zwkt in zones:
        ob = api_get("https://api.obis.org/v3/statistics", {"geometry": zwkt})
        ob_rec = ob.get("records", 0) if ob else 0
        ob_spp = ob.get("species", 0) if ob else 0
        ob_ds  = ob.get("datasets", 0) if ob else 0
        gb = api_get("https://api.gbif.org/v1/occurrence/search", {
            "geometry": zwkt, "hasCoordinate": "true", "hasGeospatialIssue": "false",
            "occurrenceStatus": "PRESENT", "year": "2000,2026", "limit": 0,
        })
        gb_rec = gb.get("count", 0) if gb else 0
        effort_rows.append({
            "zone": zname,
            "obis_records": ob_rec,
            "obis_species": ob_spp,
            "obis_datasets": ob_ds,
            "gbif_all_records_2000_2026": gb_rec,
        })
    df_eff = pd.DataFrame(effort_rows)
    df_eff.to_csv(os.path.join(OUT_DIR, "marmara_sampling_effort_comparison.csv"), index=False, encoding="utf-8-sig")
    print("\n--- Marmara Sampling Effort Comparison (TEDDDAS vs Istanbul/Princes' Islands vs South Marmara) ---")
    print(df_eff.to_string(index=False))

    # 2. Check ALL 25 Flagship Marmara Marine Indicators in OBIS + GBIF (Whole Marmara vs TEDDDAS 30 km sea+100m)
    ind_rows = []
    for sp, grp, status, note in MARMARA_INDICATORS:
        # OBIS counts: Whole Marmara vs TEDDDAS 30 km
        ob_w = api_get("https://api.obis.org/v3/occurrence", {"scientificname": sp, "geometry": marmara_whole_wkt, "size": 1})
        ob_w_cnt = ob_w.get("total", 0) if ob_w else 0
        ob_t = api_get("https://api.obis.org/v3/occurrence", {"scientificname": sp, "geometry": tedddas_30_wkt, "size": 1})
        ob_t_cnt = ob_t.get("total", 0) if ob_t else 0

        # GBIF counts (2000-2026): match taxonKey first
        m = api_get("https://api.gbif.org/v1/species/match", {"name": sp, "strict": "true"})
        gb_w_cnt, gb_t_sea100 = 0, 0
        if m and m.get("usageKey"):
            tkey = m.get("speciesKey") or m.get("usageKey")
            gw = api_get("https://api.gbif.org/v1/occurrence/search", {
                "taxonKey": tkey, "geometry": marmara_whole_wkt,
                "hasCoordinate": "true", "hasGeospatialIssue": "false",
                "occurrenceStatus": "PRESENT", "year": "2000,2026", "limit": 0,
            })
            gb_w_cnt = gw.get("count", 0) if gw else 0
            gt = api_get("https://api.gbif.org/v1/occurrence/search", {
                "taxonKey": tkey, "geometry": tedddas_30_wkt,
                "hasCoordinate": "true", "hasGeospatialIssue": "false",
                "occurrenceStatus": "PRESENT", "year": "2000,2026", "limit": 300,
            })
            if gt and gt.get("results"):
                b = gt["results"]
                lons = np.array([r["decimalLongitude"] for r in b], dtype=np.float64)
                lats = np.array([r["decimalLatitude"] for r in b], dtype=np.float64)
                lflags = is_land(lons, lats)
                for r, lo, la, lf in zip(b, lons, lats, lflags):
                    if haversine_km(OUTFALL[0], OUTFALL[1], la, lo) <= 30.0:
                        if (not lf) or (coast_dist_m(lo, la) <= 100.0):
                            gb_t_sea100 += 1

        ind_rows.append({
            "species": sp,
            "group": grp,
            "status": status,
            "OBIS_whole_Marmara": ob_w_cnt,
            "OBIS_TEDDDAS_30km": ob_t_cnt,
            "GBIF_whole_Marmara_2000": gb_w_cnt,
            "GBIF_TEDDDAS_30km_sea100m": gb_t_sea100,
            "note": note,
        })

    df_ind = pd.DataFrame(ind_rows)
    df_ind.to_csv(os.path.join(OUT_DIR, "marmara_flagship_indicators_audit.csv"), index=False, encoding="utf-8-sig")
    print("\n--- Marmara Flagship Indicators (Whole Sea of Marmara vs TEDDDAS 30 km) ---")
    print(df_ind[["species", "group", "status", "OBIS_whole_Marmara", "OBIS_TEDDDAS_30km", "GBIF_whole_Marmara_2000", "GBIF_TEDDDAS_30km_sea100m"]].to_string(index=False))
    return df_eff, df_ind


# ===========================================================================
# PART C: OPEN-ACCESS vs PAYWALL CHECK FOR KEY TAXONOMIC PAPERS
# ===========================================================================
def check_paper_oa_status():
    print("\n================ PART C: OPEN-ACCESS vs PAYWALL CHECK ================")
    rows = []
    for label, doi in KEY_DOIS:
        oa_url, is_oa, journal, year = "", None, "", None
        res = api_get(f"https://api.openalex.org/works/https://doi.org/{doi}")
        if res:
            oa = res.get("open_access", {}) or {}
            is_oa = oa.get("is_oa")
            oa_url = oa.get("oa_url") or ""
            year = res.get("publication_year")
            loc = (res.get("primary_location") or {}).get("source") or {}
            journal = loc.get("display_name", "")
        rows.append({
            "paper": label, "doi": doi, "year": year,
            "journal": journal, "is_open_access": is_oa, "oa_url": oa_url
        })
    df_oa = pd.DataFrame(rows)
    df_oa.to_csv(os.path.join(OUT_DIR, "new_taxonomic_papers_oa_check.csv"), index=False, encoding="utf-8-sig")
    print(df_oa[["paper", "doi", "is_open_access", "oa_url"]].to_string(index=False))
    return df_oa


def main():
    is_land, coast_dist_m = load_masker()
    audit_freshwater_fishes(is_land)
    audit_marmara_marine(is_land, coast_dist_m)
    check_paper_oa_status()
    print("\nALL DEEP AUDITS COMPLETE -> data/biodiversity_v2/")


if __name__ == "__main__":
    main()
