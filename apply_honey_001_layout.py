#!/usr/bin/env python3
import os
import re
import html as htmlmod
from pathlib import Path

REF = Path("honey-001/honey-001.html")
if not REF.exists():
    raise SystemExit("honey-001/honey-001.html not found")

ref_html = REF.read_text(encoding="utf-8")

style_m = re.search(r"<style>(.*?)</style>", ref_html, re.S)
CSS = style_m.group(1) if style_m else ""

script_m = re.search(r"<script>(.*?)</script>", ref_html, re.S)
SCRIPT = script_m.group(1) if script_m else ""

SPEC_TITLES = [
    "نوع السلالة",
    "عمر الملكة",
    "لون الملكة",
    "تاريخ تلقيح الملكة",
    "حالة التلقيح",
    "الموقع الحالي",
    "آخر موقع تم النقل منه",
    "مصدر الرحيق",
    "نوع العسل",
    "الوزن",
    "اللون",
    "الإنتاج"
]

ALIASES = {
    "نوع السلالة": "نوع السلالة",
    "Queen Breed": "نوع السلالة",
    "Breed": "نوع السلالة",
    "Queen Age": "عمر الملكة",
    "Queen Color": "لون الملكة",
    "Queen Mating Date": "تاريخ تلقيح الملكة",
    "Mating Status": "حالة التلقيح",
    "Current Location": "الموقع الحالي",
    "Previous Location": "آخر موقع تم النقل منه",
    "Nectar Source": "مصدر الرحيق",
    "Honey Type": "نوع العسل",
    "Flavor Profile": "نوع العسل",
    "Weight": "الوزن",
    "Net Weight": "الوزن",
    "Color": "اللون",
    "Production": "الإنتاج",
    "Origin": "الموقع الحالي"
}

META_LABELS = [
    "الموقع الحالي",
    "آخر موقع تم النقل منه",
    "تاريخ تلقيح الملكة",
    "لون الملكة"
]


def clean_text(s):
    s = re.sub(r"<br\s*/?>", " ", s or "")
    s = re.sub(r"<[^>]+>", "", s)
    return htmlmod.unescape(s).strip()


def get_by_id(html, id_):
    m = re.search(r'id="' + re.escape(id_) + r'"[^>]*>(.*?)</', html, re.S)
    return clean_text(m.group(1)) if m else ""


def extract_class_text(html, cls, tag):
    m = re.search(
        r'class="[^"]*\b' + re.escape(cls) + r'\b[^"]*"[^>]*>(.*?)</' + tag + r'>',
        html,
        re.S
    )
    return clean_text(m.group(1)) if m else ""


def extract_meta(block, label):
    pat = re.escape(label)
    m = re.search(
        r'<span class="label">\s*' + pat + r'\s*:?\s*</span>\s*<span[^>]*>(.*?)</span>',
        block,
        re.S
    )
    if not m:
        m = re.search(
            r'<span class="label">\s*' + pat + r'\s*:?\s*</span>\s*<span class="dots">(.*?)</span>',
            block,
            re.S
        )
    return clean_text(m.group(1)) if m else ""


def extract_images(html, num, name):
    imgs = []
    seen = set()

    for tag in re.findall(r"<img[^>]*>", html, re.I):
        cls = re.search(r'class="([^"]*)"', tag)
        if not cls or "honey-photo" not in cls.group(1):
            continue
        src_m = re.search(r'src="([^"]*)"', tag)
        alt_m = re.search(r'alt="([^"]*)"', tag)
        if not src_m:
            continue
        src = htmlmod.unescape(src_m.group(1))
        alt = htmlmod.unescape(alt_m.group(1)) if alt_m else name
        if src and src not in seen:
            seen.add(src)
            imgs.append((src, alt))

    if not imgs:
        imgs.append((f"honey-{num}.jpg", f"ملكة نحل العسل — خلية رقم {num}"))

    return imgs


def extract_specs(html):
    pairs = re.findall(
        r'<div class="[^"]*spec-box[^"]*"[^>]*>\s*<dt>(.*?)</dt>\s*<dd>(.*?)</dd>\s*</div>',
        html,
        re.S
    )
    by_title = {}
    ordered_dds = []

    for dt_raw, dd_raw in pairs:
        dt = clean_text(dt_raw)
        dd = clean_text(dd_raw)
        ordered_dds.append(dd)
        canonical = ALIASES.get(dt, dt)
        if canonical in SPEC_TITLES:
            by_title[canonical] = dd

    values = []
    for idx, title in enumerate(SPEC_TITLES):
        if title in by_title:
            values.append(by_title[title])
        elif not by_title and idx < len(ordered_dds):
            values.append(ordered_dds[idx])
        else:
            values.append("")
    return values


def extract_schedule_pages(html):
    sections = re.findall(
        r'<section[^>]*class="[^"]*schedule-page[^"]*"[^>]*>(.*?)</section>',
        html,
        re.S
    )
    pages = []

    for sec in sections:
        meta = {lab: extract_meta(sec, lab) for lab in META_LABELS}
        rows = []

        tb = re.search(r"<tbody[^>]*>(.*?)</tbody>", sec, re.S)
        if tb:
            for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", tb.group(1), re.S):
                cells = re.findall(
                    r'<td[^>]*class="[^"]*body-cell[^"]*"[^>]*>(.*?)</td>',
                    tr,
                    re.S
                )
                if not cells:
                    cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)

                vals = [clean_text(c) for c in cells[:5]]
                while len(vals) < 5:
                    vals.append("")
                rows.append(vals)

        pages.append({"meta": meta, "rows": rows})

    return pages


def normalize_pages(pages):
    if not pages:
        return [{
            "meta": {lab: "" for lab in META_LABELS},
            "rows": [["", "", "", "", ""] for _ in range(12)]
        }]

    global_meta = {}
    for lab in META_LABELS:
        val = ""
        for p in pages:
            if p["meta"].get(lab):
                val = p["meta"][lab]
                break
        global_meta[lab] = val

    for p in pages:
        for lab in META_LABELS:
            if not p["meta"].get(lab):
                p["meta"][lab] = global_meta[lab]

    first = pages[0]
    kept = [first]

    for p in pages[1:]:
        has_row_data = any(any(cell.strip() for cell in row) for row in p["rows"])
        meta_diff = any(
            p["meta"].get(lab) != first["meta"].get(lab) for lab in META_LABELS
        )
        if has_row_data or meta_diff:
            kept.append(p)

    for p in kept:
        if not p["rows"]:
            p["rows"] = [["", "", "", "", ""] for _ in range(12)]

    return kept


def build_pages_html(pages, hive_num):
    out = []

    for idx, page in enumerate(pages):
        meta_html = "\n          ".join(
            f'<div><span class="label">{htmlmod.escape(lab)}:</span>'
            f'<span>{htmlmod.escape(page["meta"].get(lab, ""))}</span></div>'
            for lab in META_LABELS
        )

        rows_html = []
        for row in page["rows"]:
            cells = []
            for ci in range(5):
                val = htmlmod.escape(row[ci] if ci < len(row) else "")
                cls = "body-cell count-cell" if ci == 0 else "body-cell"
                cells.append(f'<td class="{cls}">{val}</td>')
            rows_html.append("<tr>" + "".join(cells) + "</tr>")

        if not rows_html:
            for _ in range(12):
                cells = "".join(
                    f'<td class="body-cell{" count-cell" if i == 0 else ""}"></td>'
                    for i in range(5)
                )
                rows_html.append(f"<tr>{cells}</tr>")

        rows_block = "\n              ".join(rows_html)

        out.append(f'''      <!-- PAGE {idx + 1} -->
      <section class="schedule-page">
        <h2 class="schedule-title">خلية رقم <span class="hive-num">{htmlmod.escape(hive_num)}</span></h2>
        <div class="schedule-meta">
          {meta_html}
        </div>
        <div class="schedule-table-wrap">
          <table class="schedule-table">
            <colgroup>
              <col class="col-count">
              <col class="col-date">
              <col class="col-frames">
              <col class="col-condition">
              <col class="col-signature">
            </colgroup>
            <thead>
              <tr>
                <th>العدد</th>
                <th>تاريخ الفحص</th>
                <th>عدد الإطارات</th>
                <th>الحالة</th>
                <th>توقيع النحال</th>
              </tr>
            </thead>
            <tbody>
              {rows_block}
            </tbody>
          </table>
        </div>
        <div class="schedule-page-num">صفحة رقم {idx + 1}</div>
      </section>''')

    return "\n\n".join(out)


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@TITLE@@</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@500;600;700;800&family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>@@CSS@@</style>
</head>
<body>

<header class="navbar">
  <div class="nav-inner">
    <a class="brand" href="../index.html">
      <img src="../Logo.jpg" alt="Golden Wax Honey">
      <div>
        <strong>عسل الشمع الذهبي</strong>
        <span>GOLDEN WAX HONEY</span>
      </div>
    </a>
    <a class="back-link" href="../index.html">← كل الأنواع</a>
  </div>
</header>

<main>
  <div class="breadcrumb">@@BREADCRUMB@@</div>

  <article class="product-card">
    <div class="header-row">
      <span class="id" id="field-id">@@ID@@</span>
      <span class="origin-badge" id="field-origin">@@ORIGIN@@</span>
    </div>

    <h1 id="field-name">@@NAME@@</h1>

    <div class="description-block" id="field-description">
      <div class="desc-header">
        <span class="desc-eyebrow">وصف الخلية</span>
        <h2 class="desc-title">@@DESC_TITLE@@</h2>
      </div>
      <p class="desc-lead">@@DESC_LEAD@@</p>
    </div>

    <div class="bee-showcase">
      <div class="bee-photo-wrap">
        <div class="bee-gallery" id="beeGallery">
          <div class="bee-gallery-track" id="beeGalleryTrack">
            @@IMAGES@@
          </div>
          <button type="button" class="gallery-arrow gallery-prev" id="beePrev" aria-label="الصورة السابقة" title="السابق">‹</button>
          <button type="button" class="gallery-arrow gallery-next" id="beeNext" aria-label="الصورة التالية" title="التالي">›</button>
          <span class="bee-gallery-count"></span>
        </div>
        <div class="bee-photo-caption">@@CAPTION@@</div>
      </div>

      <div class="spec-grid">
        @@SPEC_BOXES@@
      </div>
    </div>

    <!-- STATIC_QR_START -->
    <div class="static-qr-box">
      <img src="qr.png" alt="QR Code @@ID@@">
      <div>
        @@QR_TEXT@@
      </div>
    </div>
    <!-- STATIC_QR_END -->

  </article>

  <div class="schedule-header">
    <div class="schedule-header-top">
      <h2>سجل فحص الخلية</h2>
      <button class="schedule-print-btn" onclick="window.print()">طباعة السجل</button>
    </div>
    <div class="slider-controls">
      <button class="arrow-btn" id="nextBtn" aria-label="الصفحة التالية" title="التالي">→</button>
      <span class="page-counter" id="pageCounter">1 / @@PAGE_COUNT@@</span>
      <button class="arrow-btn" id="prevBtn" aria-label="الصفحة السابقة" title="السابق" disabled>←</button>
    </div>
  </div>

  <div class="slider-viewport">
    <div class="slider-track" id="sliderTrack">
@@PAGES@@
    </div>
  </div>
</main>

<footer class="site-footer">
  GOLDEN WAX HONEY · عسل الشمع الذهبي — @@FOOTER_NAME@@
</footer>

<script>
@@SCRIPT@@
</script>

</body>
</html>
"""


def process_file(path, num):
    raw = path.read_text(encoding="utf-8")

    title_m = re.search(r"<title>(.*?)</title>", raw, re.S)
    title = clean_text(title_m.group(1)) if title_m else f"{num} — عسل الشمع الذهبي"

    bread_m = re.search(r'<div class="breadcrumb">(.*?)</div>', raw, re.S)
    breadcrumb = clean_text(bread_m.group(1)) if bread_m else f"الصفحة الرئيسية / {num}"

    id_text = get_by_id(raw, "field-id") or f"GWH-{num}"
    origin_text = get_by_id(raw, "field-origin") or "الإمارات العربية المتحدة"
    name = get_by_id(raw, "field-name") or f"عسل {num}"

    desc_title = extract_class_text(raw, "desc-title", "h2") or name
    desc_lead = extract_class_text(raw, "desc-lead", "p")
    if not desc_lead:
        desc_lead = extract_class_text(raw, "description", "p")
    if not desc_lead:
        desc_lead = "عسل طبيعي فاخر من مناحلنا."

    spec_values = extract_specs(raw)

    images = extract_images(raw, num, name)

    caption = extract_class_text(raw, "bee-photo-caption", "div")
    if not caption:
        caption = "ملكة نحل العسل (Apis mellifera) — لون كهرماني ذهبي"

    hive_m = re.search(r'class="hive-num">(.*?)</span>', raw, re.S)
    hive_num = clean_text(hive_m.group(1)) if hive_m else num
    if not hive_num:
        hive_num = num

    pages = normalize_pages(extract_schedule_pages(raw))

    images_html = "\n            ".join(
        f'<img src="{htmlmod.escape(src, quote=True)}" '
        f'alt="{htmlmod.escape(alt, quote=True)}" class="honey-photo" '
        f'onerror="this.style.display=\'none\'">'
        for src, alt in images
    )

    spec_boxes_html = "\n        ".join(
        f'<div class="spec-box">\n          <dt>{htmlmod.escape(title)}</dt>\n          <dd>{htmlmod.escape(value)}</dd>\n        </div>'
        for title, value in zip(SPEC_TITLES, spec_values)
    )

    qr_text = f"{id_text} · {BASE}/honey-{num}/honey-{num}.html"
    pages_html = build_pages_html(pages, hive_num)

    out = HTML_TEMPLATE
    replacements = {
        "@@TITLE@@": htmlmod.escape(title),
        "@@CSS@@": CSS,
        "@@BREADCRUMB@@": htmlmod.escape(breadcrumb),
        "@@ID@@": htmlmod.escape(id_text),
        "@@ORIGIN@@": htmlmod.escape(origin_text),
        "@@NAME@@": htmlmod.escape(name),
        "@@DESC_TITLE@@": htmlmod.escape(desc_title),
        "@@DESC_LEAD@@": htmlmod.escape(desc_lead),
        "@@IMAGES@@": images_html,
        "@@CAPTION@@": htmlmod.escape(caption),
        "@@SPEC_BOXES@@": spec_boxes_html,
        "@@QR_TEXT@@": htmlmod.escape(qr_text),
        "@@PAGE_COUNT@@": str(len(pages)),
        "@@PAGES@@": pages_html,
        "@@FOOTER_NAME@@": htmlmod.escape(f"{name} ({id_text})"),
        "@@SCRIPT@@": SCRIPT,
    }

    for key, val in replacements.items():
        out = out.replace(key, val)

    path.write_text(out, encoding="utf-8")


BASE = "https://goldenwaxhoney.github.io/Golden-Wax-Honey"

for i in range(2, 101):
    num = f"{i:03d}"
    path = Path(f"honey-{num}/honey-{num}.html")
    if not path.exists():
        print("Missing:", path)
        continue
    process_file(path, num)
    print("Updated:", path)

print("Done: applied honey-001 layout to honey-002 … honey-100.")
print("honey-001 was kept untouched as the reference.")