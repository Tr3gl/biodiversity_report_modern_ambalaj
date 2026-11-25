"""
Script 02: Multi-Radius Endemic & Invasive Species Extractor + IUCN EOO Range Overlap Engine
Sources: iNaturalist Public API v1 (endemic=true, introduced=true) + GBIF REST API v1 (No API keys needed)

Methodology:
1. Queries iNaturalist API across 4 concentric radii (15 km, 30 km, 50 km, 80 km) around:
   - Sakarya / Arifiye (Modern Ambalaj 2024 Flagship: 40.7145 N, 30.3805 E)
   - Corlu / Ulas (Modern Ambalaj 1997 + Modern Karton, Ergene 2 OSB: 41.2380 N, 27.6850 E)
   - Zonguldak / Muslu PM6 (Modern Karton Upstream Recycled Paper Node: 41.5245 N, 31.9020 E)
2. Collects BOTH:
   - iNaturalist-flagged Endemic taxa (endemic=true) & Introduced/Invasive taxa (introduced=true)
   - Rare-tail GBIF Herbarium/Museum specimens + Freshwater Fish/Amphibians + Literature Endemic Checklist
3. For every confirmed Turkish/Regional Endemic (TR/World ratio >= 80% OR iNaturalist endemic=true):
   - Downloads all georeferenced coordinates across Turkey/World from GBIF
   - Projects coordinates to local Metric Equidistant Plane (km) centered on each factory
   - Computes the exact IUCN Criterion B1 Extent of Occurrence (EOO) Convex Hull (Andrew's Monotone Chain)
   - Mathematically tests whether the factory sits INSIDE the endemic species' range (factory_inside_EOO = True/False),
     distance to the EOO boundary (km), EOO area (km^2), and nearest confirmed record distance (km).

Outputs saved to data/gbif_obis/:
- endemic_eoo_overlap_analysis.csv (All confirmed endemics + EOO overlap per factory)
- inat_invasives_by_radius.csv (All iNaturalist introduced/invasive species across 15/30/50/80 km)
- endemic_eoo_polygons.json (Polygon vertices for later plotting in maps!)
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
SESSION.headers.update({"User-Agent": "IUC-Cerrahpasa-Biodiversity-EOO/1.0"})

FACTORIES = {
    "Sakarya_Arifiye": {"lat": 40.7145, "lon": 30.3805},
    "Corlu_Ergene": {"lat": 41.2380, "lon": 27.6850},
    "Zonguldak_Muslu_PM6": {"lat": 41.5245, "lon": 31.9020},
}

RADII_KM = [15, 30, 50, 80]

# Curated literature checklist of known Sakarya / NW Anatolia / Thrace / W. Black Sea endemics
# (ensures iconic freshwater fish, amphibians, and rare plants are never missed by pagination)
LITERATURE_ENDEMICS = [
    # Freshwater Fish & Jawless Vertebrates (Sakarya / NW Anatolia / Black Sea drainages)
    "Alburnus escherichii",
    "Squalius pursakensis",
    "Capoeta baliki",
    "Cobitis simplicispina",
    "Oxynoemacheilus simavicus",
    "Oxynoemacheilus banarescui",
    "Lampetra lanceolata",
    "Salmo abanticus",
    "Barbus escherichii",
    "Seminemacheilus lendlii",
    # Amphibians & Reptiles (NW Anatolia / Sakarya / Kocaeli / Bolu)
    "Lissotriton kosswigi",
    "Darevskia bithynica",
    "Anatololacerta anatolica",
    # Rare / Iconic Flora of Sakarya, Sapanca, Thrace (Ergene/Tekirdag), and Zonguldak
    "Lophiolepis baytopae",
    "Cirsium baytopae",
    "Crocus abantensis",
    "Crocus pestalozzae",
    "Crocus olivieri",
    "Centaurea kilaea",
    "Centaurea hermannii",
    "Silene sangaria",
    "Verbascum degenii",
    "Dianthus ingoldbyi",
    "Abies nordmanniana",
    "Symphytum pseudobulbosum",
    "Lathyrus undulatus",
    "Asperula littoralis",
    "Isatis arenaria",
    "Erysimum sorgerae",
    "Peucedanum obtusifolium",
    "Trifolium pachycalyx",
]


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * R * math.asin(min(1.0, math.sqrt(a)))


def ring_label(d):
    if d is None:
        return "No nearby record"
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


# ---------------------------------------------------------
# Pure-Python Metric Projection + Convex Hull (IUCN EOO)
# ---------------------------------------------------------
def project_to_km(lat, lon, ref_lat, ref_lon):
    """Local equidistant metric projection (x_km, y_km) centered at (ref_lat, ref_lon)."""
    y = (lat - ref_lat) * 111.32
    x = (lon - ref_lon) * 111.32 * math.cos(math.radians(ref_lat))
    return (x, y)


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull(points):
    """Andrew's Monotone Chain algorithm — returns CCW convex hull vertices."""
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in points))
    if len(pts) <= 2:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def polygon_area(hull):
    """Shoelace formula for polygon area in km^2."""
    n = len(hull)
    if n < 3:
        return 0.0
    area = 0.0
    for i in range(n):
        j = (i + 1) % n
        area += hull[i][0] * hull[j][1] - hull[j][0] * hull[i][1]
    return abs(area) / 2.0


def point_in_convex_polygon(pt, hull):
    """Checks if point pt=(x,y) is inside or on the boundary of CCW convex polygon hull."""
    n = len(hull)
    if n < 3:
        return False
    for i in range(n):
        a = hull[i]
        b = hull[(i + 1) % n]
        if cross(a, b, pt) < -1e-9:
            return False
    return True


def dist_point_to_segment(p, a, b):
    px, py = p
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    proj_x = ax + t * dx
    proj_y = ay + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def dist_point_to_hull(pt, hull):
    if not hull:
        return None
    if len(hull) == 1:
        return math.hypot(pt[0] - hull[0][0], pt[1] - hull[0][1])
    if point_in_convex_polygon(pt, hull):
        return 0.0
    n = len(hull)
    return min(dist_point_to_segment(pt, hull[i], hull[(i + 1) % n]) for i in range(n))


# ---------------------------------------------------------
# API Helpers
# ---------------------------------------------------------
def api_get(url, params=None, retries=3, sleep_base=0.8):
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


def fetch_inat_radius_lists():
    """Fetch iNaturalist endemic=true and introduced=true species across 15, 30, 50, 80 km."""
    print("=== Step 1: Querying iNaturalist API (endemic=true & introduced=true) across 15/30/50/80 km ===")
    inat_endemic_names = {}   # species -> dict of metadata
    inat_invasive_rows = []

    for fname, coords in FACTORIES.items():
        lat, lon = coords["lat"], coords["lon"]
        print(f"\n  [{fname}] ({lat}, {lon})")
        # Track earliest radius each invasive species appears in
        inv_seen = {}

        for rad in RADII_KM:
            # 1) Endemic query
            time.sleep(0.55)
            e_data = api_get(
                "https://api.inaturalist.org/v1/observations/species_counts",
                {
                    "lat": lat,
                    "lng": lon,
                    "radius": rad,
                    "endemic": "true",
                    "verifiable": "true",
                    "per_page": 200,
                },
            )
            e_res = e_data.get("results", [])
            for item in e_res:
                tx = item.get("taxon", {})
                sp_name = tx.get("name")
                if not sp_name or tx.get("rank") not in ("species", "subspecies"):
                    continue
                # Normalize subspecies to binomial for GBIF matching if needed
                parts = sp_name.split()
                binomial = " ".join(parts[:2]) if len(parts) >= 2 else sp_name
                if binomial not in inat_endemic_names:
                    inat_endemic_names[binomial] = {
                        "inat_flagged_endemic": True,
                        "inat_iconic_taxon": tx.get("iconic_taxon_name"),
                        "inat_common_name": tx.get("preferred_common_name", ""),
                        "inat_obs_regions": {},
                    }
                inat_endemic_names[binomial]["inat_obs_regions"][f"{fname}_{rad}km"] = item.get("count", 0)

            # 2) Introduced / Invasive query
            time.sleep(0.55)
            i_data = api_get(
                "https://api.inaturalist.org/v1/observations/species_counts",
                {
                    "lat": lat,
                    "lng": lon,
                    "radius": rad,
                    "introduced": "true",
                    "verifiable": "true",
                    "per_page": 200,
                },
            )
            i_res = i_data.get("results", [])
            for item in i_res:
                tx = item.get("taxon", {})
                sp_name = tx.get("name")
                if not sp_name:
                    continue
                cnt = item.get("count", 0)
                if sp_name not in inv_seen:
                    inv_seen[sp_name] = {
                        "region": fname,
                        "species": sp_name,
                        "iconic_group": tx.get("iconic_taxon_name", ""),
                        "common_name": tx.get("preferred_common_name", ""),
                        "min_radius_detected_km": rad,
                        "count_15km": 0,
                        "count_30km": 0,
                        "count_50km": 0,
                        "count_80km": 0,
                    }
                inv_seen[sp_name][f"count_{rad}km"] = cnt

            print(f"    Radius {rad:2d} km -> iNat Endemic taxa: {len(e_res):3d} | Introduced/Invasive taxa: {len(i_res):3d}")

        inat_invasive_rows.extend(inv_seen.values())

    return inat_endemic_names, pd.DataFrame(inat_invasive_rows)


def evaluate_endemic_eoo(sp_name, inat_meta=None):
    """
    For a candidate endemic species:
    1. Resolve taxonKey & IUCN category via GBIF.
    2. Compute Turkey/World record share to verify true endemism.
    3. Download ALL coordinates across Turkey (up to 600 points) to construct exact IUCN EOO Convex Hull.
    4. Test overlap (factory_inside_EOO, dist_to_eoo_boundary_km, nearest_record_km) for ALL 3 factories!
    """
    match = api_get("https://api.gbif.org/v1/species/match", {"name": sp_name})
    sp_key = match.get("speciesKey") or match.get("usageKey")
    if not sp_key or match.get("matchType") == "NONE":
        return None, None

    canon_name = match.get("species") or match.get("canonicalName") or sp_name
    kingdom = match.get("kingdom", "")
    cls = match.get("class", "")
    family = match.get("family", "")

    # World vs Turkey counts
    w_res = api_get("https://api.gbif.org/v1/occurrence/search", {"taxonKey": sp_key, "hasCoordinate": "true", "limit": 0})
    w_cnt = w_res.get("count", 0)
    tr_res = api_get("https://api.gbif.org/v1/occurrence/search", {"taxonKey": sp_key, "country": "TR", "hasCoordinate": "true", "limit": 0})
    tr_cnt = tr_res.get("count", 0)

    if tr_cnt == 0:
        return None, None

    tr_share = (tr_cnt / w_cnt * 100.0) if w_cnt > 0 else 0.0
    is_inat_endemic = bool(inat_meta and inat_meta.get("inat_flagged_endemic"))
    is_lit_endemic = sp_name in LITERATURE_ENDEMICS

    # Filter out clearly widespread cosmopolitan species unless specifically in our literature verification set
    if tr_share < 75.0 and not is_inat_endemic and not is_lit_endemic:
        return None, None

    # Get IUCN status
    iucn_data = api_get(f"https://api.gbif.org/v1/species/{sp_key}/iucnRedListCategory")
    iucn_cat = iucn_data.get("category", "NOT_EVALUATED")

    # Fetch coordinates across Turkey (and neighbors for transboundary EOO accuracy, up to 600 points)
    pts_latlon = []
    for offset in [0, 300]:
        occ = api_get(
            "https://api.gbif.org/v1/occurrence/search",
            {
                "taxonKey": sp_key,
                "hasCoordinate": "true",
                "hasGeospatialIssue": "false",
                "occurrenceStatus": "PRESENT",
                "decimalLatitude": "35.5,43.0",
                "decimalLongitude": "25.5,45.0",
                "limit": 300,
                "offset": offset,
            },
        )
        results = occ.get("results", [])
        for rec in results:
            la, lo = rec.get("decimalLatitude"), rec.get("decimalLongitude")
            if la is not None and lo is not None:
                pts_latlon.append((float(la), float(lo)))
        if occ.get("endOfRecords", True) or len(results) < 300:
            break

    if not pts_latlon:
        return None, None

    # Compute overall EOO area in km^2 centered on Turkey centroid (39.5, 32.0)
    proj_tr = [project_to_km(la, lo, 39.5, 32.0) for la, lo in pts_latlon]
    hull_tr = convex_hull(proj_tr)
    eoo_area = round(polygon_area(hull_tr), 1)

    # Map hull vertices back to lat/lon for map visualization
    hull_latlon = []
    if len(pts_latlon) >= 3:
        # Compute convex hull directly in (lon, lat) for GeoJSON/map plotting
        hull_ll = convex_hull([(lo, la) for la, lo in pts_latlon])
        hull_latlon = [[round(la, 5), round(lo, 5)] for lo, la in hull_ll]

    # Classify endemism level
    if tr_share >= 95.0:
        end_class = "Strict Turkish Endemic (>=95% TR)"
    elif tr_share >= 80.0:
        end_class = "Anatolian/Turkish Endemic (80-95% TR)"
    elif is_inat_endemic:
        end_class = "Regional/iNat-Flagged Endemic (<80% TR)"
    else:
        end_class = "Regional Sub-Endemic / Euxine-Balkan"

    # Evaluate overlap for EACH of the 3 factories
    rows = []
    for fname, fcoords in FACTORIES.items():
        flat, flon = fcoords["lat"], fcoords["lon"]
        proj_f = [project_to_km(la, lo, flat, flon) for la, lo in pts_latlon]
        hull_f = convex_hull(proj_f)

        inside_eoo = point_in_convex_polygon((0.0, 0.0), hull_f) if len(hull_f) >= 3 else False
        dist_eoo = dist_point_to_hull((0.0, 0.0), hull_f)
        dists_pts = [haversine_km(flat, flon, la, lo) for la, lo in pts_latlon]
        min_d = min(dists_pts)
        n_15 = sum(1 for d in dists_pts if d <= 15.0)
        n_30 = sum(1 for d in dists_pts if d <= 30.0)
        n_50 = sum(1 for d in dists_pts if d <= 50.0)
        n_80 = sum(1 for d in dists_pts if d <= 80.0)

        # Keep row if factory is INSIDE EOO OR nearest record is within 80 km OR distance to EOO <= 30 km
        if inside_eoo or min_d <= 80.0 or (dist_eoo is not None and dist_eoo <= 30.0):
            rows.append(
                {
                    "factory": fname,
                    "species": canon_name,
                    "kingdom": kingdom,
                    "class": cls,
                    "family": family,
                    "iucn_category": iucn_cat,
                    "endemism_class": end_class,
                    "turkey_share_pct": round(tr_share, 1),
                    "turkey_records": tr_cnt,
                    "world_records": w_cnt,
                    "eoo_area_km2": eoo_area,
                    "factory_inside_EOO": inside_eoo,
                    "dist_to_eoo_boundary_km": round(dist_eoo, 2) if dist_eoo is not None else None,
                    "nearest_record_km": round(min_d, 2),
                    "nearest_ring": ring_label(min_d),
                    "records_15km": n_15,
                    "records_30km": n_30,
                    "records_50km": n_50,
                    "records_80km": n_80,
                    "source_flag": ("iNat+GBIF" if is_inat_endemic else "Literature+GBIF"),
                }
            )

    poly_obj = None
    if rows and hull_latlon:
        poly_obj = {
            "species": canon_name,
            "endemism_class": end_class,
            "iucn_category": iucn_cat,
            "eoo_area_km2": eoo_area,
            "hull_latlon": hull_latlon,
        }
    return rows, poly_obj


def main():
    # Step 1: Query iNaturalist across 15, 30, 50, 80 km
    inat_endemics, df_inat_inv = fetch_inat_radius_lists()

    if not df_inat_inv.empty:
        df_inat_inv = df_inat_inv.sort_values(
            ["region", "min_radius_detected_km", "count_50km"], ascending=[True, True, False]
        )
        inv_path = os.path.join(OUT_DIR, "inat_invasives_by_radius.csv")
        df_inat_inv.to_csv(inv_path, index=False, encoding="utf-8-sig")
        print(f"\nSaved iNaturalist Introduced/Invasive table: {len(df_inat_inv)} rows -> {inv_path}")

    # Step 2: Combine candidate endemic list (iNat endemic=true + Literature checklist)
    candidate_set = set(LITERATURE_ENDEMICS) | set(inat_endemics.keys())
    print(f"\n=== Step 2: Computing IUCN EOO Convex Hull & Factory Overlap for {len(candidate_set)} candidate endemics ===")

    all_eoo_rows = []
    all_polygons = {}

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {
            ex.submit(evaluate_endemic_eoo, sp, inat_endemics.get(sp)): sp
            for sp in sorted(candidate_set)
        }
        for f in as_completed(futs):
            rows, poly = f.result()
            if rows:
                all_eoo_rows.extend(rows)
            if poly:
                all_polygons[poly["species"]] = poly

    df_eoo = pd.DataFrame(all_eoo_rows)
    if not df_eoo.empty:
        # Deduplicate in case synonyms resolved to same canonical species
        df_eoo = (
            df_eoo.sort_values(["factory", "factory_inside_EOO", "nearest_record_km"], ascending=[True, False, True])
            .drop_duplicates(subset=["factory", "species"], keep="first")
        )
        eoo_path = os.path.join(OUT_DIR, "endemic_eoo_overlap_analysis.csv")
        df_eoo.to_csv(eoo_path, index=False, encoding="utf-8-sig")
        print(f"\nSaved Endemic EOO Overlap Analysis: {len(df_eoo)} factory-species pairs -> {eoo_path}")

        poly_path = os.path.join(OUT_DIR, "endemic_eoo_polygons.json")
        with open(poly_path, "w", encoding="utf-8") as fp:
            json.dump(list(all_polygons.values()), fp, indent=2, ensure_ascii=False)
        print(f"Saved {len(all_polygons)} EOO convex hull polygons -> {poly_path}")

        # Print quick summary per factory
        print("\n=== SUMMARY: ENDEMICS WHOSE RANGE (EOO) DIRECTLY OVERLAPS EACH FACTORY ===")
        for fname in FACTORIES:
            sub = df_eoo[df_eoo["factory"] == fname]
            inside = sub[sub["factory_inside_EOO"] == True]
            strict = sub[sub["turkey_share_pct"] >= 80.0]
            strict_inside = inside[inside["turkey_share_pct"] >= 80.0]
            print(
                f"  {fname}: Total within 80km/EOO={len(sub)} | Inside EOO={len(inside)} "
                f"| Strict TR Endemics (>=80% TR)={len(strict)} (Inside EOO={len(strict_inside)})"
            )
    else:
        print("No endemic EOO rows returned.")

    print("\nDONE!")


if __name__ == "__main__":
    main()
