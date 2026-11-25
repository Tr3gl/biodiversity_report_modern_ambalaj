import os
import shutil
import json
import csv
import re
from pathlib import Path
import requests
import pandas as pd

ROOT = Path(r"c:\Users\AdminSAF\Documents\antigravity\happy-volta")
SOURCES = ROOT / "sources"
DIRS = {
    "corp": SOURCES / "01_corporate_reports",
    "gov": SOURCES / "02_official_gov_and_laws",
    "papers": SOURCES / "03_scientific_papers_and_theses",
    "data": SOURCES / "04_primary_datasets_and_gis",
    "code": SOURCES / "05_analysis_code",
}
for d in DIRS.values():
    d.mkdir(parents=True, exist_ok=True)

# 1. Copy local corporate PDFs & thesis
LOCAL_COPIES = [
    (Path(r"C:\Users\AdminSAF\Documents\Projects_folder\plants\plant_pheno_software\Modern-Ambalaj-2024-2025.pdf"), DIRS["corp"] / "Modern-Ambalaj-2024-2025.pdf"),
    (Path(r"C:\Users\AdminSAF\Documents\Projects_folder\plants\plant_pheno_software\Eren-Holding-2024.pdf"), DIRS["corp"] / "Eren-Holding-2024.pdf"),
    (ROOT / "data" / "ModernAmbalajBiyocesitlilikRaporu20252026.pdf", DIRS["corp"] / "Reference_ModernAmbalajBiyocesitlilikRaporu20252026.pdf"),
    (Path(r"C:\Users\AdminSAF\Downloads\ergene.pdf"), DIRS["papers"] / "Yuce_Tavukcu_2025_Ergene_Nehri_Thesis.pdf"),
]
for src, dst in LOCAL_COPIES:
    if src.exists():
        shutil.copy2(src, dst)
        print(f"Copied local -> {dst.relative_to(ROOT)}")
    else:
        print(f"MISSING local: {src}")

# Copy primary datasets & GIS masks
for p in (ROOT / "data" / "gbif_obis").glob("*"):
    if p.is_file():
        shutil.copy2(p, DIRS["data"] / p.name)
for p in (ROOT / "data" / "gpkg").glob("*.gpkg"):
    shutil.copy2(p, DIRS["data"] / p.name)
summary_csv = ROOT / "data" / "summary" / "summary_metrics.csv"
if summary_csv.exists():
    shutil.copy2(summary_csv, DIRS["data"] / "satellite_baci_summary_metrics.csv")

# Copy Modern Ambalaj analysis scripts (01..06)
for name in [
    "01_fetch_gbif_obis_modern.py",
    "02_fetch_inat_endemics_and_eoo.py",
    "03_fetch_manisa_eskisehir_and_aqueduct.py",
    "04_fetch_aqueduct4_live.py",
    "05_satellite_analysis_sakarya_corlu.py",
    "06_generate_minimalist_figures.py",
]:
    src = ROOT / "scripts" / name
    if src.exists():
        shutil.copy2(src, DIRS["code"] / name)

# 2. Verify corporate facts inside Modern-Ambalaj-2024-2025.pdf & Eren-Holding-2024.pdf
print("\n=== PDF CORPORATE FACT CROSS-CHECK ===")
try:
    import fitz  # PyMuPDF
    for pdf_name in ["Modern-Ambalaj-2024-2025.pdf", "Eren-Holding-2024.pdf"]:
        doc = fitz.open(DIRS["corp"] / pdf_name)
        hits = []
        for idx, page in enumerate(doc, 1):
            txt = page.get_text("text")
            for pat in [r"ISO\s*50001", r"ISO\s*45001", r"ISO\s*14001", r"2\.750|2\.5\d\d|2\.6\d\d|çalışan sayısı|toplam çalışan", r"100 milyon", r"27[,\.]6\s*MW", r"6\s*MW"]:
                if re.search(pat, txt, re.IGNORECASE):
                    for line in txt.splitlines():
                        if re.search(pat, line, re.IGNORECASE):
                            hits.append((idx, pat, line.strip()[:140]))
        print(f"--- {pdf_name} (pages={len(doc)}) ---")
        seen = set()
        for idx, pat, line in hits:
            k = (idx, line)
            if k not in seen and len(seen) < 25:
                seen.add(k)
                print(f"  p.{idx}: {line}")
except Exception as e:
    print(f"PDF text scan skipped: {e}")

# 3. Verify & Download Public Open-Access Official Gov PDFs & OA Papers
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AcademicResearch/1.0"}
DOWNLOADS = [
    # Official Government & Laws
    ("gov", "2872_Sayili_Cevre_Kanunu.pdf", "https://webdosya.csb.gov.tr/db/dathm/menu/2872-sayili-cevre-kanunu_20210201024150.pdf"),
    ("gov", "KGK_TSRS_1.pdf", "https://www.kgk.gov.tr/Portalv2Uploads/files/Duyurular/v2/Surdurulebilirlik/RaporlamaStandarti/TSRS%201.pdf"),
    ("gov", "SYGM_2024_Meric_Ergene_Marmara_Kuraklik_Yonetim_Plani.pdf", "https://webdosya.csb.gov.tr/db/scd/icerikler/mer-c-ergene-kyp-n-ha--scd-20240216125742.pdf"),
    ("gov", "IDB_2025_Sakarya_Yerel_Iklim_Uyum_Plani_YUSEP.pdf", "https://iklim.gov.tr/db/turkce/dokumanlar/sakarya-yerel--8230-3148-20250311112709.pdf"),
    ("gov", "Edirne_CSIDB_2021_Edirne_Yerlileri_Linum_bosphori.pdf", "https://webdosya.csb.gov.tr/db/edirne/haberler/yerliler_20210521060451.pdf"),
    ("gov", "Kuzey_Ormanlari_2021_Savunuculuk_Rehberi.pdf", "https://kuzeyormanlariarastirma.org/wp-content/uploads/2021/10/kod-rehber-1.pdf"),
    ("gov", "TEMA_2022_Tekirdag_Kirklareli_Biyolojik_Zenginlik.pdf", "https://cdn-tema.mncdn.com/Uploads/Cms/tekirdag-ve-kirklareli-cevresinde-madencilik_1.pdf"),
    # Open-Access Scientific Papers (direct public PDF endpoints)
    ("papers", "Oran_Uzun_2023_Poyrazlar_Golu_Ornitofaunasi.pdf", "https://dergipark.org.tr/tr/download/article-file/3136493"),
    ("papers", "Sapanca_Golu_Kuslari_2023.pdf", "https://dergipark.org.tr/tr/download/article-file/3167040"),
    ("papers", "Morreale_Hutyra_2021_NatCommun_Forest_Edges.pdf", "https://www.nature.com/articles/s41467-021-27373-7.pdf"),
    ("papers", "Haack_2014_PLOSONE_ISPM15.pdf", "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0096611&type=printable"),
    ("papers", "Haack_2022_Frontiers_ISPM15.pdf", "https://www.frontiersin.org/articles/10.3389/ffgc.2022.1069117/pdf"),
    ("papers", "McNeill_2023_NeoBiota_Sea_Containers.pdf", "https://neobiota.pensoft.net/article/98440/download/pdf/"),
    ("papers", "Ozdemir_2025_Insects_Halyomorpha_halys_Turkiye.pdf", "https://www.mdpi.com/2075-4450/16/12/1212/pdf"),
    ("papers", "Ak_Uluca_Tuncer_2023_TurkJZool_Halyomorpha_halys.pdf", "https://journals.tubitak.gov.tr/cgi/viewcontent.cgi?article=3122&context=zoology"),
    ("papers", "Yildiz_2017_AEER_Anoplophora_chinensis_Bartin.pdf", "https://www.aloki.hu/pdf/1504_111116.pdf"),
    ("papers", "Sevindik_2021_AnnLimnol_Sapanca_Diatoms.pdf", "https://www.limnology-journal.org/articles/limn/pdf/2021/01/limn200060.pdf"),
]

# Also verify key web/EUR-Lex/DOI URLs (HEAD/GET status only)
URL_CHECKS = [
    ("EU PPWR Regulation (EU) 2025/40 (EUR-Lex)", "https://eur-lex.europa.eu/eli/reg/2025/40/oj/eng"),
    ("EU Nature Restoration Law (EU) 2024/1991 (EUR-Lex)", "https://eur-lex.europa.eu/eli/reg/2024/1991/oj/eng"),
    ("EU EUDR Amendment Regulation (EU) 2025/2650 (EUR-Lex)", "https://eur-lex.europa.eu/eli/reg/2025/2650/oj/eng"),
    ("TRT Haber / DKMP 2025 (81 il envanteri)", "https://www.trthaber.com/haber/cevre/81-ilin-canli-envanteri-tamamlandi-909450.html"),
    ("Sakarya KTB Acarlar Longozu", "https://sakarya.ktb.gov.tr/TR-340122/acarlar-longozu-subasar-ormani.html"),
    ("Modern Ambalaj Sakarya 100M USD", "https://www.modern-ambalaj.com.tr/haberler/modern-ambalaj-yeni-oluklu-mukavva-fabrikasini-sakaryada-hayata-geciriyor-27"),
    ("Garvey & Hutyra (2022) GCB DOI", "https://doi.org/10.1111/gcb.16099"),
    ("Dogan et al. (2013) SAUFBED Flood DOI", "https://doi.org/10.16984/saufbed.44256"),
    ("Ceribasi & Ceyhunlu (2021) Nat Hazards DOI", "https://doi.org/10.1007/s11069-020-04327-8"),
    ("Ciftci et al. (2025) TDFD Flood DOI", "https://doi.org/10.46810/tdfd.1763578"),
    ("Dogan et al. (2024) BSJ Agric Arifiye A. chinensis DOI", "https://doi.org/10.47115/bsagriculture.1554950"),
    ("Dokmeci et al. (2017) BAUNFBED Corlu Soil DOI", "https://doi.org/10.25092/baunfbed.342418"),
    ("Arkoc (2020) KLUJES Ergene GW DOI", "https://doi.org/10.34186/klujes.771456"),
    ("Ozer & Koklu (2019) DACD Sakarya Water DOI", "https://doi.org/10.21324/dacd.483146"),
]

print("\n=== DOWNLOADING OPEN-ACCESS OFFICIAL & SCIENTIFIC PDFS ===")
dl_results = []
for folder_key, fname, url in DOWNLOADS:
    dst = DIRS[folder_key] / fname
    status_str = ""
    size_kb = 0
    try:
        r = requests.get(url, headers=HEADERS, timeout=25, allow_redirects=True)
        ct = r.headers.get("Content-Type", "")
        is_pdf = (b"%PDF" in r.content[:1024]) or ("pdf" in ct.lower())
        if r.status_code == 200 and is_pdf and len(r.content) > 5000:
            dst.write_bytes(r.content)
            size_kb = round(len(r.content) / 1024, 1)
            status_str = f"OK_PDF ({size_kb} KB)"
        else:
            status_str = f"HTTP_{r.status_code} (not PDF, ct={ct[:40]}, len={len(r.content)})"
    except Exception as e:
        status_str = f"ERR ({type(e).__name__}: {str(e)[:60]})"
    print(f"  [{status_str}] {fname}")
    dl_results.append((folder_key, fname, url, status_str, size_kb))

print("\n=== VERIFYING WEB / EUR-LEX / DOI URLS ===")
url_results = []
for label, url in URL_CHECKS:
    try:
        r = requests.head(url, headers=HEADERS, timeout=15, allow_redirects=True)
        code = r.status_code
        if code in (403, 405):
            r = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True, stream=True)
            code = r.status_code
        final_url = r.url
        status_str = f"HTTP_{code}"
    except Exception as e:
        final_url = url
        status_str = f"ERR ({type(e).__name__})"
    print(f"  [{status_str}] {label} -> {final_url[:90]}")
    url_results.append((label, url, status_str, final_url))

# Save download/check log JSON for index generation
(SOURCES / "verification_log.json").write_text(
    json.dumps({"downloads": dl_results, "url_checks": url_results}, indent=2, ensure_ascii=False),
    encoding="utf-8",
)
print("\nSaved sources/verification_log.json successfully.")
