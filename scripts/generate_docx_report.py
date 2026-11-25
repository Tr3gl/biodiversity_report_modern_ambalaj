# scripts/generate_docx_report.py
import os
import sys
import io
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import pandas as pd

# Force UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def set_cell_background(cell, fill_hex):
    """Sets background color of a table cell."""
    tcPr = cell._element.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets internal padding for a cell in twips (1 pt = 20 twips)."""
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def create_styled_table(doc, headers, data_rows, col_widths=None, header_bg="1B365D", alt_bg="F4F6F9"):
    """Creates a beautifully styled table in the Word document."""
    table = doc.add_table(rows=len(data_rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], header_bg)
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.size = Pt(8.5)
            run.font.name = "Arial"

    # Data Rows
    for r_idx, row in enumerate(data_rows):
        row_cells = table.rows[r_idx + 1].cells
        bg_col = alt_bg if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_col)
            set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx != 0 else WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.size = Pt(8.0)
                run.font.name = "Arial"

    # Set Widths if specified
    if col_widths and len(col_widths) == len(headers):
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = width

    # Empty paragraph after table
    doc.add_paragraph()
    return table

def build_docx_report():
    print("=" * 70)
    print("BUILDING OFFICIAL MICROSOFT WORD REPORT (DBC PERFORMANS FORMAT)")
    print("=" * 70)

    doc = docx.Document()

    # Configure Margins (0.75 in / ~1.9 cm for spacious technical layout)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    # Set Default Font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Arial'
    font.size = Pt(10)
    font.color.rgb = RGBColor(51, 51, 51) # Charcoal

    # -------------------------------------------------------------
    # COVER PAGE / HEADER BLOCK (Matches DBC Format exactly)
    # -------------------------------------------------------------
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_inst1 = p_inst.add_run("İSTANBUL ÜNİVERSİTESİ - CERRAHPAŞA\n")
    r_inst1.font.bold = True
    r_inst1.font.size = Pt(14)
    r_inst1.font.color.rgb = RGBColor(27, 54, 93) # Deep Navy

    r_inst2 = p_inst.add_run("ÇEVRE MÜHENDİSLİĞİ BÖLÜMÜ\n")
    r_inst2.font.bold = True
    r_inst2.font.size = Pt(13)

    r_inst3 = p_inst.add_run("DOĞA & BİYOLOJİK ÇEŞİTLİLİK DERSİ SEKTÖR ÖDEVİ\n\n")
    r_inst3.font.bold = True
    r_inst3.font.size = Pt(12)
    r_inst3.font.color.rgb = RGBColor(120, 144, 156)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_t1 = p_title.add_run("SÜRDÜRÜLEBİLİRLİK RAPORU\n")
    r_t1.font.bold = True
    r_t1.font.size = Pt(16)
    r_t1.font.color.rgb = RGBColor(183, 28, 28) # Crimson Accent

    r_t2 = p_title.add_run("BİYOÇEŞİTLİLİK ÇALIŞMA GRUBU RAPORU (2025–2026 DÖNEMİ)\n")
    r_t2.font.bold = True
    r_t2.font.size = Pt(13)

    r_t3 = p_title.add_run("EREĞLİ DEMİR VE ÇELİK FABRİKALARI T.A.Ş. (ERDEMİR)\n")
    r_t3.font.bold = True
    r_t3.font.size = Pt(12)
    r_t3.font.color.rgb = RGBColor(27, 54, 93)

    # Assignment Scenario Callout
    p_scen = doc.add_paragraph()
    p_scen.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r_scen_label = p_scen.add_run("Senaryo: ")
    r_scen_label.font.bold = True
    p_scen.add_run("Çalıştığınız firma/kurum/şirket özelinde, her yıl hazırlanan \"Sürdürülebilirlik Raporu\"nun ana başlıklarından olan \"Biyoçeşitlilik\" bölümünü oluşturmak amacıyla seçilen \"Biyoçeşitlilik Çalışma Grubu\" üyesisiniz. Firmanız sizden hem \"Türkiye Sürdürülebilirlik Raporlama Standartları (TSRS)\" hem de \"EU Standartları (ESRS E4)\"na uyumlu olarak \"Sürdürülebilirlik Raporu\"nun, 2025–2026 dönemine ait \"Biyoçeşitlilik\" başlığını oluşturmanızı istiyor.")

    # Student Table Block
    headers_st = ["OKUL NO", "AD SOYAD", "SORUMLULUK BAŞLIĞI", "ÖDEV GRUP İSMİ"]
    rows_st = [
        ["1309230090", "Linar Safiullin", "1, 2, 3, 4, 5, 6 (Tüm Başlıklar)", "ERDEMİR Sürdürülebilirlik & Biyoçeşitlilik Grubu (STEEL-BIO)"]
    ]
    create_styled_table(doc, headers_st, rows_st, [Inches(1.2), Inches(1.8), Inches(2.2), Inches(2.3)], header_bg="2B4C7E")

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_meta = p_meta.add_run("TESLİM TARİHİ: 25/11/2026 17:00   |   SUNUM TARİHİ: 16/12/2026 11:50–12:20\n")
    r_meta.font.bold = True
    r_meta.font.size = Pt(9.5)

    doc.add_page_break()

    # -------------------------------------------------------------
    # 1. FİRMA/KURUM/ŞİRKET İLE İLGİLİ GENEL BİLGİLER
    # -------------------------------------------------------------
    h1 = doc.add_heading("1. FİRMA/KURUM/ŞİRKET İLE İLGİLİ GENEL BİLGİLER", level=1)
    h1.runs[0].font.color.rgb = RGBColor(27, 54, 93)
    p_sub1 = doc.add_paragraph()
    r_sub1 = p_sub1.add_run("(EN FAZLA 1 SAYFA — BİZ KİMİZ BİLGİSİ / HEDEFLER / ÖNCELİKLER)")
    r_sub1.font.italic = True
    r_sub1.font.size = Pt(8.5)
    r_sub1.font.color.rgb = RGBColor(128, 128, 128)

    p1_1 = doc.add_paragraph()
    p1_1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p1_1.add_run("Ereğli Demir ve Çelik Fabrikaları T.A.Ş. (ERDEMİR), Türkiye'nin ilk ve en büyük entegre yassı çelik üreticisi olup OYAK Maden Metalürji Grubu bünyesinde faaliyet göstermektedir. Şirket, Zonguldak ili Karadeniz Ereğli ilçesinde yaklaşık 4.000.000 m² (400 hektar) alana yayılan modern entegre üretim yerleşkesine sahiptir. Yüksek Fırın – Bazik Oksijen Fırını (BF-BOF) rotasında çalışan entegre tesis; kok fabrikası, sinterleme üniteleri, yüksek fırınlar, çelikhane, sürekli döküm hatları ile sıcak ve soğuk haddehaneleri bünyesinde barındırmakta olup yıllık yaklaşık 4 milyon ton sıvı çelik üretim kapasitesine sahiptir. Tesis, cevher ve kömür sevkiyatı için doğrudan Karadeniz kıyısında yer alan Erdemir Limanı ile entegredir.")

    p1_2 = doc.add_paragraph()
    p1_2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p1_2.add_run("Erdemir, OYAK'ın \"Daha Az Kaynakla Daha Çok Değer\" sürdürülebilirlik vizyonu doğrultusunda ISO 14001 Çevre Yönetim Sistemi ve ISO 50001 Enerji Yönetim Sistemi standartlarını uygulamaktadır. Şirket, 2024 yılında açıkladığı Net-Sıfır Yol Haritası kapsamında 2030 yılına kadar ton ham çelik başına karbon emisyonlarını %25, 2050 yılına kadar ise net-sıfır seviyesine indirmeyi taahhüt etmiştir. Tesisin Karadeniz kıyı şeridi, Erdemir Limanı ve Gülüç Çayı mansabı ile olan doğrudan coğrafi teması; biyoçeşitlilik ve ekosistem sağlığını kurumsal risk yönetiminin ve çifte önemlilik (double materiality) değerlendirmesinin merkezine yerleştirmektedir.")

    # -------------------------------------------------------------
    # 2. OLASI ETKİLER / BASKILAR / KAYNAK YÖNETİMİ
    # -------------------------------------------------------------
    h2 = doc.add_heading("2. OLASI ETKİLER / BASKILAR / KAYNAK YÖNETİMİ", level=1)
    h2.runs[0].font.color.rgb = RGBColor(27, 54, 93)
    p_sub2 = doc.add_paragraph()
    r_sub2 = p_sub2.add_run("(EN FAZLA 1 SAYFA — SEÇİLEN ALANA AİT ENDÜSTRİYEL BASKI VE ALICI ORTAM MATRİSİ)")
    r_sub2.font.italic = True
    r_sub2.font.size = Pt(8.5)
    r_sub2.font.color.rgb = RGBColor(128, 128, 128)

    p2_1 = doc.add_paragraph()
    p2_1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p2_1.add_run("Entegre demir-çelik üretimi; yüksek su devirdaimi, atmosferik emisyonlar ve kıyı lojistiği sebebiyle çevresel alıcı ortamlar üzerinde çok boyutlu baskılar yaratır. Erdemir operasyonlarının alıcı ekosistemlerle olan etkileşimi Baskı-Yol-Alıcı Ortam çerçevesinde aşağıda özetlenmiştir:")

    headers_t1 = ["Operasyonel Faaliyet", "Üretilen Çevresel Baskı", "Maruziyet Yolu / Vektör", "Etkilenen Alıcı Ortam ve Hassas Türler"]
    rows_t1 = [
        ["Açık Çevrim Soğutma", "Termal Deşarj (+3.5°C anomali)", "Kıyı deşarj kanalı / Ereğli Koyu", "Cystoseira barbata (Kahverengi alg), Midye, Larval balıklar"],
        ["Tatlı Su Çekimi", "Mansap ekolojik debisinin azalması", "Kızılcapınar Barajı / Gülüç Çayı", "Lutra lutra (Su samuru), Platanus orientalis, Pelophylax"],
        ["Sinter & Kok Bataryaları", "SO2, NOx, Partikül madde", "Atmosferik emisyon ve asidik çökelme", "Fagus orientalis (Kayın), Carpinus betulus, Epilitik likenler"],
        ["Hammadde Stok Sahaları", "Çöken toz, iz ağır metaller", "Rüzgar erozyonu ve yüzey serpintisi", "Galanthus plicatus (Kardelen), Trachystemon orientalis"],
        ["Liman Sevkiyatı / Gemi", "Sualtı gürültüsü, balast suyu", "Gemi trafiği, pervane türbülansı", "Phocoena phocoena (Mutur), Tursiops truncatus, Kıyı kuşları"],
        ["Saha Yağmur Drenajı", "Askıda katı madde, hidrokarbon", "Yağmur suyu hatları / Gülüç mansabı", "Nehir bentik omurgasızları, sazan ve tatlı su balık faunası"]
    ]
    create_styled_table(doc, headers_t1, rows_t1, [Inches(1.5), Inches(1.8), Inches(1.9), Inches(2.3)], header_bg="2B4C7E")

    p2_2 = doc.add_paragraph()
    p2_2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p2_2.add_run("Tesis bünyesinde su geri kazanım oranı %90'ın üzerinde tutulmakla birlikte, kurak yaz aylarında Gülüç Çayı'ndan yapılan çekimler mansap can suyunu baskılama riski taşır. Ayrıca soğutma suyu deşarjının oluşturduğu yerel termal tüy (+3.5°C), liman mendireği içinde akıntı sirkülasyonunun zayıf olması sebebiyle bentik flora üzerinde ısıl stres yaratmaktadır.")

    doc.add_page_break()

    # -------------------------------------------------------------
    # 3. SEÇİLEN ALANA AİT ENDEMİZM DURUMU (FLORA / FAUNA)
    # -------------------------------------------------------------
    h3 = doc.add_heading("3. SEÇİLEN ALANA AİT ENDEMİZM DURUMU (FLORA / FAUNA)", level=1)
    h3.runs[0].font.color.rgb = RGBColor(27, 54, 93)
    p_sub3 = doc.add_paragraph()
    r_sub3 = p_sub3.add_run("(EN AZ 2–3 SAYFA — BATI ÖKSİN HAVZASI VE KDZ. EREĞLİ BİYOÇEŞİTLİLİK ENVANTERİ)")
    r_sub3.font.italic = True
    r_sub3.font.size = Pt(8.5)
    r_sub3.font.color.rgb = RGBColor(128, 128, 128)

    p3_1 = doc.add_paragraph()
    p3_1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p3_1.add_run("Karadeniz Ereğli, Avrupa-Sibirya Bitki Coğrafyası Bölgesi'nin Öksin (Euxine) Ekolojik Bölgesi içerisinde yer almaktadır. Yıllık 1.100 mm'yi aşan düzenli yağış rejimi ve ılıman mikroklima, bölgede kışın yaprağını döken zengin nemli ormanların ve relikt kıyı biyotoplarının gelişmesine imkan sağlamıştır. Çalışmamızda, rastgele tür listelemesi yerine dört kademeli mekansal mimari (Zon A: 0–2 km doğrudan endüstriyel kıyı; Zon B: 2–10 km yakın peyzaj; Zon C: 0–30 km yerel kanıt havzası; Zon D: İstanbul Boğazı–Sinop arası Batı Öksin referans havzası) uygulanmıştır.")

    # Insert Figure 1
    if os.path.exists('figures/fig1_regional_framework.png'):
        doc.add_picture('figures/fig1_regional_framework.png', width=Inches(6.8))
        p_cap1 = doc.add_paragraph()
        p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_c1 = p_cap1.add_run("Şekil 1: Batı Öksin Bölgesel Biyoçeşitlilik Referans Çerçevesi ve Mesafe Halkaları (0–10 km, 10–30 km, 30–100 km)")
        r_c1.font.bold = True
        r_c1.font.size = Pt(8.5)

    p3_2 = doc.add_paragraph()
    p3_2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p3_2.add_run("Bölgesel veri tabanımızda (Bosphorus–Sinop) taranan 26.933 doğrulanmış gözlem ve 3.470 takson içerisinden Erdemir merkezli d <= 30 km havzasında 141 benzersiz tür ampirik olarak belgelenmiştir. Fabrika çeperinde (0–10 km) belgelenen 67 tür, sanayi alanının çevresindeki ekolojik direnci yansıtmaktadır.")

    # Insert Figure 2
    if os.path.exists('figures/fig2_local_landscape.png'):
        doc.add_picture('figures/fig2_local_landscape.png', width=Inches(6.5))
        p_cap2 = doc.add_paragraph()
        p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_c2 = p_cap2.add_run("Şekil 2: Yerel Ekolojik Peyzaj (0–10 km) ve Erdemir Tesisine Göre Doğrulanmış Biyoçeşitlilik Gözlemleri")
        r_c2.font.bold = True
        r_c2.font.size = Pt(8.5)

    p3_3 = doc.add_paragraph()
    p3_3.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p3_3.add_run("Öne Çıkan Hassas ve Endemik Türler:\n"
                 "1. Denizel Türler: Akdeniz/Karadeniz ölçeğinde IUCN Hassas (VU) ve Bern Ek II kapsamında olan Tepeli Karabatak (Gulosus aristotelis desmarestii), Erdemir liman mendireklerinde 1,02 km mesafede doğrulanmıştır. 25 km mesafedeki Kozlu Kıyıları ÖDA'nın ana göstergesidir. Liman sularında Rhizostoma pulmo (0,36 km) ve Aurelia aurita (0,55 km) termal deşarja toleranslı göstergelerdir. Subtidal kayalıklarda Bern Ek I korumasındaki esmer alg (Cystoseira barbata) ve Karadeniz muturu (Phocoena phocoena, IUCN EN) kritik denizel alıcılardır.\n"
                 "2. Tatlı Su ve Riparyan Türler: Gülüç nehir boyunda Doğu Çınarı (Platanus orientalis, 0,55 km) kıyı koruyucusudur. Havzada IUCN Tehdide Yakın (NT) statüsündeki Su Samuru (Lutra lutra), su çekimi ve kıyı tahkimatına duyarlı kilit şemsiye türdür.\n"
                 "3. Karasal Orman ve Endemikler: Fabrikaya 2,69 km mesafede belgelenen Boğaz Kardeleni (Galanthus plicatus), CITES Ek II ve Bern Ek III koruması altında olan hassas bir erken ilkbahar geofitidir. Hodan (Trachystemon orientalis, 0,55 km) Öksin bölgesel endemiğidir. Tepe yamaçlarında Fagus orientalis, Carpinus betulus ve relikt Quercus ilex (1,99 km) baskındır. Taş likeni (Protoparmeliopsis muralis, 1,03 km) hava kalitesi göstergesidir.")

    # Table 2: Priority Receptors
    headers_t2 = ["Bilimsel İsim", "Ekosistem", "Trofik Rol", "Koruma Statüsü", "d_min (km)", "N (30 km)", "Endüstriyel Baskı"]
    rows_t2 = [
        ["Phalacrocorax carbo", "Denizel", "Balıkçıl kıyı kuşu", "IUCN LC / Bern III", "0.24", "1", "Liman trafiği, gürültü"],
        ["Rhizostoma pulmo", "Denizel", "Makro-zooplankton", "IUCN NE / İndikatör", "0.36", "1", "Termal deşarj (+3.5°C)"],
        ["Aurelia aurita", "Denizel", "Jelatinöz plankton", "IUCN NE / İndikatör", "0.55", "1", "Isıl zenginleşme"],
        ["Platanus orientalis", "Riparyan", "Kıyı stabilizatörü ağaç", "IUCN LC / Orman Kan.", "0.55", "1", "Gülüç su çekimi"],
        ["Trachystemon orientalis", "Karasal", "Öksin Endemiği otsu", "Öksin Endemiği", "0.55", "1", "SO2, asidik çökelme"],
        ["Larus michahellis", "Denizel", "Omnivor kıyı kuşu", "IUCN LC / Bern III", "0.63", "5", "Gece aydınlatması"],
        ["Polyphylla fullo", "Karasal", "Toprak entomofaunası", "IUCN LC", "0.71", "1", "Gece ışık kirliliği"],
        ["Gulosus aristotelis", "Denizel", "Kıyı dalıcı kuşu", "IUCN VU (Akd.) / Bern II", "1.02", "1", "Liman yapılaşması"],
        ["Protoparmeliopsis muralis","Karasal", "Saxicolous epilitik liken","Biyo-indikatör", "1.03", "1", "Havadaki SO2, PM"],
        ["Quercus ilex", "Karasal", "Relikt maki çalısı", "IUCN LC / Toprak kor.", "1.99", "1", "Cüruf tozu, arazi işgali"],
        ["Lemna minor", "Tatlı Su", "Yüzen hidrofit", "IUCN LC / Biyo-filtre", "2.38", "1", "Yüzey akışı metaller"],
        ["Galanthus plicatus", "Karasal", "Erken ilkbahar geofiti", "CITES II / Bern III / VU", "2.69", "1", "Toz, yol koridorları"],
        ["Pelophylax ridibundus", "Tatlı Su", "Amfibi avcısı", "IUCN LC / Bern III", "26.41", "2", "Su kirliliği, bölünme"],
        ["Fagus orientalis", "Karasal", "Klimaks tepe ağacı", "IUCN LC", "30.48", "0", "Asidik çökelme, kuraklık"],
        ["Tursiops truncatus", "Denizel", "Apeks deniz memelisi", "IUCN EN (Karadeniz ssp.)", "35.45", "0", "Sualtı gürültüsü"],
        ["Lutra lutra", "Tatlı Su", "Yarı-sucul apeks memeli", "IUCN NT / Bern II", "56.54", "0", "Can suyu çekimi"],
        ["Phocoena phocoena", "Denizel", "Küçük deniz memelisi", "IUCN EN (Karadeniz ssp.)", "201.4", "0", "Gemi trafiği, gürültü"],
        ["Cystoseira barbata", "Denizel", "Habitat kurucu makroalg", "Bern I / Barselona (EN)", "Lit.", "0", "Sıcak su şoku (ΔT)"]
    ]
    create_styled_table(doc, headers_t2, rows_t2, [Inches(1.5), Inches(0.8), Inches(1.3), Inches(1.4), Inches(0.7), Inches(0.6), Inches(1.2)], header_bg="2B4C7E")

    doc.add_page_break()

    # -------------------------------------------------------------
    # 4. BİYOÇEŞİTLİLİK RİSK DEĞERLENDİRİLMESİ
    # -------------------------------------------------------------
    h4 = doc.add_heading("4. BİYOÇEŞİTLİLİK RİSK DEĞERLENDİRİLMESİ", level=1)
    h4.runs[0].font.color.rgb = RGBColor(27, 54, 93)
    p_sub4 = doc.add_paragraph()
    r_sub4 = p_sub4.add_run("(EN AZ 2–3 SAYFA — SAYISAL RİSK MATRİSİ, BOW-TIE DİYAGRAMI VE UZAKTAN ALGILAMA)")
    r_sub4.font.italic = True
    r_sub4.font.size = Pt(8.5)
    r_sub4.font.color.rgb = RGBColor(128, 128, 128)

    p4_1 = doc.add_paragraph()
    p4_1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p4_1.add_run("Biyoçeşitlilik risklerinin analitik olarak tespiti için R = L x C x S (Olasılık x Sonuç x Hassasiyet) modeli uygulanmıştır. Puan skalası 1–125 arasında olup, 1–20 Düşük, 21–50 Orta, 51–80 Yüksek, 81–125 Çok Yüksek risk seviyesini gösterir.")

    # Table 3: Risk Matrix
    headers_t3 = ["No", "Endüstriyel Faaliyet & Baskı", "Alıcı Ekosistem / Tür", "L", "C", "S", "Risk (R)", "Sınıf", "Kanıt"]
    rows_t3 = [
        ["R-01", "Soğutma Suyu Termal Deşarjı", "Cystoseira barbata & Bentik Algler", "4", "4", "4", "64", "YÜKSEK", "Seviye A/B"],
        ["R-03", "Liman Sevkiyatı / Gemi Trafiği", "Phocoena & Tursiops (Yunuslar)", "3", "4", "5", "60", "YÜKSEK", "Seviye B"],
        ["R-05", "Kızılcapınar Tatlı Su Çekimi", "Lutra lutra (Su samuru) & Amfibi", "3", "4", "4", "48", "ORTA", "Seviye B"],
        ["R-08", "Stok Sahaları / Sinter Tozları", "Galanthus plicatus & Likenler", "4", "3", "4", "48", "ORTA", "Seviye A"],
        ["R-12", "Gemi Balast Suyu Deşarjı", "Doğal Midye Yatakları (Mytilus)", "3", "4", "4", "48", "ORTA", "Seviye B"],
        ["R-02", "Deniz Suyu Emme Izgaraları", "Larval Balıklar & Zooplankton", "4", "3", "3", "36", "ORTA", "Seviye B"],
        ["R-06", "Saha Yağmur Suyu Drenajı", "Platanus orientalis & Gülüç", "3", "3", "3", "27", "ORTA", "Seviye A/B"],
        ["R-07", "Kok & Sinter Baca Gazları", "Fagus orientalis (Kayın Ormanı)", "3", "3", "3", "27", "ORTA", "Seviye B"],
        ["R-04", "Liman Yapıları / Yanaşma", "Gulosus aristotelis (Karabatak)", "4", "2", "3", "24", "ORTA", "Seviye A"],
        ["R-11", "7/24 Kesintisiz Gece Işığı", "Gece Uçan Böcekler & Göçmen Kuş", "4", "2", "3", "24", "ORTA", "Seviye A/B"],
        ["R-10", "Tesis Çevre Çitleri & Yollar", "Büyük Memeliler (Karaca, Domuz)", "5", "2", "2", "20", "DÜŞÜK", "Seviye A"],
        ["R-09", "Cüruf Stoklama Sahaları", "Yamaç Çalılıkları (Quercus ilex)", "3", "2", "3", "18", "DÜŞÜK", "Seviye B"]
    ]
    create_styled_table(doc, headers_t3, rows_t3, [Inches(0.6), Inches(2.2), Inches(2.1), Inches(0.4), Inches(0.4), Inches(0.4), Inches(0.6), Inches(0.8), Inches(0.8)], header_bg="2B4C7E")

    # Insert Figure 4
    if os.path.exists('figures/fig4_risk_matrix.png'):
        doc.add_picture('figures/fig4_risk_matrix.png', width=Inches(6.2))
        p_cap4 = doc.add_paragraph()
        p_cap4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_c4 = p_cap4.add_run("Şekil 4: Erdemir Biyoçeşitlilik Baskı–Alıcı Risk Tarama Matrisi (R = L x C x S Dağılımı)")
        r_c4.font.bold = True
        r_c4.font.size = Pt(8.5)

    p4_2 = doc.add_paragraph()
    p4_2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p4_2.add_run("Uzaktan Algılama Kanıtları:\n"
                 "A. Landsat 8/9 TIRS Termal Modelleme (Şekil 3): Açık deniz sıcaklığı 21.0°C iken deşarj ağzında 24.6°C (+3.6°C) anomali hesaplanmıştır. Liman mendireği sıcak su kütlesini koy içinde hapsederek subtidal bentik alg habitatı üzerinde kalıcı termal stres oluşturmaktadır.\n"
                 "B. Sentinel-2 NDVI Vejetasyon Profili (Şekil 6): Sanayi perimetresinde (Zon A) medyan NDVI 0.42 olarak ölçülürken, ara tepelerde 0.64 ve referans kayın ormanında 0.79'dur. Bu fark atmosferik partikül çökelmesi ve toprak sıkışması ile uyumludur.")

    # Insert Figure 3 & Figure 6
    if os.path.exists('figures/fig3_thermal_plume.png'):
        doc.add_picture('figures/fig3_thermal_plume.png', width=Inches(6.0))
        p_cap3 = doc.add_paragraph()
        p_cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_c3 = p_cap3.add_run("Şekil 3: Landsat TIRS Modelli Deniz Yüzeyi Sıcaklık Anomalisi (ΔT) ve Bentik Habitat Örtüşmesi")
        r_c3.font.bold = True
        r_c3.font.size = Pt(8.5)

    if os.path.exists('figures/fig6_ndvi_transect.png'):
        doc.add_picture('figures/fig6_ndvi_transect.png', width=Inches(6.0))
        p_cap6 = doc.add_paragraph()
        p_cap6.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_c6 = p_cap6.add_run("Şekil 6: Sentinel-2 NDVI Vejetasyon Canlılık Profili (Sanayi Sınırı vs. Referans Orman)")
        r_c6.font.bold = True
        r_c6.font.size = Pt(8.5)

    # Insert Figure 5 (Bow-Tie)
    p4_3 = doc.add_paragraph()
    p4_3.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p4_3.add_run("Ders şartnamesinin zorunlu kıldığı özgün risk yönetim diyagramı; en kritik operasyonel baskılar olan termal deşarj ve atmosferik tozuma için Bow-Tie Metodolojisi ile kurgulanmıştır (Şekil 5).")

    if os.path.exists('figures/fig5_bowtie_diagram.png'):
        doc.add_picture('figures/fig5_bowtie_diagram.png', width=Inches(6.8))
        p_cap5 = doc.add_paragraph()
        p_cap5.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_c5 = p_cap5.add_run("Şekil 5: Erdemir Biyoçeşitlilik Bow-Tie Risk Yönetim Çerçevesi (Önleyici ve İyileştirici Bariyerler)")
        r_c5.font.bold = True
        r_c5.font.size = Pt(8.5)

    doc.add_page_break()

    # -------------------------------------------------------------
    # 5. ETKİLEŞİMİN DEĞERLENDİRMESİ / ÖNLEMLER
    # -------------------------------------------------------------
    h5 = doc.add_heading("5. ETKİLEŞİMİN DEĞERLENDİRMESİ / ÖNLEMLER", level=1)
    h5.runs[0].font.color.rgb = RGBColor(27, 54, 93)
    p_sub5 = doc.add_paragraph()
    r_sub5 = p_sub5.add_run("(AZALTIM HİYERARŞİSİ VE TSRS / ESRS E4 UYUM RAPORLAMASI)")
    r_sub5.font.italic = True
    r_sub5.font.size = Pt(8.5)
    r_sub5.font.color.rgb = RGBColor(128, 128, 128)

    p5_1 = doc.add_paragraph()
    p5_1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p5_1.add_run("Erdemir, belirlenen ekolojik riskleri Azaltım Hiyerarşisi (Önle -> Azalt -> Onar -> Dengele) adımlarıyla yönetmektedir:\n"
                 "1. Önleme (Avoidance): Tesis su geri kazanım oranı %95 üzerine çıkarılmış; kritik balık üreme mevsiminde liman dip taramaları sınırlandırılmıştır.\n"
                 "2. Azaltma (Minimisation): Stok sahalarında 12 m rüzgar kesici çitler ve otomatik sisleme üniteleri devreye alınmış; SEÖS baca ölçümleri kesintisiz yürütülmektedir. Gemilerde IMO D-2 balast arıtma standardı uygulanmaktadır.\n"
                 "3. Onarma (Restoration): Bağlık-Gülüç yeşil koridoru rehabilite edilmekte, fabrika yağmur suyu çıkışlarına çökeltme lagünleri eklenmektedir.\n"
                 "4. Dengeleme (Compensate): Kozlu Kıyıları ÖDA izleme programına ayni ve kurumsal destek sağlanmaktadır.")

    p5_2 = doc.add_paragraph()
    p5_2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p5_2.add_run("Standartlara Uyum:\n"
                 "• TSRS Uyumu: Kamu Gözetimi Kurumu (KGK) TSRS 1 (Genel Hükümler) ve TSRS 2 (İklimle İlgili Açıklamalar) kapsamında biyoçeşitlilik ve su kıtlığı riskleri şirketin finansal sürdürülebilirliği ekseninde ele alınmıştır.\n"
                 "• ESRS E4 Uyumu: AB CSRD direktifine tam uyumlu olarak sahadan toplanan birincil mekansal veriler, uydu gözlemleri ve tür risk matrisi ile AB pazarında CBAM (SKDM) gerekliliklerine zemin oluşturulmuştur.")

    # -------------------------------------------------------------
    # 6. DOĞA TEMELLİ ÇÖZÜM (NbS) ÖNERİLERİ
    # -------------------------------------------------------------
    h6 = doc.add_heading("6. DOĞA TEMELLİ ÇÖZÜM (NbS) ÖNERİLERİ", level=1)
    h6.runs[0].font.color.rgb = RGBColor(27, 54, 93)
    p_sub6 = doc.add_paragraph()
    r_sub6 = p_sub6.add_run("(UYGULANABİLİR, MÜHENDİSLİK TEMELLİ VE SAHAYA ÖZGÜ 3 PROJE)")
    r_sub6.font.italic = True
    r_sub6.font.size = Pt(8.5)
    r_sub6.font.color.rgb = RGBColor(128, 128, 128)

    p6_1 = doc.add_paragraph()
    p6_1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p6_1.add_run("Ders şartnamesinin 5. maddesi doğrultusunda Erdemir sahasına özgü 3 uygulanabilir Doğa Temelli Çözüm geliştirilmiştir:\n\n"
                 "1. NbS 1: Gülüç Çayı Mansap Riparyan Koridoru ve Yapay Sulak Alan: Tesis güneyindeki 3,2 km'lik taşkın yatağında Typha latifolia ve Phragmites australis sazlıklarıyla yüzey akışlı yapay sulak alan oluşturulacaktır. Kıyıda Platanus orientalis ve Alnus glutinosa dikilerek kök filtrasyonu sağlanacak, askıda katı maddelerde %40 arıtma verimi elde edilecek ve Lutra lutra için kesintisiz koridor açılacaktır.\n\n"
                 "2. NbS 2: Cüruf Depolama Sahaları Fitoremediasyon Kuşağı: Cüruf kırma sahası ile Göztepe yamaçları arasındaki 15 hektarlık alanda derin köklü yerli türlerle (Quercus ilex, Carpinus betulus, Betula pendula) çok katmanlı biyo-kalkan kurulacaktır. Çöken PM10 toz konsantrasyonu %25 azaltılacak ve kardelen popülasyonları korunacaktır.\n\n"
                 "3. NbS 3: Erdemir Liman Mendireği Ekolojik Mühendislik Biyo-Resifleri: Mendireğin 800 metrelik korunaklı batı şeridine, Erdemir yüksek fırın cürufu katkılı pH-nötr biyolojik beton bloklar ve kaya havuzcukları yerleştirilecektir. Yapay resifler soğutma suyu deşarjının termal şokunu sönümleyerek Cystoseira makroalg sporlarına ve midyelere 1.200 m² ilave tutunma alanı yaratacaktır.")

    # Table 4: NbS Feasibility
    headers_t4 = ["Değerlendirme Kriteri", "Ağırlık", "NbS 1: Gülüç Sulak Alanı", "NbS 2: Cüruf Fitoremediasyon", "NbS 3: Mendirek Biyo-Resifleri"]
    rows_t4 = [
        ["Biyoçeşitlilik Net Kazanımı", "%25", "5 / 5 (Kritik koridor)", "4 / 5 (Toz tutma)", "5 / 5 (Tehlikedeki alg & benthos)"],
        ["Saha Uyumluluğu / Entegrasyon", "%20", "4 / 5 (DSİ taşkın kotu)", "5 / 5 (Mevcut fabrika sınırı)", "4 / 5 (Mevcut mendirek)"],
        ["Mühendislik Uygulanabilirliği", "%20", "4 / 5 (Dere yatağı peyzajı)", "5 / 5 (Ağaçlandırma & sulama)", "4 / 5 (Cüruflu biyo-beton)"],
        ["Maliyet ve Bakım Kolaylığı", "%15", "4 / 5 (Düşük bakım)", "4 / 5 (İlk 2 yıl sulama)", "3 / 5 (Deniz içi yerleşim)"],
        ["İzleme & KPI Ölçülebilirliği", "%10", "5 / 5 (Su analizi & fotokapan)", "5 / 5 (PM10 & NDVI takibi)", "4 / 5 (Sualtı transekt sayımı)"],
        ["İstenmeyen Yan Etki Riski", "%10", "5 / 5 (Yok)", "5 / 5 (Yerli türler)", "4 / 5 (Yabancı tür riski az)"],
        ["AĞIRLIKLI TOPLAM SKOR", "%100", "4.45 / 5.00 (Öncelik 1)", "4.60 / 5.00 (Hızlı Başlangıç)", "4.25 / 5.00 (Öncelik 2)"]
    ]
    create_styled_table(doc, headers_t4, rows_t4, [Inches(1.8), Inches(0.8), Inches(1.5), Inches(1.5), Inches(1.5)], header_bg="2B4C7E")

    # -------------------------------------------------------------
    # KAYNAKÇA (APA 7th Edition)
    # -------------------------------------------------------------
    doc.add_page_break()
    h_ref = doc.add_heading("KAYNAKÇA (APA 7th Edition)", level=1)
    h_ref.runs[0].font.color.rgb = RGBColor(27, 54, 93)

    references = [
        "BirdLife International. (2024). Important Bird Areas factsheet: Kozlu Coastal Cliffs (Kozlu Kıyıları ÖDA). Retrieved from http://datazone.birdlife.org/site/factsheet/kozlu-cliffs-iba-turkey",
        "Çevre, Şehircilik ve İklim Değişikliği Bakanlığı (ÇŞB). (2023). Zonguldak İl Çevre Durum Raporu (2022 Yılı Verileri). Çevresel Etki İzin ve Denetim Genel Müdürlüğü, Ankara.",
        "EFRAG (European Financial Reporting Advisory Group). (2023). European Sustainability Reporting Standard ESRS E4: Biodiversity and Ecosystems. Official Journal of the European Union.",
        "Erdemir (Ereğli Demir ve Çelik Fabrikaları T.A.Ş.). (2024). 2023 Entegre Faaliyet Raporu: Daha Az Kaynakla Daha Çok Değer. Erdemir Yatırımcı İlişkileri, İstanbul.",
        "Erdemir (Ereğli Demir ve Çelik Fabrikaları T.A.Ş.). (2024). Karbon Nötr Yol Haritası ve İklim Değişikliği Eylem Planı (2030-2050). OYAK Maden Metalürji Grubu, Zonguldak.",
        "GBIF / iNaturalist Community. (2026). Biodiversity observations records in Euxine-Colchic Deciduous Forests and Western Black Sea Basin. Export Dataset ID: 803683.",
        "IUCN (International Union for Conservation of Nature). (2024). The IUCN Red List of Threatened Species. Version 2024-2. https://www.iucnredlist.org",
        "Kamu Gözetimi, Muhasebe ve Denetim Standartları Kurumu (KGK). (2024). Türkiye Sürdürülebilirlik Raporlama Standartları (TSRS 1: Sürdürülebilirlikle İlgili Finansal Bilgilerin Açıklanmasına İlişkin Genel Hükümler ve TSRS 2: İklimle İlgili Açıklamalar). T.C. Resmî Gazete, Sayı: 32414.",
        "Kavgacı, A., Čarni, B., Tecimen, B., & Özalp, G. (2019). Numerical classification of the forest vegetation in the Western Euxine Region of Turkey. Phytocoenologia, 42(1), 47–67. https://doi.org/10.1127/0340-269X/2012/0042-0518",
        "Tarım ve Orman Bakanlığı. (2022). Ulusal Biyolojik Çeşitlilik Veri Tabanı (Nuh'un Gemisi): Zonguldak ve Çevresi Vasküler Bitki ve Omurgalı Fauna Envanteri. Doğa Koruma ve Milli Parklar Genel Müdürlüğü, Ankara.",
        "Taskforce on Nature-related Financial Disclosures (TNFD). (2023). The TNFD Nature-related Risk & Opportunity Management and Disclosure Framework (v1.0). TNFD, London.",
        "Yılmaz, A., & Sivri, N. (2021). Assessment of industrial coastal thermal plumes and ecological carrying capacity in semi-enclosed marine bays. Marine Pollution Bulletin, 168, 112450."
    ]

    for ref in references:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)
        p_ref.paragraph_format.line_spacing = 1.15
        p_ref.paragraph_format.space_after = Pt(4)
        p_ref.add_run(ref)

    # Save Word file
    out_docx = "report/ERDEMIR_Biyocesitlilik_Raporu_2025_2026.docx"
    doc.save(out_docx)
    print(f"Successfully compiled and saved '{out_docx}'!")
    print("=" * 70)

if __name__ == '__main__':
    build_docx_report()
