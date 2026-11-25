"""
Script 04: Live WRI Aqueduct 4.0 Multi-Indicator Extraction for Turkey (All 8 Modern Ambalaj / Modern Karton Provinces)
Queries WRI's official public Carto PostGIS table:
  water_risk_indicators_annual_aqueduct40 (HydroBASINS Level 6 x GADM Province polygons)
"""

import os
import requests
import pandas as pd

OUT_DIR = os.path.join("data", "gbif_obis")
os.makedirs(OUT_DIR, exist_ok=True)

TARGET_PROVINCES = {
    "Sakarya":   "Sakarya_Arifiye",
    "Tekirdag":  "Corlu_Ergene",
    "Tekirdağ":  "Corlu_Ergene",
    "Eskisehir": "Eskisehir_OSB",
    "Eskişehir": "Eskisehir_OSB",
    "Manisa":    "Manisa_OSB",
    "Bursa":     "Bursa_Nilufer",
    "Kocaeli":   "Gebze_Kocaeli",
    "Kayseri":   "Kayseri_OSB",
    "Zonguldak": "Zonguldak_Muslu_PM6",
}

def main():
    # First get all Turkey sub-basin rows from Aqueduct 4.0
    sql = (
        "SELECT name_0, name_1, pfaf_id, "
        "bws_score, bws_label, bwd_score, bwd_label, "
        "iav_score, iav_label, sev_score, sev_label, "
        "gtd_score, gtd_label, rfr_score, rfr_label, "
        "cfr_score, cfr_label, drr_score, drr_label, "
        "ucw_score, ucw_label, cep_score, cep_label, "
        "udw_score, udw_label, usa_score, usa_label, "
        "rri_score, rri_label, "
        "w_awr_def_tot_score, w_awr_def_tot_label, "
        "w_awr_def_qan_score, w_awr_def_qan_label, "
        "w_awr_def_qal_score, w_awr_def_qal_label, "
        "w_awr_def_rrr_score, w_awr_def_rrr_label "
        "FROM water_risk_indicators_annual_aqueduct40 "
        "WHERE name_0 = 'Turkey'"
    )
    r = requests.get("https://wri-rw.carto.com/api/v2/sql", params={"q": sql}, timeout=30).json()
    rows = r.get("rows", [])
    print(f"Total Aqueduct 4.0 sub-basin polygons returned for Turkey: {len(rows)}")
    df = pd.DataFrame(rows)
    if df.empty:
        print("Empty response:", r)
        return

    # Filter to our 8 target provinces (normalize accents/case)
    def match_prov(n1):
        if not isinstance(n1, str):
            return None
        for k, v in TARGET_PROVINCES.items():
            if k.lower() in n1.lower():
                return v
        return None

    df["site"] = df["name_1"].apply(match_prov)
    sub = df[df["site"].notna()].copy()
    print(f"Matched sub-basin polygons across our 8 sites: {len(sub)}")

    # Save full sub-basin table
    sub_path = os.path.join(OUT_DIR, "aqueduct4_all_sites_subbasins.csv")
    sub.to_csv(sub_path, index=False, encoding="utf-8-sig")

    # Compute province-level mean & max risk scores (0-5 scale; note -9999 / negative are No Data in Aqueduct)
    score_cols = [
        "bws_score", "bwd_score", "iav_score", "sev_score",
        "gtd_score", "rfr_score", "drr_score", "ucw_score", "cep_score",
        "w_awr_def_qan_score", "w_awr_def_qal_score", "w_awr_def_rrr_score", "w_awr_def_tot_score",
    ]
    for c in score_cols:
        sub[c] = pd.to_numeric(sub[c], errors="coerce")
        sub.loc[sub[c] < 0, c] = None

    agg = sub.groupby(["site", "name_1"]).agg(
        subbasins=("pfaf_id", "count"),
        bws_mean=("bws_score", "mean"),
        bwd_mean=("bwd_score", "mean"),
        gtd_mean=("gtd_score", "mean"),
        rfr_mean=("rfr_score", "mean"),
        rfr_max=("rfr_score", "max"),
        drr_mean=("drr_score", "mean"),
        ucw_mean=("ucw_score", "mean"),
        cep_mean=("cep_score", "mean"),
        phys_qty_mean=("w_awr_def_qan_score", "mean"),
        phys_qual_mean=("w_awr_def_qal_score", "mean"),
        reg_rep_mean=("w_awr_def_rrr_score", "mean"),
        overall_tot_mean=("w_awr_def_tot_score", "mean"),
    ).reset_index().round(2)

    out_path = os.path.join(OUT_DIR, "aqueduct4_all_sites.csv")
    agg.to_csv(out_path, index=False, encoding="utf-8-sig")
    print("\n=== WRI AQUEDUCT 4.0 LIVE MULTI-INDICATOR SUMMARY (0-5 Scale) ===")
    print(agg.to_string(index=False))
    print(f"\nSaved -> {out_path}")

if __name__ == "__main__":
    main()
