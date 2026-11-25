import json
import re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

ROOT = Path(r"c:\Users\AdminSAF\Documents\antigravity\happy-volta")
SOURCES = ROOT / "sources"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AcademicResearch/1.0"}

# 1. Cross-check corporate PDFs via pypdf / pdfplumber if installed
for mod_name in ("pypdf", "PyPDF2", "pdfplumber"):
    try:
        mod = __import__(mod_name)
        print(f"Using PDF parser: {mod_name}", flush=True)
        for pdf_name in ["Modern-Ambalaj-2024-2025.pdf", "Eren-Holding-2024.pdf"]:
            p = SOURCES / "01_corporate_reports" / pdf_name
            hits = []
            if mod_name in ("pypdf", "PyPDF2"):
                reader = mod.PdfReader(str(p))
                for idx, page in enumerate(reader.pages, 1):
                    txt = page.extract_text() or ""
                    for line in txt.splitlines():
                        if re.search(r"ISO\s*(14001|50001|45001)|2\.750|2\.5\d\d|2\.6\d\d|100 milyon|27[,\.]6\s*MW|6\s*MW|Toplam Çalışan", line, re.I):
                            hits.append(f"p.{idx}: {line.strip()[:120]}")
            print(f"--- {pdf_name} ({len(hits)} hits) ---", flush=True)
            for h in hits[:20]:
                print(" ", h, flush=True)
        break
    except Exception:
        continue

# 2. Retry any missing OA PDFs in parallel (short timeout)
MISSING_DL = [
    ("02_official_gov_and_laws", "2872_Sayili_Cevre_Kanunu.pdf", "https://webdosya.csb.gov.tr/db/dathm/menu/2872-sayili-cevre-kanunu_20210201024150.pdf"),
    ("02_official_gov_and_laws", "SYGM_2024_Meric_Ergene_Marmara_Kuraklik_Yonetim_Plani.pdf", "https://webdosya.csb.gov.tr/db/scd/icerikler/mer-c-ergene-kyp-n-ha--scd-20240216125742.pdf"),
    ("02_official_gov_and_laws", "Edirne_CSIDB_2021_Edirne_Yerlileri_Linum_bosphori.pdf", "https://webdosya.csb.gov.tr/db/edirne/haberler/yerliler_20210521060451.pdf"),
    ("02_official_gov_and_laws", "Kuzey_Ormanlari_2021_Savunuculuk_Rehberi.pdf", "https://kuzeyormanlariarastirma.org/wp-content/uploads/2021/10/kod-rehber-1.pdf"),
    ("03_scientific_papers_and_theses", "Sapanca_Golu_Kuslari_2023.pdf", "https://dergipark.org.tr/tr/download/article-file/3167040"),
    ("03_scientific_papers_and_theses", "Ak_Uluca_Tuncer_2023_TurkJZool_Halyomorpha_halys.pdf", "https://journals.tubitak.gov.tr/cgi/viewcontent.cgi?article=3122&context=zoology"),
    ("03_scientific_papers_and_theses", "Sevindik_2021_AnnLimnol_Sapanca_Diatoms.pdf", "https://www.limnology-journal.org/articles/limn/pdf/2021/01/limn200060.pdf"),
    ("03_scientific_papers_and_theses", "Dogan_2013_SAUFBED_Sakarya_Flood.pdf", "https://dergipark.org.tr/tr/download/article-file/192567"),
    ("03_scientific_papers_and_theses", "Ozer_Koklu_2019_DACD_Sakarya_Water.pdf", "https://dergipark.org.tr/tr/download/article-file/755480"),
    ("03_scientific_papers_and_theses", "Dokmeci_2017_BAUNFBED_Corlu_Soil.pdf", "https://dergipark.org.tr/tr/download/article-file/391068"),
    ("03_scientific_papers_and_theses", "Arkoc_2020_KLUJES_Ergene_Groundwater.pdf", "https://dergipark.org.tr/tr/download/article-file/1219422"),
]

def try_dl(item):
    sub, fname, url = item
    dst = SOURCES / sub / fname
    if dst.exists() and dst.stat().st_size > 5000:
        return (sub, fname, url, f"EXISTS ({dst.stat().st_size//1024} KB)")
    try:
        r = requests.get(url, headers=HEADERS, timeout=12, allow_redirects=True)
        ct = r.headers.get("Content-Type", "")
        if r.status_code == 200 and (b"%PDF" in r.content[:1024] or "pdf" in ct.lower()) and len(r.content) > 5000:
            dst.write_bytes(r.content)
            return (sub, fname, url, f"OK_PDF ({len(r.content)//1024} KB)")
        return (sub, fname, url, f"HTTP_{r.status_code} ({ct[:30]})")
    except Exception as e:
        return (sub, fname, url, f"ERR_{type(e).__name__}")

URL_CHECKS = [
    ("EU PPWR Regulation (EU) 2025/40", "https://eur-lex.europa.eu/eli/reg/2025/40/oj/eng"),
    ("EU Nature Restoration Law (EU) 2024/1991", "https://eur-lex.europa.eu/eli/reg/2024/1991/oj/eng"),
    ("EU EUDR Regulation (EU) 2025/2650", "https://eur-lex.europa.eu/eli/reg/2025/2650/oj/eng"),
    ("TRT Haber / DKMP 2025", "https://www.trthaber.com/haber/cevre/81-ilin-canli-envanteri-tamamlandi-909450.html"),
    ("Sakarya KTB Acarlar Longozu", "https://sakarya.ktb.gov.tr/TR-340122/acarlar-longozu-subasar-ormani.html"),
    ("Modern Ambalaj Sakarya 100M USD", "https://www.modern-ambalaj.com.tr/haberler/modern-ambalaj-yeni-oluklu-mukavva-fabrikasini-sakaryada-hayata-geciriyor-27"),
    ("Garvey & Hutyra (2022) GCB", "https://doi.org/10.1111/gcb.16099"),
    ("Morreale & Hutyra (2021) NatCommun", "https://doi.org/10.1038/s41467-021-27373-7"),
    ("Oran & Uzun (2023) Poyrazlar", "https://doi.org/10.59838/etoxec.1295643"),
    ("Dogan et al. (2013) Sakarya Flood", "https://doi.org/10.16984/saufbed.44256"),
    ("Ceribasi & Ceyhunlu (2021) Geyve Flood", "https://doi.org/10.1007/s11069-020-04327-8"),
    ("Ciftci et al. (2025) Dogantepe Flood", "https://doi.org/10.46810/tdfd.1763578"),
    ("Dogan et al. (2024) Arifiye A. chinensis", "https://doi.org/10.47115/bsagriculture.1554950"),
    ("Dokmeci et al. (2017) Corlu Soil", "https://doi.org/10.25092/baunfbed.342418"),
    ("Arkoc (2020) Ergene GW", "https://doi.org/10.34186/klujes.771456"),
    ("Ozer & Koklu (2019) Sakarya Water", "https://doi.org/10.21324/dacd.483146"),
]

def check_url(item):
    label, url = item
    try:
        r = requests.head(url, headers=HEADERS, timeout=10, allow_redirects=True)
        code = r.status_code
        if code in (403, 405):
            r = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=True, stream=True)
            code = r.status_code
        return (label, url, f"HTTP_{code}", r.url)
    except Exception as e:
        return (label, url, f"ERR_{type(e).__name__}", url)

dl_res, url_res = [], []
with ThreadPoolExecutor(max_workers=10) as ex:
    f1 = [ex.submit(try_dl, x) for x in MISSING_DL]
    f2 = [ex.submit(check_url, x) for x in URL_CHECKS]
    for f in as_completed(f1):
        res = f.result()
        dl_res.append(res)
        print("DL:", res[3], "|", res[1], flush=True)
    for f in as_completed(f2):
        res = f.result()
        url_res.append(res)
        print("URL:", res[2], "|", res[0], flush=True)

(SOURCES / "verification_log.json").write_text(
    json.dumps({"downloads": dl_res, "url_checks": url_res}, indent=2, ensure_ascii=False),
    encoding="utf-8",
)
print("DONE!", flush=True)
