"""
Script 05: Pixel-Aligned Multi-Temporal Satellite Analysis (Sentinel-2 L2A + Landsat 8/9 C2 L2)
for Modern Ambalaj Sakarya (Arifiye) and Corlu (Ergene 2 OSB).

Key engineering features:
  1. Uses Microsoft Planetary Computer STAC API (FREE, NO API KEY) + COG window streaming.
  2. Reprojects ALL Sentinel-2A/2B/2C bands AND Landsat 8/9 thermal bands (lwir11 -> LST C)
     onto ONE exact 10 m UTM master grid per site -> 100% pixel-for-pixel alignment across
     years, sensors, and masks!
  3. Automatically fixes ESA Sentinel-2 Processing Baseline >= 4.00 (+1000 DN offset after Jan 2022).
  4. Builds clean, artifact-free masks:
       - plant_mask: Strictly inside Modern Ambalaj parcel (NDVI sealing + Landsat LST/SUHI/UTFVI;
         explicitly avoids bogus NDMI on white PVC/TPO roofing membranes!).
       - water_mask: Strictly inside receiving river corridor (MNDWI/SCL water pixels -> NDTI turbidity,
         water LST C, chlorophyll proxy).
       - control_mask: Strictly natural vegetation / riparian forest (SCL=4 & NDVI>0.40 -> real NDMI
         moisture trend + LST natural baseline for SUHI calculation).
  5. Exports:
       - Georeferenced GeoTIFFs (.tif) ready for QGIS inspection
       - Sanity-check RGB + Mask overlay PNGs (<site>_masks_check.png)
       - Master quantitative table: data/satellite/satellite_zonal_metrics.csv

Install dependencies (once):
    pip install pystac-client planetary-computer rasterio

Run:
    python scripts/05_satellite_analysis_sakarya_corlu.py
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pystac_client
import planetary_computer
import rasterio
from rasterio.crs import CRS
from rasterio.transform import from_bounds
from rasterio.warp import transform_bounds, reproject, Resampling

warnings.filterwarnings("ignore")

OUT_ROOT = os.path.join("data", "satellite")
os.makedirs(OUT_ROOT, exist_ok=True)

# ---------------------------------------------------------------------------
# SITE DEFINITIONS (Exact verified WGS84 coordinates + UTM zones)
# Format of boxes: [min_lon, min_lat, max_lon, max_lat]
# ---------------------------------------------------------------------------
SITES = {
    "Sakarya_Arifiye": {
        "utm_epsg": "EPSG:32636",
        # Master canvas covering Modern Ambalaj (40.7255, 30.4029), Sakarya River (~760 m E),
        # and Hanlikoy Dogal Sit Alani (~1.7 km S)
        "canvas_bbox": [30.3850, 40.7050, 30.4250, 40.7380],
        # Zone 1: Strictly Modern Ambalaj Sakarya parcel (L-shaped 64,000 m2 roof + yard)
        "plant_bbox":  [30.4010, 40.7240, 30.4048, 40.7278],
        # Zone 2: Sakarya River corridor just east of Sakarya 1. OSB (water mask applied inside!)
        "water_corridor_bbox": [30.4085, 40.7100, 30.4220, 40.7340],
        # Zone 3: Hanlikoy Dogal Sit / riparian natural vegetation control (south of OSB)
        "control_corridor_bbox": [30.3900, 40.7065, 30.4180, 40.7165],
        "windows": [
            ("2020_summer", "2020-07-15/2020-08-31"),  # 2 yrs pre-construction
            ("2021_summer", "2021-07-15/2021-08-31"),  # 1 yr pre-construction
            ("2023_summer", "2023-07-15/2023-08-31"),  # Construction / commissioning
            ("2024_summer", "2024-07-15/2024-08-31"),  # Post-construction (bare roof)
            ("2025_summer", "2025-07-15/2025-08-31"),  # Full operation
            ("2021_spring", "2021-03-15/2021-04-30"),  # Wet spring baseline
            ("2025_spring", "2025-03-15/2025-04-30"),  # Wet spring post-construction
        ],
    },
    "Corlu_Ergene": {
        "utm_epsg": "EPSG:32635",
        # Master canvas covering Modern Ambalaj + Modern Karton (41.2404, 27.6924),
        # Ergene River Station 1 Ulas (41.2433, 27.6942) -> Station 2 Esenler (41.2287, 27.6427)
        "canvas_bbox": [27.6320, 41.2180, 27.7100, 41.2550],
        # Zone 1: Strictly Modern Ambalaj + Modern Karton Ergene 2 OSB campus
        "plant_bbox":  [27.6845, 41.2360, 27.6975, 41.2430],
        # Zone 2a & 2b: Ergene River reach near Ulas (upstream) and Esenler (downstream)
        "water_corridor_bbox": [27.6350, 41.2240, 27.7020, 41.2460],
        "ulas_water_bbox":     [27.6900, 41.2405, 27.7020, 41.2465],
        "esenler_water_bbox":  [27.6350, 41.2250, 27.6520, 41.2330],
        # Zone 3: Natural riparian / vegetated control away from concrete campus
        "control_corridor_bbox": [27.6450, 41.2440, 27.6800, 41.2535],
        "windows": [
            ("2019_summer", "2019-07-15/2019-08-31"),
            ("2021_summer", "2021-07-15/2021-08-31"),
            ("2023_summer", "2023-07-15/2023-08-31"),
            ("2024_summer", "2024-07-15/2024-08-31"),
            ("2025_summer", "2025-07-15/2025-08-31"),
            ("2024_apr_ergene", "2024-04-01/2024-05-05"),  # Synced with ergene.pdf Spring 2024
            ("2024_nov_ergene", "2024-11-01/2024-12-05"),  # Synced with ergene.pdf Autumn 2024
        ],
    },
}


# ---------------------------------------------------------------------------
# GRID & REPROJECTION HELPERS
# ---------------------------------------------------------------------------
def build_master_grid(canvas_bbox_wgs84, utm_epsg, res=10.0):
    """Creates ONE fixed 10 m UTM raster grid so every sensor/date/mask aligns pixel-for-pixel."""
    dst_crs = CRS.from_string(utm_epsg)
    minx, miny, maxx, maxy = transform_bounds("EPSG:4326", dst_crs, *canvas_bbox_wgs84)
    width = int(np.ceil((maxx - minx) / res))
    height = int(np.ceil((maxy - miny) / res))
    transform = from_bounds(minx, miny, minx + width * res, miny + height * res, width, height)
    profile = {
        "driver": "GTiff",
        "crs": dst_crs,
        "transform": transform,
        "width": width,
        "height": height,
        "count": 1,
        "dtype": "float32",
        "nodata": np.nan,
        "compress": "deflate",
    }
    return profile


def bbox_to_mask(bbox_wgs84, master_profile):
    """Converts a WGS84 bounding box [min_lon, min_lat, max_lon, max_lat] to a boolean mask on the master grid."""
    minx, miny, maxx, maxy = transform_bounds("EPSG:4326", master_profile["crs"], *bbox_wgs84)
    h, w = master_profile["height"], master_profile["width"]
    t = master_profile["transform"]
    cols = np.arange(w)
    rows = np.arange(h)
    xs = t.c + (cols + 0.5) * t.a
    ys = t.f + (rows + 0.5) * t.e
    x_mask = (xs >= minx) & (xs <= maxx)
    y_mask = (ys >= miny) & (ys <= maxy)
    return np.outer(y_mask, x_mask)


def read_reprojected_band(href, master_profile, resampling=Resampling.bilinear, dst_dtype=np.float32):
    """Streams ONLY the needed window from a COG and reprojects directly onto the master 10 m grid."""
    dst = np.full((master_profile["height"], master_profile["width"]), np.nan if dst_dtype == np.float32 else 0, dtype=dst_dtype)
    with rasterio.open(href) as src:
        reproject(
            source=rasterio.band(src, 1),
            destination=dst,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=master_profile["transform"],
            dst_crs=master_profile["crs"],
            resampling=resampling,
        )
    return dst


def save_tif(path, arr, master_profile):
    prof = master_profile.copy()
    prof.update(dtype="float32", count=1, nodata=np.nan)
    with rasterio.open(path, "w", **prof) as dst:
        dst.write(arr.astype("float32"), 1)


# ---------------------------------------------------------------------------
# SENTINEL-2 L2A COMPOSITE (2A + 2B + 2C MEDIAN, BASELINE >= 4.00 CORRECTED)
# ---------------------------------------------------------------------------
def fetch_sentinel2_composite(catalog, canvas_bbox, date_range, master_profile, max_scenes=6):
    search = catalog.search(
        collections=["sentinel-2-l2a"],
        bbox=canvas_bbox,
        datetime=date_range,
        query={"eo:cloud_cover": {"lt": 15}},
    )
    items = sorted(search.items(), key=lambda x: x.properties.get("eo:cloud_cover", 100))[:max_scenes]
    if not items:
        return None

    stacks = {b: [] for b in ["B02", "B03", "B04", "B08", "B8A", "B11"]}
    scl_water_votes = np.zeros((master_profile["height"], master_profile["width"]), dtype=np.float32)
    scl_veg_votes   = np.zeros((master_profile["height"], master_profile["width"]), dtype=np.float32)
    valid_scene_count = 0
    used_dates = []

    for item in items:
        pb = float(item.properties.get("s2:processing_baseline", "0.0"))
        # CRITICAL: ESA Baseline >= 4.00 (post Jan 25, 2022) adds +1000 DN offset!
        offset = -1000.0 if pb >= 4.0 else 0.0

        scl = read_reprojected_band(item.assets["SCL"].href, master_profile, Resampling.nearest, np.uint8)
        # Mask out nodata(0), defective(1), cloud shadows(3), clouds(8,9,10)
        bad = np.isin(scl, [0, 1, 3, 8, 9, 10])
        local_clear_pct = (~bad).mean() * 100.0
        if local_clear_pct < 60.0:
            continue

        valid_scene_count += 1
        used_dates.append(str(item.datetime.date()))
        scl_water_votes += (scl == 6).astype(np.float32)
        scl_veg_votes   += (scl == 4).astype(np.float32)

        for b in stacks:
            raw = read_reprojected_band(item.assets[b].href, master_profile, Resampling.bilinear, np.float32)
            sr = (raw + offset) / 10000.0
            sr[bad | (raw <= 0)] = np.nan
            sr = np.clip(sr, 0.0, 1.0)
            stacks[b].append(sr)

    if valid_scene_count == 0:
        return None

    med = {b: np.nanmedian(np.stack(stacks[b], axis=0), axis=0) for b in stacks}
    eps = 1e-6

    res = {
        "n_scenes": valid_scene_count,
        "dates": ",".join(used_dates),
        "B02": med["B02"],
        "B03": med["B03"],
        "B04": med["B04"],
        "B08": med["B08"],
        "B8A": med["B8A"],
        "B11": med["B11"],
        # Indices
        "NDVI":  (med["B08"] - med["B04"]) / (med["B08"] + med["B04"] + eps),
        "NDMI":  (med["B8A"] - med["B11"]) / (med["B8A"] + med["B11"] + eps),
        "MNDWI": (med["B03"] - med["B11"]) / (med["B03"] + med["B11"] + eps),
        "NDWI":  (med["B03"] - med["B08"]) / (med["B03"] + med["B08"] + eps),
        "NDTI":  (med["B04"] - med["B03"]) / (med["B04"] + med["B03"] + eps),
        "scl_water_freq": scl_water_votes / valid_scene_count,
        "scl_veg_freq":   scl_veg_votes / valid_scene_count,
    }
    return res


# ---------------------------------------------------------------------------
# LANDSAT 8/9 C2 L2 COMPOSITE (lwir11 -> LST in Celsius, ALIGNED TO 10 m GRID)
# ---------------------------------------------------------------------------
def fetch_landsat_lst_composite(catalog, canvas_bbox, date_range, master_profile, max_scenes=5):
    search = catalog.search(
        collections=["landsat-c2-l2"],
        bbox=canvas_bbox,
        datetime=date_range,
        query={
            "eo:cloud_cover": {"lt": 15},
            "platform": {"in": ["landsat-8", "landsat-9"]},
        },
    )
    items = sorted(search.items(), key=lambda x: x.properties.get("eo:cloud_cover", 100))[:max_scenes]
    if not items:
        return None

    lst_stack = []
    used_dates = []
    for item in items:
        if "lwir11" not in item.assets:
            continue
        qa = read_reprojected_band(item.assets["qa_pixel"].href, master_profile, Resampling.nearest, np.uint16)
        st = read_reprojected_band(item.assets["lwir11"].href, master_profile, Resampling.bilinear, np.float32)

        # Bits: 1=Dilated Cloud, 3=Cloud, 4=Cloud Shadow
        bad = ((qa & (1 << 1)) != 0) | ((qa & (1 << 3)) != 0) | ((qa & (1 << 4)) != 0) | (st <= 0)
        if (~bad).mean() < 0.60:
            continue

        lst_c = (st * 0.00341802 + 149.0) - 273.15
        lst_c[bad | (lst_c < -10) | (lst_c > 75)] = np.nan
        lst_stack.append(lst_c)
        used_dates.append(str(item.datetime.date()))

    if not lst_stack:
        return None

    lst_med = np.nanmedian(np.stack(lst_stack, axis=0), axis=0)
    lst_mean_scene = float(np.nanmean(lst_med))
    utfvi = (lst_med - lst_mean_scene) / lst_mean_scene
    return {
        "n_scenes": len(lst_stack),
        "dates": ",".join(used_dates),
        "LST_C": lst_med,
        "UTFVI": utfvi,
    }


# ---------------------------------------------------------------------------
# VISUAL SANITY-CHECK PLOT (RGB + EXACT POLYGON/MASK OVERLAYS)
# ---------------------------------------------------------------------------
def save_mask_check_plot(out_png, s2, plant_mask, water_mask, control_mask, title):
    rgb = np.dstack([s2["B04"], s2["B03"], s2["B02"]])
    p2, p98 = np.nanpercentile(rgb, [2, 98])
    rgb_norm = np.clip((rgb - p2) / (p98 - p2 + 1e-6), 0, 1)

    fig, axes = plt.subplots(1, 2, figsize=(13, 6), dpi=200)
    axes[0].imshow(rgb_norm)
    axes[0].set_title(f"{title} — Sentinel-2 True Color (10 m)")
    axes[0].axis("off")

    axes[1].imshow(rgb_norm)
    # Overlay translucent color masks so user verifies exact roof, river, and forest pixels!
    overlay = np.zeros((*plant_mask.shape, 4), dtype=np.float32)
    overlay[plant_mask]   = [1.0, 0.15, 0.15, 0.45]  # Red   = Modern Ambalaj Plant
    overlay[water_mask]   = [0.0, 0.55, 1.00, 0.70]  # Blue  = Receiving River Water Pixels
    overlay[control_mask] = [0.1, 0.85, 0.25, 0.40]  # Green = Natural Vegetation Control
    axes[1].imshow(overlay)
    axes[1].set_title("Masks: RED=Plant | BLUE=Water (River) | GREEN=Natural Control")
    axes[1].axis("off")

    plt.tight_layout()
    plt.savefig(out_png, dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------------------------
def main():
    print("Connecting to Microsoft Planetary Computer STAC API (no key required)...")
    catalog = pystac_client.Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1",
        modifier=planetary_computer.sign_inplace,
    )

    all_rows = []

    for site_name, cfg in SITES.items():
        print(f"\n{'='*72}\nSITE: {site_name} ({cfg['utm_epsg']})\n{'='*72}")
        site_dir = os.path.join(OUT_ROOT, site_name)
        os.makedirs(site_dir, exist_ok=True)

        master_prof = build_master_grid(cfg["canvas_bbox"], cfg["utm_epsg"], res=10.0)
        plant_mask = bbox_to_mask(cfg["plant_bbox"], master_prof)
        water_corr = bbox_to_mask(cfg["water_corridor_bbox"], master_prof)
        ctrl_corr  = bbox_to_mask(cfg["control_corridor_bbox"], master_prof)

        ulas_corr    = bbox_to_mask(cfg["ulas_water_bbox"], master_prof) if "ulas_water_bbox" in cfg else None
        esenler_corr = bbox_to_mask(cfg["esenler_water_bbox"], master_prof) if "esenler_water_bbox" in cfg else None

        check_plotted = False

        for win_label, date_range in cfg["windows"]:
            print(f"\n  -> Window: {win_label} ({date_range})")
            s2 = fetch_sentinel2_composite(catalog, cfg["canvas_bbox"], date_range, master_prof)
            ls = fetch_landsat_lst_composite(catalog, cfg["canvas_bbox"], date_range, master_prof)

            if s2 is None:
                print("     [!] No cloud-free Sentinel-2 scenes found.")
                continue

            # Dynamic, artifact-free pixel masks computed on the EXACT same 10 m grid:
            # 1. Water mask: strictly inside river corridor, NOT inside plant, water spectral signature
            #    (MNDWI > 0.0 OR SCL==6) AND low NIR (B08 < 0.20, excludes bright white PVC roofs!)
            water_mask = water_corr & (~plant_mask) & ((s2["MNDWI"] > 0.0) | (s2["scl_water_freq"] >= 0.5)) & (s2["B08"] < 0.20)
            # Fallback for narrow Ergene stream (~15-20 m mixed pixels): relax MNDWI slightly if < 15 pixels
            if water_mask.sum() < 15:
                water_mask = water_corr & (~plant_mask) & (s2["MNDWI"] > -0.10) & (s2["NDWI"] > -0.10) & (s2["B08"] < 0.22)

            # 2. Natural vegetation control mask: strictly vegetated pixels (NDVI > 0.40 & SCL=4)
            control_mask = ctrl_corr & (~plant_mask) & (~water_mask) & (s2["NDVI"] > 0.40) & (s2["scl_veg_freq"] >= 0.5)
            if control_mask.sum() < 50:
                control_mask = ctrl_corr & (~plant_mask) & (~water_mask) & (s2["NDVI"] > 0.30)

            # Save sanity-check RGB + Masks image once per site (using 2024_summer)
            if (win_label == "2024_summer") or (not check_plotted and "summer" in win_label):
                save_mask_check_plot(
                    os.path.join(site_dir, f"{site_name}_{win_label}_masks_check.png"),
                    s2, plant_mask, water_mask, control_mask, f"{site_name} ({win_label})"
                )
                check_plotted = True

            # Save GeoTIFFs for QGIS inspection
            save_tif(os.path.join(site_dir, f"{win_label}_NDVI.tif"), s2["NDVI"], master_prof)
            save_tif(os.path.join(site_dir, f"{win_label}_NDMI.tif"), s2["NDMI"], master_prof)
            save_tif(os.path.join(site_dir, f"{win_label}_MNDWI.tif"), s2["MNDWI"], master_prof)
            save_tif(os.path.join(site_dir, f"{win_label}_NDTI.tif"), s2["NDTI"], master_prof)
            if ls is not None:
                save_tif(os.path.join(site_dir, f"{win_label}_LST_C.tif"), ls["LST_C"], master_prof)

            # Extract clean zonal metrics
            plant_ndvi = float(np.nanmean(s2["NDVI"][plant_mask]))
            plant_sealed_pct = float(np.nanmean(s2["NDVI"][plant_mask] < 0.15) * 100.0)

            ctrl_ndvi = float(np.nanmean(s2["NDVI"][control_mask])) if control_mask.sum() > 0 else np.nan
            ctrl_ndmi = float(np.nanmean(s2["NDMI"][control_mask])) if control_mask.sum() > 0 else np.nan

            water_px = int(water_mask.sum())
            water_ndti = float(np.nanmean(s2["NDTI"][water_mask])) if water_px > 0 else np.nan
            water_ndvi = float(np.nanmean(s2["NDVI"][water_mask])) if water_px > 0 else np.nan

            # Ulas vs Esenler turbidity split for Corlu/Ergene
            ulas_ndti, esenler_ndti = np.nan, np.nan
            if ulas_corr is not None and esenler_corr is not None:
                wm_u = water_mask & ulas_corr
                wm_e = water_mask & esenler_corr
                if wm_u.sum() > 0:
                    ulas_ndti = float(np.nanmean(s2["NDTI"][wm_u]))
                if wm_e.sum() > 0:
                    esenler_ndti = float(np.nanmean(s2["NDTI"][wm_e]))

            # Thermal metrics (Landsat 8/9 aligned to 10 m grid)
            lst_plant = lst_plant_p95 = lst_ctrl = suhi_c = utfvi_plant = lst_water = np.nan
            if ls is not None:
                lst_plant     = float(np.nanmean(ls["LST_C"][plant_mask]))
                lst_plant_p95 = float(np.nanpercentile(ls["LST_C"][plant_mask], 95))
                if control_mask.sum() > 0:
                    lst_ctrl = float(np.nanmean(ls["LST_C"][control_mask]))
                    suhi_c = lst_plant - lst_ctrl
                utfvi_plant = float(np.nanmean(ls["UTFVI"][plant_mask]))
                if water_px > 0:
                    lst_water = float(np.nanmean(ls["LST_C"][water_mask]))

            row = {
                "site": site_name,
                "window": win_label,
                "s2_scenes": s2["n_scenes"],
                "l89_scenes": ls["n_scenes"] if ls else 0,
                "plant_ndvi": round(plant_ndvi, 3),
                "plant_sealed_pct": round(plant_sealed_pct, 1),
                "ctrl_ndvi": round(ctrl_ndvi, 3) if not np.isnan(ctrl_ndvi) else np.nan,
                "ctrl_ndmi_moisture": round(ctrl_ndmi, 3) if not np.isnan(ctrl_ndmi) else np.nan,
                "water_pixels_10m": water_px,
                "water_ndti_turbidity": round(water_ndti, 3) if not np.isnan(water_ndti) else np.nan,
                "water_ndvi_algae": round(water_ndvi, 3) if not np.isnan(water_ndvi) else np.nan,
                "ergene_ulas_ndti": round(ulas_ndti, 3) if not np.isnan(ulas_ndti) else np.nan,
                "ergene_esenler_ndti": round(esenler_ndti, 3) if not np.isnan(esenler_ndti) else np.nan,
                "lst_plant_mean_C": round(lst_plant, 2) if not np.isnan(lst_plant) else np.nan,
                "lst_plant_p95_C": round(lst_plant_p95, 2) if not np.isnan(lst_plant_p95) else np.nan,
                "lst_ctrl_forest_C": round(lst_ctrl, 2) if not np.isnan(lst_ctrl) else np.nan,
                "suhi_plant_minus_ctrl_C": round(suhi_c, 2) if not np.isnan(suhi_c) else np.nan,
                "utfvi_plant": round(utfvi_plant, 4) if not np.isnan(utfvi_plant) else np.nan,
                "lst_water_C": round(lst_water, 2) if not np.isnan(lst_water) else np.nan,
            }
            all_rows.append(row)
            print(
                f"     S2({s2['n_scenes']}) L8/9({row['l89_scenes']}) | "
                f"Plant NDVI={row['plant_ndvi']} (Sealed={row['plant_sealed_pct']}%) | "
                f"LST Plant={row['lst_plant_mean_C']}C vs Ctrl={row['lst_ctrl_forest_C']}C (SUHI={row['suhi_plant_minus_ctrl_C']:+}C) | "
                f"Water px={water_px}, NDTI={row['water_ndti_turbidity']}, Water LST={row['lst_water_C']}C"
                if not np.isnan(suhi_c) else
                f"     S2({s2['n_scenes']}) L8/9({row['l89_scenes']}) | Plant NDVI={row['plant_ndvi']} | Water px={water_px}"
            )

    df = pd.DataFrame(all_rows)
    csv_path = os.path.join(OUT_ROOT, "satellite_zonal_metrics.csv")
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"\n{'='*72}\nDONE! Saved master table -> {csv_path}\n{'='*72}")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
