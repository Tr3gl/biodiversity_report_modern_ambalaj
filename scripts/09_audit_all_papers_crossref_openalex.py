import json
import re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

ROOT = Path(r"c:\Users\AdminSAF\Documents\antigravity\happy-volta")
PAPER_DIR = ROOT / "sources" / "03_scientific_papers_and_theses"
PAPER_DIR.mkdir(parents=True, exist_ok=True)
OUT_JSON = ROOT / "sources" / "literature_audit_results.json"
OUT_MD = ROOT / "sources" / "LITERATURE_AUDIT_REPORT.md"

EMAIL = "academic.audit@iuc.edu.tr"
HEADERS = {"User-Agent": f"IUC-Biodiversity-Audit/1.0 (mailto:{EMAIL})"}

# All academic DOIs cited (or planned) across the report
PAPERS = [
    ("Ak_2023", "10.55730/1300-0179.3122", "Halyomorpha halys Turkiye"),
    ("Akkoyunlu_2012", "10.1016/j.ecolind.2011.12.018", "Sapanca Lake Basin water quality"),
    ("Arkoc_2012", "10.1007/s12517-012-0704-5", "Ergene groundwater sulfate"),
    ("Arkoc_2020", "10.34186/klujes.771456", "Ergene groundwater recharge"),
    ("Arkoc_2023", "10.1080/09603123.2022.2068510", "Ergene groundwater toxic elements"),
    ("Ceribasi_2021", "10.1007/s11069-020-04327-8", "Sakarya river Geyve 1D/2D flood"),
    ("Ciftci_2025", "10.46810/tdfd.1763578", "Dogantepe Stream Sakarya flood"),
    ("Dogan_2013", "10.16984/saufbed.44256", "Asagi Sakarya flood inundation"),
    ("Dogan_2024", "10.47115/bsagriculture.1554950", "Anoplophora chinensis Arifiye Sakarya"),
    ("Dokmeci_2017", "10.25092/baunfbed.342418", "Corlu industrial soil heavy metals"),
    ("Emadian_2021", "10.1016/j.scitotenv.2020.143656", "Ergene River micropollutants"),
    ("Garvey_2022", "10.1111/gcb.16099", "Forest edge soil respiration"),
    ("Haack_2014", "10.1371/journal.pone.0096611", "ISPM 15 wood borer effectiveness"),
    ("Haack_2022", "10.3389/ffgc.2022.1069117", "ISPM 15 wood borer detection rates"),
    ("Kose_2020", "10.1080/15320383.2019.1705755", "Sakarya sediment and fish metals"),
    ("McNeill_2023", "10.3897/neobiota.88.98440", "Soil and plant contaminants sea containers"),
    ("Meurisse_2019", "10.1007/s10340-018-0990-0", "Non-native forest insects pathways"),
    ("Morreale_2021", "10.1038/s41467-021-27373-7", "Elevated growth temperate forest edges"),
    ("Myers_2000", "10.1038/35002501", "Biodiversity hotspots"),
    ("Noss_2015", "10.1111/ddi.12278", "North American Coastal Plain hotspot"),
    ("Oran_2023", "10.59838/etoxec.1295643", "Poyrazlar Golu ornitofaunasi"),
    ("Ozdemir_2025", "10.3390/insects16121212", "Halyomorpha halys Turkiye"),
    ("Ozer_2019", "10.21324/dacd.483146", "Asagi Sakarya irrigation water quality"),
    ("Reinmann_2017", "10.1073/pnas.1612369114", "Edge effects carbon uptake vulnerability heat"),
    ("Reinmann_2020", "10.1111/gcb.15200", "Urban forest edge heat stress check"),
    ("Sevindik_2021", "10.1051/limn/2021012", "Sapanca Basin diatom indices"),
    ("Sevindik_2023", "10.1002/eco.2568", "Sakarya Basin diatom indices"),
    ("Stanaway_2001", "10.1046/j.1440-6055.2001.00215.x", "Insects in sea cargo containers"),
    ("Tokatli_2019", "10.1007/s10661-019-7885-2", "Ergene sediment toxic metals"),
    ("Tokatli_2021", "10.1016/j.envres.2021.111051", "Ergene COVID lockdown water quality"),
    ("Uluca_2026", "10.1093/jee/toag080", "Halyomorpha halys hazelnut"),
    ("Uysal_2017", "10.1080/11263504.2015.1108940", "Centaurea sakariyaensis"),
    ("Yildiz_2017", "10.15666/aeer/1504_111116", "Anoplophora chinensis Turkey"),
]

# Map existing downloaded PDFs by key prefix
EXISTING_PDFS = {p.name.lower(): p for p in PAPER_DIR.glob("*.pdf")}

def fmt_apa_authors(authors):
    """Format list of (family, given) tuples into strict APA 7 (up to 20 authors)."""
    if not authors:
        return "[AUTHORS MISSING]"
    formatted = []
    for fam, giv in authors:
        fam = (fam or "").strip()
        giv = (giv or "").strip()
        inits = " ".join(f"{tok[0]}." for tok in re.split(r"[\s\-]+", giv) if tok)
        formatted.append(f"{fam}, {inits}" if inits else fam)
    if len(formatted) == 1:
        return formatted[0]
    if len(formatted) <= 20:
        return ", ".join(formatted[:-1]) + ", & " + formatted[-1]
    return ", ".join(formatted[:19]) + ", ... " + formatted[-1]

def audit_one(item):
    key, doi, hint = item
    rec = {
        "key": key,
        "doi": doi,
        "hint": hint,
        "crossref_ok": False,
        "openalex_ok": False,
        "title": "",
        "authors_apa": "",
        "year": "",
        "journal": "",
        "volume": "",
        "issue": "",
        "pages": "",
        "oa_pdf_url": "",
        "local_pdf": "",
        "status": "",
    }
    # 1. Crossref metadata (canonical bibliographic authority)
    try:
        r = requests.get(f"https://api.crossref.org/works/{doi}", headers=HEADERS, timeout=15)
        if r.status_code == 200:
            m = r.json().get("message", {})
            rec["crossref_ok"] = True
            rec["title"] = (m.get("title") or [""])[0].replace("\n", " ").strip()
            rec["journal"] = (m.get("container-title") or [""])[0].strip()
            rec["volume"] = str(m.get("volume", "")).strip()
            rec["issue"] = str(m.get("issue", "")).strip()
            rec["pages"] = str(m.get("page") or m.get("article-number") or "").strip()
            # Year
            for df in ("published-print", "published-online", "issued", "created"):
                parts = (m.get(df) or {}).get("date-parts")
                if parts and parts[0] and parts[0][0]:
                    rec["year"] = str(parts[0][0])
                    break
            auths = [(a.get("family", ""), a.get("given", "")) for a in m.get("author", [])]
            rec["authors_apa"] = fmt_apa_authors(auths)
    except Exception as e:
        rec["crossref_err"] = str(e)[:80]

    # 2. OpenAlex fallback & OA PDF discovery
    try:
        r = requests.get(f"https://api.openalex.org/works/https://doi.org/{doi}", headers=HEADERS, timeout=15)
        if r.status_code == 200:
            oa = r.json()
            rec["openalex_ok"] = True
            if not rec["title"]:
                rec["title"] = (oa.get("title") or "").strip()
            if not rec["year"] and oa.get("publication_year"):
                rec["year"] = str(oa["publication_year"])
            if not rec["authors_apa"] and oa.get("authorships"):
                names = []
                for au in oa["authorships"]:
                    dn = (au.get("author") or {}).get("display_name", "")
                    parts = dn.rsplit(" ", 1)
                    if len(parts) == 2:
                        names.append((parts[1], parts[0]))
                    elif dn:
                        names.append((dn, ""))
                rec["authors_apa"] = fmt_apa_authors(names)
            best_oa = oa.get("best_oa_location") or {}
            if best_oa.get("pdf_url"):
                rec["oa_pdf_url"] = best_oa["pdf_url"]
    except Exception:
        pass

    # 3. Unpaywall OA PDF check if still no pdf_url
    if not rec["oa_pdf_url"]:
        try:
            r = requests.get(f"https://api.unpaywall.org/v2/{doi}?email={EMAIL}", headers=HEADERS, timeout=12)
            if r.status_code == 200:
                up = r.json()
                loc = up.get("best_oa_location") or {}
                if loc.get("url_for_pdf"):
                    rec["oa_pdf_url"] = loc["url_for_pdf"]
        except Exception:
            pass

    # 4. Check if we already have local PDF
    for fname_lower, p in EXISTING_PDFS.items():
        if key.split("_")[0].lower() in fname_lower and key.split("_")[1] in fname_lower:
            rec["local_pdf"] = p.name
            break

    # 5. Try downloading OA PDF if found and not already saved
    if not rec["local_pdf"] and rec["oa_pdf_url"]:
        try:
            r = requests.get(rec["oa_pdf_url"], headers=HEADERS, timeout=18, allow_redirects=True)
            if r.status_code == 200 and (b"%PDF" in r.content[:1024]) and len(r.content) > 5000:
                fname = f"{key}_OA.pdf"
                (PAPER_DIR / fname).write_bytes(r.content)
                rec["local_pdf"] = fname
        except Exception:
            pass

    # Determine status
    if not rec["crossref_ok"] and not rec["openalex_ok"]:
        rec["status"] = "DOI_NOT_FOUND"
    elif rec["local_pdf"]:
        rec["status"] = "VERIFIED_AND_PDF_LOCAL"
    elif rec["oa_pdf_url"]:
        rec["status"] = "VERIFIED_OA_LINK_ONLY"
    else:
        rec["status"] = "VERIFIED_PAYWALLED"
    return rec

results = []
with ThreadPoolExecutor(max_workers=10) as ex:
    futs = [ex.submit(audit_one, p) for p in PAPERS]
    for f in as_completed(futs):
        results.append(f.result())

results.sort(key=lambda x: x["key"])
OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

# Print concise summary + build Markdown report
md = [
    "# Exhaustive Academic Literature Audit (Crossref + OpenAlex + Unpaywall)",
    "",
    f"Audited **{len(results)}** DOIs via Crossref, OpenAlex, and Unpaywall.",
    "",
    "## Summary Table",
    "",
    "| Key | Status | Year | Verbatim Title (Crossref/OpenAlex) | DOI | Local PDF / OA |",
    "| :--- | :--- | :-: | :--- | :--- | :--- |",
]
for r in results:
    pdf_col = f"`{r['local_pdf']}`" if r["local_pdf"] else (f"[OA URL]({r['oa_pdf_url']})" if r["oa_pdf_url"] else "Paywalled — fetch via DOI")
    title_short = (r["title"][:85] + "...") if len(r["title"]) > 88 else r["title"]
    md.append(f"| `{r['key']}` | **{r['status']}** | {r['year']} | {title_short or '[NOT FOUND]'} | https://doi.org/{r['doi']} | {pdf_col} |")

md.append("\n## Strict Verified APA 7th Edition Reference Entries (Ready to Copy)\n")
for r in results:
    if r["status"] == "DOI_NOT_FOUND":
        md.append(f"- **[FIX NEEDED — DOI NOT FOUND]** `{r['key']}` (`{r['doi']}` — {r['hint']})")
        continue
    vol_part = f"*{r['volume']}*" if r["volume"] else ""
    if r["issue"]:
        vol_part += f"({r['issue']})"
    pg_part = f", {r['pages']}" if r["pages"] else ""
    j_part = f"*{r['journal']}*" if r["journal"] else ""
    mid = f"{j_part}, {vol_part}{pg_part}." if vol_part else f"{j_part}{pg_part}."
    md.append(f"- {r['authors_apa']} ({r['year']}). {r['title']}. {mid} https://doi.org/{r['doi']}")

OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

counts = {}
for r in results:
    counts[r["status"]] = counts.get(r["status"], 0) + 1
print("AUDIT COUNTS:", counts)
for r in results:
    print(f"[{r['status']:22s}] {r['key']:15s} | {r['year']} | {r['title'][:70]} | {r['local_pdf'] or r['doi']}")
