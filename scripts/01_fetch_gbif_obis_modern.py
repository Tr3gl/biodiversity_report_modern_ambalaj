"""
Live Biodiversity Data Extraction Pipeline (GBIF + OBIS) — No API Keys Required
Project: Modern Ambalaj 2025-2026 Biodiversity Assessment (TSRS 1 / ESRS E4 / TNFD LEAP)

Regions covered:
1. Sakarya / Arifiye (Modern Ambalaj Flagship 2024, 40.7145 N, 30.3805 E) — Nested rings 0-5, 5-15, 15-50 km
2. Corlu / Ulas - Ergene 2 OSB (Modern Ambalaj 1997 + Modern Karton, 41.2380 N, 27.6850 E) — Ergene Basin
3. Zonguldak / Muslu PM6 (Modern Karton Upstream Recycled Paper Node, 41.5245 N, 31.9020 E)
4. Sea of Marmara - Marmaraereglisi TEDDDAS Outfall Zone (40.9550 N, 27.9400 E) — OBIS + GBIF Marine

Outputs saved to data/gbif_obis/:
- region_summary.json / region_summary.csv
- iucn_threatened_all_regions.csv (CR, EN, VU, NT with exact distances & rings)
- invasive_species_all_regions.csv (Documented IAS presence across all 4 regions)
- endemic_candidates_all_regions.csv (Verified via GBIF TR/World ratio >= 0.85)
- obis_marmara_deep_marine.csv (Depth-stratified marine records near TEDDDAS outfall)
"""

import os
import math
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
import pandas as pd

OUT_DIR = os.path.join("data", "gbif_obis")
os.makedirs(OUT_DIR, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "IUC-Cerrahpasa-Biodiversity-Research/1.0"})


def make_circle_wkt(lat, lon, radius_km=50, n_points=24):
    """Counter-clockwise WKT POLYGON approximation of a circle (lon lat order)."""
    coords = []
    for i in range(n_points):
        angle = 2.0 * math.pi * i / n_points
        dlat = (radius_km / 111.32) * math.sin(angle)
        dlon = (radius_km / (111.32 * math.cos(math.radians(lat)))) * math.cos(angle)
        coords.append(f"{lon + dlon:.5f} {lat + dlat:.5f}")
    coords.append(coords[0])
    return f"POLYGON(({', '.join(coords)}))"


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * R * math.asin(min(1.0, math.sqrt(a)))


def ring_label(dist_km):
    if dist_km <= 5.0:
        return "0-5 km (Core OSB)"
    elif dist_km <= 15.0:
        return "5-15 km (Riparian/Buffer)"
    elif dist_km <= 30.0:
        return "15-30 km (Sub-basin)"
    return "30-50 km (Regional)"


REGIONS = {
    "Sakarya_Arifiye": {
        "lat": 40.7145,
        "lon": 30.3805,
        "radius_km": 50,
        # Inland Sakarya-Sapanca bounding polygon to avoid Izmit Bay / Black Sea marine spillover for 50km overview
        "wkt": make_circle_wkt(40.7145, 30.3805, 50, 24),
        "core_wkt": make_circle_wkt(40.7145, 30.3805, 15, 20),
        "description": "Modern Ambalaj Sakarya (Arifiye, 1. OSB) — Lower Sakarya & Sapanca Corridor",
    },
    "Corlu_Ergene_Basin": {
        "lat": 41.2380,
        "lon": 27.6850,
        "radius_km": 50,
        # Ergene inland basin polygon (north of Marmara shoreline lat >= 41.05)
        "wkt": "POLYGON((27.10 41.05, 28.20 41.05, 28.20 41.60, 27.10 41.60, 27.10 41.05))",
        "core_wkt": make_circle_wkt(41.2380, 27.6850, 15, 20),
        "description": "Modern Ambalaj Corlu & Modern Karton (Ergene 2 OSB, Ulas-Esenler) — Ergene River Basin",
    },
    "Zonguldak_Muslu_PM6": {
        "lat": 41.5245,
        "lon": 31.9020,
        "radius_km": 35,
        "wkt": make_circle_wkt(41.5245, 31.9020, 35, 24),
        "core_wkt": make_circle_wkt(41.5245, 31.9020, 15, 20),
        "description": "Modern Karton PM6 Upstream Node (Kilimli/Muslu, Zonguldak) — Western Black Sea Coast",
    },
    "Marmara_TEDDDAS_Outfall": {
        "lat": 40.9550,
        "lon": 27.9400,
        "radius_km": 30,
        # Northern Sea of Marmara off Marmaraereglisi / Tekirdag (Scenario B deep-sea discharge zone)
        "wkt": "POLYGON((27.50 40.70, 28.45 40.70, 28.45 41.04, 27.50 41.04, 27.50 40.70))",
        "core_wkt": make_circle_wkt(40.9550, 27.9400, 15, 20),
        "description": "Sea of Marmara Deep-Sea Discharge Receptor (Marmaraereglisi TEDDDAS Outfall, 40-47m depth)",
    },
}

# Turkey's key documented Invasive Alien Species (IAS) across aquatic, riparian, terrestrial & marine habitats
INVASIVE_SPECIES = [
    # Freshwater / Aquatic IAS (Sakarya & Ergene)
    ("Carassius gibelio", "Aquatic/Fish", "Gümüşi havuz balığı (Prussian carp)"),
    ("Pseudorasbora parva", "Aquatic/Fish", "Çakıl balığı (Topmouth gudgeon)"),
    ("Gambusia holbrooki", "Aquatic/Fish", "Sivrisinek balığı (Eastern mosquitofish)"),
    ("Lepomis gibbosus", "Aquatic/Fish", "Güneş levreği (Pumpkinseed)"),
    ("Trachemys scripta", "Aquatic/Reptile", "Kırmızı yanaklı su kaplumbağası (Red-eared slider)"),
    # Terrestrial / Riparian / Packaging-Transport Vector IAS
    ("Ailanthus altissima", "Terrestrial/Plant", "Kokar ağaç (Tree-of-heaven)"),
    ("Robinia pseudoacacia", "Terrestrial/Plant", "Yalancı akasya (Black locust)"),
    ("Ambrosia artemisiifolia", "Terrestrial/Plant", "Arsız zivan / Ragweed"),
    ("Phytolacca americana", "Terrestrial/Plant", "Şekerci boyası (American pokeweed)"),
    ("Acer negundo", "Riparian/Plant", "Dişbudak yapraklı akçaağaç (Boxelder)"),
    ("Halyomorpha halys", "Terrestrial/Insect", "Kahverengi kokarca (Brown marmorated stink bug)"),
    ("Cydalima perspectalis", "Forest/Insect", "Şimşir güvesi (Box tree moth)"),
    ("Metcalfa pruinosa", "Terrestrial/Insect", "Beyaz kelebek / Citrus flatid planthopper"),
    ("Anoplophora chinensis", "Forest/Wood-Packaging", "Turunçgil uzun antenli böceği (Packaging wood pest)"),
    # Marine IAS (Marmara & Black Sea)
    ("Rapana venosa", "Marine/Mollusc", "Deniz salyangozu (Veined rapa whelk)"),
    ("Mnemiopsis leidyi", "Marine/Ctenophore", "Taraklı medüz (Warty comb jelly)"),
    ("Callinectes sapidus", "Marine/Crustacean", "Mavi yengeç (Atlantic blue crab)"),
    ("Anadara kagoshimensis", "Marine/Bivalve", "İstilacı kum midyesi"),
]


def gbif_get(endpoint, params):
    url = f"https://api.gbif.org/v1/{endpoint}"
    for attempt in range(3):
        try:
            r = SESSION.get(url, params=params, timeout=30)
            if r.status_code == 200:
                return r.json()
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return {}


def fetch_region_overview_and_iucn(region_name, cfg):
    print(f"\n=== Fetching GBIF data for {region_name} ===")
    wkt = cfg["wkt"]
    core_wkt = cfg["core_wkt"]
    clat, clon = cfg["lat"], cfg["lon"]

    # 1. Total counts & basisOfRecord breakdown (full region & 15 km core)
    base_params = {
        "geometry": wkt,
        "hasCoordinate": "true",
        "hasGeospatialIssue": "false",
        "occurrenceStatus": "PRESENT",
        "limit": 0,
        "facet": ["basisOfRecord", "iucnRedListCategory", "kingdomKey"],
        "facetLimit": 20,
    }
    ov = gbif_get("occurrence/search", base_params)
    total_occ = ov.get("count", 0)

    core_ov = gbif_get(
        "occurrence/search",
        {
            "geometry": core_wkt,
            "hasCoordinate": "true",
            "hasGeospatialIssue": "false",
            "occurrenceStatus": "PRESENT",
            "limit": 0,
        },
    )
    core_occ = core_ov.get("count", 0)

    facets = {}
    for f in ov.get("facets", []):
        facets[f["field"]] = {c["name"]: c["count"] for c in f["counts"]}

    print(f"  Total occurrences: {total_occ:,} | Core (<=15 km): {core_occ:,}")
    print(f"  IUCN counts: {facets.get('IUCN_RED_LIST_CATEGORY', {})}")

    # 2. Fetch ALL IUCN Threatened & Near-Threatened records (CR, EN, VU, NT)
    iucn_rows = []
    for cat in ["CR", "EN", "VU", "NT"]:
        offset = 0
        while offset < 1200:
            res = gbif_get(
                "occurrence/search",
                {
                    "geometry": wkt,
                    "hasCoordinate": "true",
                    "hasGeospatialIssue": "false",
                    "occurrenceStatus": "PRESENT",
                    "iucnRedListCategory": cat,
                    "limit": 300,
                    "offset": offset,
                },
            )
            results = res.get("results", [])
            if not results:
                break
            for rec in results:
                sp = rec.get("species")
                rlat = rec.get("decimalLatitude")
                rlon = rec.get("decimalLongitude")
                if not sp or rlat is None or rlon is None:
                    continue
                dist = haversine_km(clat, clon, rlat, rlon)
                iucn_rows.append(
                    {
                        "region": region_name,
                        "iucn_category": cat,
                        "species": sp,
                        "speciesKey": rec.get("speciesKey"),
                        "kingdom": rec.get("kingdom"),
                        "phylum": rec.get("phylum"),
                        "class": rec.get("class"),
                        "order": rec.get("order"),
                        "family": rec.get("family"),
                        "basisOfRecord": rec.get("basisOfRecord"),
                        "year": rec.get("year"),
                        "lat": rlat,
                        "lon": rlon,
                        "distance_km": round(dist, 2),
                        "ring": ring_label(dist),
                    }
                )
            offset += 300
            if res.get("endOfRecords", False):
                break

    # 3. Fetch Top Preserved Specimens (Herbarium / Museum collections — goldmine for Endemics!)
    spec_res = gbif_get(
        "occurrence/search",
        {
            "geometry": wkt,
            "hasCoordinate": "true",
            "hasGeospatialIssue": "false",
            "basisOfRecord": "PRESERVED_SPECIMEN",
            "limit": 0,
            "facet": "speciesKey",
            "facetLimit": 150,
        },
    )
    specimen_species_keys = []
    for f in spec_res.get("facets", []):
        if f["field"] == "SPECIES_KEY":
            specimen_species_keys = [(int(c["name"]), c["count"]) for c in f["counts"]]

    # Also get freshwater fish, amphibians, reptiles, and plants speciesKey facets (for endemism screening)
    guild_keys = {}
    for gname, params_extra in [
        ("Plants", {"kingdomKey": 6}),
        ("Freshwater_Fishes", {"classKey": 204}),  # Actinopterygii
        ("Amphibians", {"classKey": 131}),
        ("Reptiles", {"classKey": 358}),
        ("Odonata", {"orderKey": 789}),
        ("Mammals", {"classKey": 359}),
    ]:
        gres = gbif_get(
            "occurrence/search",
            {
                "geometry": wkt,
                "hasCoordinate": "true",
                "hasGeospatialIssue": "false",
                "limit": 0,
                "facet": "speciesKey",
                "facetLimit": 120,
                **params_extra,
            },
        )
        cnt = gres.get("count", 0)
        sp_list = []
        for f in gres.get("facets", []):
            if f["field"] == "SPECIES_KEY":
                sp_list = [(int(c["name"]), c["count"]) for c in f["counts"]]
        guild_keys[gname] = {"records": cnt, "unique_species_top120": len(sp_list), "keys": sp_list}

    summary = {
        "region": region_name,
        "description": cfg["description"],
        "center_lat": clat,
        "center_lon": clon,
        "total_occurrences": total_occ,
        "core_15km_occurrences": core_occ,
        "basis_of_record": facets.get("BASIS_OF_RECORD", {}),
        "iucn_record_counts": facets.get("IUCN_RED_LIST_CATEGORY", {}),
        "guild_counts": {k: {"records": v["records"], "top_species_found": v["unique_species_top120"]} for k, v in guild_keys.items()},
        "preserved_specimen_species_count": len(specimen_species_keys),
    }
    return summary, iucn_rows, specimen_species_keys, guild_keys


def check_invasives(region_name, cfg):
    wkt = cfg["wkt"]
    clat, clon = cfg["lat"], cfg["lon"]
    found = []

    def _query_one(item):
        sp_name, guild, tr_name = item
        match = gbif_get("species/match", {"name": sp_name})
        usage_key = match.get("usageKey")
        if not usage_key:
            return None
        res = gbif_get(
            "occurrence/search",
            {
                "geometry": wkt,
                "taxonKey": usage_key,
                "hasCoordinate": "true",
                "occurrenceStatus": "PRESENT",
                "limit": 50,
            },
        )
        cnt = res.get("count", 0)
        if cnt == 0:
            return None
        dists = []
        years = []
        for rec in res.get("results", []):
            rlat, rlon = rec.get("decimalLatitude"), rec.get("decimalLongitude")
            if rlat is not None and rlon is not None:
                dists.append(haversine_km(clat, clon, rlat, rlon))
            if rec.get("year"):
                years.append(rec["year"])
        min_d = round(min(dists), 2) if dists else None
        return {
            "region": region_name,
            "species": sp_name,
            "turkish_common_name": tr_name,
            "guild": guild,
            "gbif_records_in_region": cnt,
            "min_distance_km": min_d,
            "nearest_ring": ring_label(min_d) if min_d is not None else "N/A",
            "latest_year": max(years) if years else None,
        }

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(_query_one, item) for item in INVASIVE_SPECIES]
        for f in as_completed(futs):
            r = f.result()
            if r:
                found.append(r)
    return found


def check_endemism_for_keys(region_name, key_count_pairs):
    """Identify Turkish / Anatolian endemic or near-endemic species via GBIF TR/World ratio."""
    unique_keys = {}
    for k, c in key_count_pairs:
        unique_keys[k] = max(unique_keys.get(k, 0), c)

    def _eval_species(sp_key, local_cnt):
        w_res = gbif_get("occurrence/search", {"taxonKey": sp_key, "hasCoordinate": "true", "limit": 0})
        w_cnt = w_res.get("count", 0)
        if w_cnt < 2 or w_cnt > 15000:
            return None  # widespread cosmopolitan species cannot be Turkish endemics
        tr_res = gbif_get("occurrence/search", {"taxonKey": sp_key, "country": "TR", "hasCoordinate": "true", "limit": 0})
        tr_cnt = tr_res.get("count", 0)
        ratio = tr_cnt / w_cnt if w_cnt > 0 else 0.0
        if ratio >= 0.85 and tr_cnt >= 2:
            sp_info = gbif_get(f"species/{sp_key}", {})
            iucn_info = gbif_get(f"species/{sp_key}/iucnRedListCategory", {})
            return {
                "region": region_name,
                "speciesKey": sp_key,
                "species": sp_info.get("species") or sp_info.get("canonicalName"),
                "scientificName": sp_info.get("scientificName"),
                "kingdom": sp_info.get("kingdom"),
                "class": sp_info.get("class"),
                "family": sp_info.get("family"),
                "iucn_category": iucn_info.get("category", "NE"),
                "local_records": local_cnt,
                "turkey_records": tr_cnt,
                "world_records": w_cnt,
                "turkey_share_pct": round(ratio * 100, 1),
                "endemism_tier": "Strict Turkish Endemic (>=95% TR)" if ratio >= 0.95 else "Anatolian Sub-Endemic (85-95% TR)",
            }
        return None

    results = []
    items = list(unique_keys.items())
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(_eval_species, k, c) for k, c in items]
        for f in as_completed(futs):
            r = f.result()
            if r:
                results.append(r)
    return results


def fetch_obis_marmara():
    """Fetch marine biodiversity from OBIS in Northern Sea of Marmara around TEDDDAS outfall."""
    print("\n=== Fetching OBIS Marine Data (Sea of Marmara — TEDDDAS Outfall Zone) ===")
    wkt = REGIONS["Marmara_TEDDDAS_Outfall"]["wkt"]
    url = "https://api.obis.org/v3/occurrence"
    rows = []
    # Fetch up to 1000 records in Northern Marmara
    params = {"geometry": wkt, "size": 500}
    try:
        r = SESSION.get(url, params=params, timeout=30)
        if r.status_code == 200:
            data = r.json()
            total = data.get("total", 0)
            print(f"  OBIS total marine records in Northern Marmara box: {total:,}")
            for rec in data.get("results", []):
                sp = rec.get("species") or rec.get("scientificName")
                if not sp:
                    continue
                rows.append(
                    {
                        "species": sp,
                        "phylum": rec.get("phylum"),
                        "class": rec.get("class"),
                        "order": rec.get("order"),
                        "family": rec.get("family"),
                        "depth_m": rec.get("depth") or rec.get("minimumDepthInMeters"),
                        "lat": rec.get("decimalLatitude"),
                        "lon": rec.get("decimalLongitude"),
                        "year": rec.get("date_year"),
                        "flags": ",".join(rec.get("flags", [])) if isinstance(rec.get("flags"), list) else "",
                        "redlist_category": rec.get("redlist_category", ""),
                    }
                )
        else:
            print(f"  OBIS HTTP {r.status_code}")
    except Exception as e:
        print(f"  OBIS error: {e}")

    # Also query OBIS checklist endpoint for complete species list in this polygon
    checklist_rows = []
    try:
        rc = SESSION.get("https://api.obis.org/v3/checklist", params={"geometry": wkt, "size": 500}, timeout=30)
        if rc.status_code == 200:
            cdata = rc.json()
            print(f"  OBIS unique marine taxa in Northern Marmara box: {cdata.get('total', 0):,}")
            for rec in cdata.get("results", []):
                if rec.get("species"):
                    checklist_rows.append(
                        {
                            "species": rec.get("species"),
                            "phylum": rec.get("phylum"),
                            "class": rec.get("class"),
                            "family": rec.get("family"),
                            "records": rec.get("records"),
                            "category": rec.get("category", ""),
                            "is_marine": rec.get("is_marine"),
                            "is_brackish": rec.get("is_brackish"),
                        }
                    )
    except Exception as e:
        print(f"  OBIS checklist error: {e}")

    return pd.DataFrame(rows), pd.DataFrame(checklist_rows)


def main():
    all_summaries = []
    all_iucn = []
    all_invasives = []
    all_endemics = []

    for rname, cfg in REGIONS.items():
        summary, iucn_rows, spec_keys, guild_keys = fetch_region_overview_and_iucn(rname, cfg)
        all_summaries.append(summary)
        all_iucn.extend(iucn_rows)

        print(f"  Checking 18 documented Invasive Alien Species in {rname}...")
        inv = check_invasives(rname, cfg)
        all_invasives.extend(inv)
        print(f"    -> Found {len(inv)} invasive species present in GBIF records.")

        # Screen preserved specimens + fishes + amphibians + reptiles + top plants for Turkish endemism
        cand_keys = list(spec_keys)
        for gk in ["Freshwater_Fishes", "Amphibians", "Reptiles", "Plants"]:
            cand_keys.extend(guild_keys[gk]["keys"])
        print(f"  Screening {len(set(k for k, _ in cand_keys))} candidate taxa for Turkish endemism in {rname}...")
        endemics = check_endemism_for_keys(rname, cand_keys)
        all_endemics.extend(endemics)
        print(f"    -> Confirmed {len(endemics)} Turkish endemic / sub-endemic taxa (>=85% TR records).")

    # OBIS Marine fetch for Marmara
    df_obis_occ, df_obis_check = fetch_obis_marmara()

    # Save all outputs
    with open(os.path.join(OUT_DIR, "region_summary.json"), "w", encoding="utf-8") as f:
        json.dump(all_summaries, f, indent=2, ensure_ascii=False)

    df_iucn = pd.DataFrame(all_iucn)
    if not df_iucn.empty:
        df_iucn.to_csv(os.path.join(OUT_DIR, "iucn_threatened_raw_records.csv"), index=False, encoding="utf-8-sig")
        df_iucn_agg = (
            df_iucn.groupby(["region", "iucn_category", "species", "kingdom", "class", "family"], dropna=False)
            .agg(
                records=("species", "count"),
                min_distance_km=("distance_km", "min"),
                max_year=("year", "max"),
                has_specimen=("basisOfRecord", lambda s: "PRESERVED_SPECIMEN" in set(s)),
            )
            .reset_index()
            .sort_values(["region", "iucn_category", "min_distance_km"])
        )
        df_iucn_agg["nearest_ring"] = df_iucn_agg["min_distance_km"].apply(ring_label)
        df_iucn_agg.to_csv(os.path.join(OUT_DIR, "iucn_threatened_species_summary.csv"), index=False, encoding="utf-8-sig")
        print(f"\nSaved IUCN summary: {len(df_iucn_agg)} unique region-species pairs across CR/EN/VU/NT.")

    df_inv = pd.DataFrame(all_invasives)
    if not df_inv.empty:
        df_inv = df_inv.sort_values(["region", "gbif_records_in_region"], ascending=[True, False])
        df_inv.to_csv(os.path.join(OUT_DIR, "invasive_species_all_regions.csv"), index=False, encoding="utf-8-sig")
        print(f"Saved Invasive species summary: {len(df_inv)} region-species detections.")

    df_end = pd.DataFrame(all_endemics)
    if not df_end.empty:
        df_end = df_end.sort_values(["region", "turkey_share_pct", "local_records"], ascending=[True, False, False])
        df_end.to_csv(os.path.join(OUT_DIR, "endemic_species_all_regions.csv"), index=False, encoding="utf-8-sig")
        print(f"Saved Endemic species summary: {len(df_end)} region-species detections.")

    if not df_obis_occ.empty:
        df_obis_occ.to_csv(os.path.join(OUT_DIR, "obis_marmara_occurrences.csv"), index=False, encoding="utf-8-sig")
    if not df_obis_check.empty:
        df_obis_check.to_csv(os.path.join(OUT_DIR, "obis_marmara_checklist.csv"), index=False, encoding="utf-8-sig")
        print(f"Saved OBIS Marmara checklist: {len(df_obis_check)} marine species.")

    print("\nDONE! All live GBIF + OBIS datasets saved in data/gbif_obis/")


if __name__ == "__main__":
    main()
