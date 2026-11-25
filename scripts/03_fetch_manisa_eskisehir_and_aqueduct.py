"""
Script 03:
1. Live WRI Aqueduct 4.0 Multi-Indicator Query (All 13 Water Risk Indicators) for all 7 Modern Ambalaj plants + Zonguldak PM6
2. Live GBIF + iNaturalist (15/30/50/80 km) + IUCN Threatened + IUCN EOO Convex Hull Overlap for Manisa & Eskisehir

No API keys required. Outputs saved to data/gbif_obis/.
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
SESSION.headers.update({"User-Agent": "IUC-Cerrahpasa-Biodiversity-Aqueduct/1.0"})

ALL_SITES = {
    "Sakarya_Arifiye":     {"lat": 40.7145, "lon": 30.3805, "report_risk": "dusuk riskli"},
    "Corlu_Ergene":        {"lat": 41.2380, "lon": 27.6850, "report_risk": "cok riskli"},
    "Eskisehir_OSB":       {"lat": 39.7390, "lon": 30.6550, "report_risk": "cok riskli"},
    "Manisa_OSB":          {"lat": 38.6165, "lon": 27.3650, "report_risk": "cok riskli"},
    "Bursa_Nilufer":       {"lat": 40.2190, "lon": 28.8280, "report_risk": "orta riskli"},
    "Gebze_Kocaeli":       {"lat": 40.8220, "lon": 29.4310, "report_risk": "dusuk riskli"},
    "Kayseri_OSB":         {"lat": 38.7320, "lon": 35.3490, "report_risk": "orta riskli"},
    "Zonguldak_Muslu_PM6": {"lat": 41.5245, "lon": 31.9020, "report_risk": "upstream_MK"},
}

NEW_BIO_SITES = {
    "Manisa_OSB":    {"lat": 38.6165, "lon": 27.3650},
    "Eskisehir_OSB": {"lat": 39.7390, "lon": 30.6550},
}

RADII_KM = [15, 30, 50, 80]

MANISA_ESKISEHIR_LIT_ENDEMICS = [
    # Manisa / Spil Dagi / Gediz
    "Tulipa orphanidea",
    "Centaurea sipylea",
    "Sideritis sipylea",
    "Allium sipyleum",
    "Fritillaria bithynica",
    "Crocus chrysanthus",
    "Muscari muscarimi",
    "Origanum sipyleum",
    "Astragalus tmoleus",
    "Capoeta bergamae",
    "Squalius fellowesii",
    "Chondrostoma holmwoodii",
    # Eskisehir / Porsuk / Sakarya upper basin
    "Hypericum sechmenii",
    "Verbascum eskisehirensis",
    "Gypsophila osmangaziensis",
    "Klasea yunus-emreii",
    "Sideritis gulendamiae",
    "Convolvulus phrygius",
    "Centaurea nivea",
    "Onosma atila-ocakii",
    "Achillea ketenoglui",
    "Alyssum niveum",
    "Muscari sivrihisardaghlarensis",
    "Hesperis turkmendaghensis",
    "Squalius pursakensis",
    "Alburnus escherichii",
    "Capoeta baliki",
    "Cobitis simplicispina",
    "Oxynoemacheilus simavicus",
]


def api_get(url, params=None, retries=3, sleep_base=0.7):
    for attempt in range(retries):
        try:
            r = SESSION.get(url, params=params, timeout=30)
            if r.status_code == 200:
                return r.json()
            elif r.status_code == 429:
                time.sleep(2.5 * (attempt + 1))
        except Exception:
            time.sleep(sleep_base * (attempt + 1))
    return {}


# =========================================================
# PART 1: WRI AQUEDUCT 4.0 LIVE QUERY (ArcGIS / Carto)
# =========================================================
def discover_aqueduct_featureserver():
    """Search ArcGIS Online public catalog for WRI Aqueduct 4.0 Baseline Annual FeatureServer."""
    queries = [
        'title:"Aqueduct 4.0" AND type:"Feature Service"',
        'title:"Aqueduct" AND "baseline" AND "annual" AND type:"Feature Service"',
        'title:"Aqueduct Water Risk" AND type:"Feature Service"',
    ]
    for q in queries:
        res = api_get(
            "https://www.arcgis.com/sharing/rest/search",
            {"q": q, "num": 15, "f": "json"},
        )
        for item in res.get("results", []):
            url = item.get("url", "")
            title = (item.get("title") or "").lower()
            if "FeatureServer" in url and ("aqueduct" in title or "water" in title):
                # Test layer 0 fields
                meta = api_get(f"{url}/0", {"f": "json"})
                fnames = {f.get("name", "").lower() for f in meta.get("fields", [])}
                if "bws_raw" in fnames or "bws_score" in fnames or "bws_cat" in fnames:
                    print(f"  [Aqueduct Discovered] {item.get('title')} -> {url}/0")
                    return f"{url}/0", item.get("title")
    return None, None


def query_aqueduct_carto(lat, lon):
    """Fallback: query WRI Aqueduct table via WRI public Carto SQL API."""
    tables = [
        "y2019m07d11_aqueduct30_v01",
        "aqueduct_40_baseline_annual",
        "wri_aqueduct_4_baseline_annual",
    ]
    for tbl in tables:
        sql = (
            f"SELECT * FROM {tbl} "
            f"WHERE ST_Intersects(the_geom, ST_SetSRID(ST_MakePoint({lon}, {lat}), 4326)) LIMIT 1"
        )
        res = api_get("https://wri-rw.carto.com/api/v2/sql", {"q": sql})
        rows = res.get("rows", [])
        if rows:
            return rows[0], tbl
    return None, None


def run_aqueduct_all_sites():
    print("=== PART 1: Querying WRI Aqueduct 4.0 / 3.0 Multi-Indicator Water Risk for 8 Sites ===")
    fs_url, fs_title = discover_aqueduct_featureserver()
    rows = []

    key_fields = [
        "name_0", "name_1", "pfaf_id", "gid_1",
        "bws_raw", "bws_score", "bws_label",
        "bwd_raw", "bwd_score", "bwd_label",
        "iav_raw", "iav_score", "iav_label",
        "sev_raw", "sev_score", "sev_label",
        "gtd_raw", "gtd_score", "gtd_label",
        "rfr_raw", "rfr_score", "rfr_label",
        "cfr_raw", "cfr_score", "cfr_label",
        "drr_raw", "drr_score", "drr_label",
        "ucw_raw", "ucw_score", "ucw_label",
        "cep_raw", "cep_score", "cep_label",
        "udw_raw", "udw_score", "udw_label",
        "usa_raw", "usa_score", "usa_label",
        "rri_raw", "rri_score", "rri_label",
        "w_awr_def_tot_score", "w_awr_def_tot_label",
        "w_awr_def_qan_score", "w_awr_def_qan_label",
        "w_awr_def_qal_score", "w_awr_def_qal_label",
        "w_awr_def_rrr_score", "w_awr_def_rrr_label",
    ]

    for sname, scfg in ALL_SITES.items():
        lat, lon = scfg["lat"], scfg["lon"]
        attrs = None
        source_used = ""

        if fs_url:
            qres = api_get(
                f"{fs_url}/query",
                {
                    "geometry": f"{lon},{lat}",
                    "geometryType": "esriGeometryPoint",
                    "inSR": "4326",
                    "spatialRel": "esriSpatialRelIntersects",
                    "outFields": "*",
                    "returnGeometry": "false",
                    "f": "json",
                },
            )
            feats = qres.get("features", [])
            if feats:
                attrs = {k.lower(): v for k, v in feats[0].get("attributes", {}).items()}
                source_used = fs_title

        if not attrs:
            c_row, tbl = query_aqueduct_carto(lat, lon)
            if c_row:
                attrs = {k.lower(): v for k, v in c_row.items()}
                source_used = f"WRI Carto ({tbl})"

        if attrs:
            rec = {
                "site": sname,
                "lat": lat,
                "lon": lon,
                "company_report_label": scfg["report_risk"],
                "aqueduct_source": source_used,
            }
            for kf in key_fields:
                if kf in attrs:
                    rec[kf] = attrs[kf]
            rows.append(rec)
            print(
                f"  {sname:20s} | BWS: {rec.get('bws_label','?')} ({rec.get('bws_score','?')}) "
                f"| GTD: {rec.get('gtd_label','?')} | RFR: {rec.get('rfr_label','?')} "
                f"| UCW: {rec.get('ucw_label','?')} | CEP: {rec.get('cep_label','?')} "
                f"| OVERALL: {rec.get('w_awr_def_tot_label','?')}"
            )
        else:
            print(f"  {sname:20s} | No Aqueduct record returned.")

    df_aq = pd.DataFrame(rows)
    if not df_aq.empty:
        out_p = os.path.join(OUT_DIR, "aqueduct4_all_sites.csv")
        df_aq.to_csv(out_p, index=False, encoding="utf-8-sig")
        print(f"Saved WRI Aqueduct table ({len(df_aq)} sites) -> {out_p}")
    return df_aq


# =========================================================
# PART 2: GEOMETRY & BIODIVERSITY FOR MANISA & ESKISEHIR
# =========================================================
def make_circle_wkt(lat, lon, radius_km=50, n_points=24):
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


def ring_label(d):
    if d is None:
        return "N/A"
    if d <= 5.0:
        return "0-5 km (Core OSB)"
    elif d <= 15.0:
        return "5-15 km (Near Buffer)"
    elif d <= 30.0:
        return "15-30 km (Local Basin)"
    elif d <= 50.0:
        return "30-50 km (Sub-Region)"
    elif d <= 80.0:
        return "50-80 km (Extended Basin)"
    return ">80 km (Ecoregion)"


def project_to_km(lat, lon, ref_lat, ref_lon):
    return ((lon - ref_lon) * 111.32 * math.cos(math.radians(ref_lat)), (lat - ref_lat) * 111.32)


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull(points):
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in points))
    if len(pts) <= 2:
        return pts
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def polygon_area(hull):
    n = len(hull)
    if n < 3:
        return 0.0
    return abs(sum(hull[i][0] * hull[(i + 1) % n][1] - hull[(i + 1) % n][0] * hull[i][1] for i in range(n))) / 2.0


def point_in_convex_polygon(pt, hull):
    n = len(hull)
    if n < 3:
        return False
    return all(cross(hull[i], hull[(i + 1) % n], pt) >= -1e-9 for i in range(n))


def dist_point_to_segment(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx == 0 and dy == 0:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def dist_point_to_hull(pt, hull):
    if not hull:
        return None
    if len(hull) == 1:
        return math.hypot(pt[0] - hull[0][0], pt[1] - hull[0][1])
    if point_in_convex_polygon(pt, hull):
        return 0.0
    n = len(hull)
    return min(dist_point_to_segment(pt, hull[i], hull[(i + 1) % n]) for i in range(n))


def run_gbif_iucn_new_sites():
    print("\n=== PART 2: Fetching GBIF Overview & IUCN Threatened (CR/EN/VU/NT) for Manisa & Eskisehir ===")
    summaries = []
    iucn_rows = []
    for sname, cfg in NEW_BIO_SITES.items():
        lat, lon = cfg["lat"], cfg["lon"]
        wkt = make_circle_wkt(lat, lon, 50, 24)
        core_wkt = make_circle_wkt(lat, lon, 15, 20)

        ov = api_get(
            "https://api.gbif.org/v1/occurrence/search",
            {
                "geometry": wkt, "hasCoordinate": "true", "hasGeospatialIssue": "false",
                "occurrenceStatus": "PRESENT", "limit": 0,
                "facet": ["iucnRedListCategory", "basisOfRecord"], "facetLimit": 20,
            },
        )
        core_ov = api_get(
            "https://api.gbif.org/v1/occurrence/search",
            {
                "geometry": core_wkt, "hasCoordinate": "true", "hasGeospatialIssue": "false",
                "occurrenceStatus": "PRESENT", "limit": 0,
            },
        )
        facets = {f["field"]: {c["name"]: c["count"] for c in f["counts"]} for f in ov.get("facets", [])}
        print(f"  [{sname}] Total (50km): {ov.get('count',0):,} | Core (<=15km): {core_ov.get('count',0):,} | IUCN: {facets.get('IUCN_RED_LIST_CATEGORY',{})}")
        summaries.append({
            "region": sname, "lat": lat, "lon": lon,
            "total_50km": ov.get("count", 0), "core_15km": core_ov.get("count", 0),
            "iucn_counts": facets.get("IUCN_RED_LIST_CATEGORY", {}),
        })

        for cat in ["CR", "EN", "VU", "NT"]:
            offset = 0
            while offset < 1200:
                res = api_get(
                    "https://api.gbif.org/v1/occurrence/search",
                    {
                        "geometry": wkt, "hasCoordinate": "true", "hasGeospatialIssue": "false",
                        "occurrenceStatus": "PRESENT", "iucnRedListCategory": cat,
                        "limit": 300, "offset": offset,
                    },
                )
                results = res.get("results", [])
                if not results:
                    break
                for rec in results:
                    sp = rec.get("species")
                    rlat, rlon = rec.get("decimalLatitude"), rec.get("decimalLongitude")
                    if not sp or rlat is None or rlon is None:
                        continue
                    dist = haversine_km(lat, lon, rlat, rlon)
                    iucn_rows.append({
                        "region": sname, "iucn_category": cat, "species": sp,
                        "kingdom": rec.get("kingdom"), "class": rec.get("class"),
                        "family": rec.get("family"), "year": rec.get("year"),
                        "basisOfRecord": rec.get("basisOfRecord"),
                        "distance_km": round(dist, 2),
                    })
                offset += 300
                if res.get("endOfRecords", False):
                    break

    df_iucn = pd.DataFrame(iucn_rows)
    if not df_iucn.empty:
        agg = (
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
        agg["nearest_ring"] = agg["min_distance_km"].apply(ring_label)
        agg.to_csv(os.path.join(OUT_DIR, "manisa_eskisehir_iucn_summary.csv"), index=False, encoding="utf-8-sig")
        print(f"Saved Manisa/Eskisehir IUCN summary: {len(agg)} unique region-species pairs.")

    with open(os.path.join(OUT_DIR, "manisa_eskisehir_summary.json"), "w", encoding="utf-8") as fp:
        json.dump(summaries, fp, indent=2, ensure_ascii=False)


def run_inat_and_eoo_new_sites():
    print("\n=== PART 3: iNaturalist (15/30/50/80 km) + IUCN EOO Overlap for Manisa & Eskisehir ===")
    inat_endemics = {}
    inv_rows = []

    for sname, cfg in NEW_BIO_SITES.items():
        lat, lon = cfg["lat"], cfg["lon"]
        inv_seen = {}
        print(f"\n  [{sname}] ({lat}, {lon})")
        for rad in RADII_KM:
            time.sleep(0.55)
            e_res = api_get(
                "https://api.inaturalist.org/v1/observations/species_counts",
                {"lat": lat, "lng": lon, "radius": rad, "endemic": "true", "verifiable": "true", "per_page": 200},
            ).get("results", [])
            for item in e_res:
                tx = item.get("taxon", {})
                sp_name = tx.get("name")
                if sp_name and tx.get("rank") in ("species", "subspecies"):
                    binomial = " ".join(sp_name.split()[:2])
                    inat_endemics[binomial] = True

            time.sleep(0.55)
            i_res = api_get(
                "https://api.inaturalist.org/v1/observations/species_counts",
                {"lat": lat, "lng": lon, "radius": rad, "introduced": "true", "verifiable": "true", "per_page": 200},
            ).get("results", [])
            for item in i_res:
                tx = item.get("taxon", {})
                sp_name = tx.get("name")
                if not sp_name:
                    continue
                if sp_name not in inv_seen:
                    inv_seen[sp_name] = {
                        "region": sname, "species": sp_name,
                        "iconic_group": tx.get("iconic_taxon_name", ""),
                        "common_name": tx.get("preferred_common_name", ""),
                        "min_radius_detected_km": rad,
                        "count_15km": 0, "count_30km": 0, "count_50km": 0, "count_80km": 0,
                    }
                inv_seen[sp_name][f"count_{rad}km"] = item.get("count", 0)
            print(f"    Radius {rad:2d} km -> iNat Endemics: {len(e_res):3d} | Introduced/Invasives: {len(i_res):3d}")
        inv_rows.extend(inv_seen.values())

    df_inv = pd.DataFrame(inv_rows)
    if not df_inv.empty:
        df_inv = df_inv.sort_values(["region", "min_radius_detected_km", "count_50km"], ascending=[True, True, False])
        df_inv.to_csv(os.path.join(OUT_DIR, "manisa_eskisehir_inat_invasives.csv"), index=False, encoding="utf-8-sig")
        print(f"Saved Manisa/Eskisehir invasives: {len(df_inv)} rows.")

    cands = sorted(set(MANISA_ESKISEHIR_LIT_ENDEMICS) | set(inat_endemics.keys()))
    print(f"\n  Evaluating IUCN EOO Convex Hull for {len(cands)} endemic candidates...")

    def _eval_one(sp_name):
        match = api_get("https://api.gbif.org/v1/species/match", {"name": sp_name})
        sp_key = match.get("speciesKey") or match.get("usageKey")
        if not sp_key or match.get("matchType") == "NONE":
            return []
        canon = match.get("species") or match.get("canonicalName") or sp_name
        w_cnt = api_get("https://api.gbif.org/v1/occurrence/search", {"taxonKey": sp_key, "hasCoordinate": "true", "limit": 0}).get("count", 0)
        tr_cnt = api_get("https://api.gbif.org/v1/occurrence/search", {"taxonKey": sp_key, "country": "TR", "hasCoordinate": "true", "limit": 0}).get("count", 0)
        if tr_cnt == 0:
            return []
        tr_share = (tr_cnt / w_cnt * 100.0) if w_cnt > 0 else 0.0
        if tr_share < 80.0 and sp_name not in MANISA_ESKISEHIR_LIT_ENDEMICS:
            return []

        iucn_cat = api_get(f"https://api.gbif.org/v1/species/{sp_key}/iucnRedListCategory").get("category", "NOT_EVALUATED")
        pts = []
        for offset in [0, 300]:
            occ = api_get(
                "https://api.gbif.org/v1/occurrence/search",
                {
                    "taxonKey": sp_key, "hasCoordinate": "true", "hasGeospatialIssue": "false",
                    "occurrenceStatus": "PRESENT", "decimalLatitude": "35.5,43.0", "decimalLongitude": "25.5,45.0",
                    "limit": 300, "offset": offset,
                },
            )
            results = occ.get("results", [])
            for rec in results:
                la, lo = rec.get("decimalLatitude"), rec.get("decimalLongitude")
                if la is not None and lo is not None:
                    pts.append((float(la), float(lo)))
            if occ.get("endOfRecords", True) or len(results) < 300:
                break
        if not pts:
            return []

        hull_tr = convex_hull([project_to_km(la, lo, 39.5, 32.0) for la, lo in pts])
        eoo_area = round(polygon_area(hull_tr), 1)
        out = []
        for sname, cfg in NEW_BIO_SITES.items():
            flat, flon = cfg["lat"], cfg["lon"]
            hull_f = convex_hull([project_to_km(la, lo, flat, flon) for la, lo in pts])
            inside = point_in_convex_polygon((0.0, 0.0), hull_f) if len(hull_f) >= 3 else False
            dist_eoo = dist_point_to_hull((0.0, 0.0), hull_f)
            dists = [haversine_km(flat, flon, la, lo) for la, lo in pts]
            min_d = min(dists)
            if (inside and min_d <= 80.0) or min_d <= 80.0:
                out.append({
                    "factory": sname, "species": canon, "kingdom": match.get("kingdom", ""),
                    "class": match.get("class", ""), "family": match.get("family", ""),
                    "iucn_category": iucn_cat, "turkey_share_pct": round(tr_share, 1),
                    "turkey_records": tr_cnt, "world_records": w_cnt, "eoo_area_km2": eoo_area,
                    "factory_inside_EOO": inside,
                    "dist_to_eoo_boundary_km": round(dist_eoo, 2) if dist_eoo is not None else None,
                    "nearest_record_km": round(min_d, 2), "nearest_ring": ring_label(min_d),
                    "records_15km": sum(1 for d in dists if d <= 15.0),
                    "records_30km": sum(1 for d in dists if d <= 30.0),
                    "records_50km": sum(1 for d in dists if d <= 50.0),
                    "records_80km": sum(1 for d in dists if d <= 80.0),
                })
        return out

    all_rows = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for f in as_completed([ex.submit(_eval_one, sp) for sp in cands]):
            all_rows.extend(f.result())

    df_eoo = pd.DataFrame(all_rows)
    if not df_eoo.empty:
        df_eoo = (
            df_eoo.sort_values(["factory", "factory_inside_EOO", "nearest_record_km"], ascending=[True, False, True])
            .drop_duplicates(subset=["factory", "species"], keep="first")
        )
        df_eoo.to_csv(os.path.join(OUT_DIR, "manisa_eskisehir_endemic_eoo.csv"), index=False, encoding="utf-8-sig")
        for sname in NEW_BIO_SITES:
            sub = df_eoo[df_eoo["factory"] == sname]
            strict = sub[sub["turkey_share_pct"] >= 80.0]
            inside = strict[strict["factory_inside_EOO"] == True]
            print(f"  {sname}: Strict TR Endemics within 80km = {len(strict)} | Factory INSIDE EOO = {len(inside)}")


def main():
    run_aqueduct_all_sites()
    run_gbif_iucn_new_sites()
    run_inat_and_eoo_new_sites()
    print("\nALL DONE!")


if __name__ == "__main__":
    main()
