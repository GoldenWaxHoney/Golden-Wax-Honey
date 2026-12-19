#!/usr/bin/env python3
import re
import html as htmlmod
from pathlib import Path

# Arabic honey names matching index.html
HONEY_NAMES = {
    "001": "عسل الأكاسيا",
    "002": "عسل البرسيم الحجازي",
    "003": "عسل اللوز",
    "004": "عسل زهر التفاح",
    "005": "عسل الأفوكادو",
    "006": "عسل الزيزفون",
    "007": "عسل التوت الأسود",
    "008": "عسل التوت الأزرق",
    "009": "عسل الحنطة السوداء",
    "010": "عسل الخروب",
    "011": "عسل الكستناء",
    "012": "عسل البرسيم",
    "013": "عسل زهر البن",
    "014": "عسل الهندباء",
    "015": "عسل الأوكالبتوس (الكينا)",
    "016": "عسل عشبة النار",
    "017": "عسل العصا الذهبية",
    "018": "عسل الخلنج",
    "019": "عسل العنبية البرية",
    "020": "عسل الجارا",
    "021": "عسل اللافندر (الخزامى)",
    "022": "عسل خشب الجلود",
    "023": "عسل زهر الزيزفون",
    "024": "عسل المكاديميا",
    "025": "عسل المانوكا",
    "026": "عسل المسكيت",
    "027": "عسل النعناع",
    "028": "عسل زهر البرتقال",
    "029": "عسل الأوريجانو (الزعتر البري)",
    "030": "عسل الصنوبر",
    "031": "عسل التوت الأحمر",
    "032": "عسل إكليل الجبل (الروزماري)",
    "033": "عسل المريمية",
    "034": "عسل القرطم",
    "035": "عسل الخشب الحامض",
    "036": "عسل الشوك النجمي",
    "037": "عسل عباد الشمس",
    "038": "عسل التوبيلو",
    "039": "عسل الزعتر",
    "040": "عسل الأزهار البرية",
    "041": "عسل الشيح",
    "042": "عسل زهر الصبار الساجوارو",
    "043": "عسل البلميط المنشاري",
    "044": "عسل التوت الثلجي",
    "045": "عسل التنوب",
    "046": "عسل البرسيم الحلو",
    "047": "عسل شجرة الشحم (التولو)",
    "048": "عسل الأثل (الطرفاء)",
    "049": "عسل صمغ تسمانيا",
    "050": "عسل البيقية",
    "051": "عسل المريمية البيضاء",
    "052": "عسل الكرز البري",
    "053": "عسل الألفية (اليارو)",
    "054": "عسل السدر",
    "055": "عسل النيم",
    "056": "عسل الجامون",
    "057": "عسل الليتشي",
    "058": "عسل المانجو",
    "059": "عسل الأناناس",
    "060": "عسل الموز",
    "061": "عسل جوز الهند",
    "062": "عسل زبد المرج",
    "063": "عسل الخردل",
    "064": "عسل بذور اللفت (الكانولا)",
    "065": "عسل القطن",
    "066": "عسل الحمضيات",
    "067": "عسل اللافندر (الخزامى)",
    "068": "عسل الزعتر",
    "069": "عسل الكستناء",
    "070": "عسل الخلنج",
    "071": "عسل التنوب الجبلي (الفير)",
    "072": "عسل الأكاسيا",
    "073": "عسل الزيزفون",
    "074": "عسل عباد الشمس",
    "075": "عسل عباد الشمس",
    "076": "عسل البرسيم",
    "077": "عسل الهندباء",
    "078": "عسل التوت الأحمر",
    "079": "عسل التوت الأسود",
    "080": "عسل الريحان",
    "081": "عسل زهر الليمون",
    "082": "عسل زهر البرتقال",
    "083": "عسل الكستناء",
    "084": "عسل الصنوبر",
    "085": "عسل الزعتر",
    "086": "عسل إكليل الجبل (الروزماري)",
    "087": "عسل الأوكالبتوس (الكينا)",
    "088": "عسل الأفوكادو",
    "089": "عسل الأولمو",
    "090": "عسل الغالبيري",
    "091": "عسل زهر البرتقال",
    "092": "عسل الحنطة السوداء",
    "093": "عسل البرسيم",
    "094": "عسل الأزهار البرية",
    "095": "عسل الرواريوا",
    "096": "عسل الكاماهي",
    "097": "عسل التاواري",
    "098": "عسل البلاك بَت",
    "099": "عسل السترينجي بارك",
    "100": "عسل الصمغ الأحمر"
}

ORIGIN = "الإمارات العربية المتحدة"

DEFAULT_DESC = (
    "عسل طبيعي فاخر أحادي المصدر من إنتاج مناحل عسل الشمع الذهبي في الإمارات العربية المتحدة. "
    "يتميز بنكهة زهرية ناعمة وقوام حريري ونقاء عالٍ، ويُعبأ خاماً غير مبستر مع بطاقة تتبع خاصة بكل خلية."
)

DEFAULT_META = {
    "الموقع الحالي": "منحل عسل الشمع الذهبي — الإمارات العربية المتحدة",
    "آخر موقع تم النقل منه": "مناحل الوادي الشمالي",
    "تاريخ تلقيح الملكة": "15 أبريل 2025",
    "لون الملكة": "بني ذهبي / كهرماني"
}

DEFAULT_CAPTION = "صورة توضيحية للخلية"

LATIN_RE = re.compile(r"[A-Za-z]")

ENGLISH_ORIGINS = {
    "Italy", "USA", "Romania", "Spain", "France", "Mexico", "Germany",
    "United Kingdom", "Canada", "Russia", "Portugal", "New Zealand",
    "Ethiopia", "Poland", "Australia", "Alaska", "Scotland", "Tasmania",
    "Hungary", "Hawaii", "Morocco", "Greece", "Turkey", "India",
    "Ukraine", "Mixed", "Jordan", "Japan", "Switzerland", "Yemen",
    "China", "Costa Rica", "Brazil", "Philippines", "Egypt", "Norway",
    "Slovakia", "Czechia", "Bulgaria", "Austria", "Serbia", "Chile",
    "Finland"
}


def has_latin(s: str) -> bool:
    return bool(LATIN_RE.search(s or ""))


def clean(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s or "")
    return htmlmod.unescape(s).strip()


def escape(s: str) -> str:
    return htmlmod.escape(s or "")


def update_file(path: Path, num: str) -> None:
    html = path.read_text(encoding="utf-8")
    name = HONEY_NAMES.get(num, f"عسل {num}")
    hid = f"GWH-{num}"
    esc_name = escape(name)

    # 1) Title
    html = re.sub(
        r"<title>.*?</title>",
        f"<title>{esc_name} ({hid}) — عسل الشمع الذهبي</title>",
        html, count=1, flags=re.S
    )

    # 2) Breadcrumb
    html = re.sub(
        r'<div class="breadcrumb">.*?</div>',
        f'<div class="breadcrumb">الصفحة الرئيسية / {hid} — {esc_name}</div>',
        html, count=1, flags=re.S
    )

    # 3) Field ID / Origin / Name
    html = re.sub(
        r'(id="field-id"[^>]*>).*?(</span>)',
        rf'\g<1>{hid}\g<2>',
        html, count=1, flags=re.S
    )
    html = re.sub(
        r'(id="field-origin"[^>]*>).*?(</span>)',
        rf'\g<1>{ORIGIN}\g<2>',
        html, count=1, flags=re.S
    )
    html = re.sub(
        r'(id="field-name"[^>]*>).*?(</h1>)',
        rf'\g<1>{esc_name}\g<2>',
        html, count=1, flags=re.S
    )

    # 4) Description title & lead
    html = re.sub(
        r'(<h2 class="desc-title">).*?(</h2>)',
        rf'\g<1>{esc_name}\g<2>',
        html, count=1, flags=re.S
    )

    def fix_desc_lead(m):
        current = clean(m.group(1))
        if not current or has_latin(current) or "Replace this text" in current:
            return f'<p class="desc-lead">{escape(DEFAULT_DESC)}</p>'
        return m.group(0)

    html = re.sub(
        r'<p class="desc-lead">(.*?)</p>',
        fix_desc_lead, html, count=1, flags=re.S
    )

    # 5) Caption
    def fix_caption(m):
        current = clean(m.group(1))
        if not current or has_latin(current):
            return f'<div class="bee-photo-caption">{DEFAULT_CAPTION}</div>'
        return m.group(0)

    html = re.sub(
        r'<div class="bee-photo-caption">(.*?)</div>',
        fix_caption, html, count=1, flags=re.S
    )

    # 6) Image alt attributes
    def fix_alt(m):
        alt = m.group(1)
        if not alt or has_latin(alt) or "photo.jpg" in alt:
            return f'alt="{escape(name)} — خلية رقم {num}"'
        return m.group(0)

    html = re.sub(r'alt="([^"]*)"', fix_alt, html)

    # 7) Spec boxes
    spec_defaults = {
        "نوع السلالة": "نحل العسل الأوروبي (Apis mellifera) — سلالة كرنيولي / إيطالي",
        "عمر الملكة": "12 شهراً (ملكة نشطة)",
        "لون الملكة": "بني ذهبي / كهرماني (كهرماني ذهبي)",
        "تاريخ تلقيح الملكة": "15 أبريل 2025",
        "حالة التلقيح": "ملقحة وبياضة نشطة",
        "الموقع الحالي": "منحل عسل الشمع الذهبي — الإمارات العربية المتحدة",
        "آخر موقع تم النقل منه": "مناحل الوادي الشمالي",
        "مصدر الرحيق": f"أزهار {name.replace('عسل ', '')}",
        "نوع العسل": "زهرية خفيفة، حلاوة ناعمة، قوام حريري",
        "الوزن": "500 جرام (برطمان زجاجي)",
        "اللون": "ذهبي فاتح شفاف",
        "الإنتاج": "دفعة خام غير مبسترة ومصفاة بدرجة خفيفة",
    }

    def spec_replace(m):
        dt = clean(m.group(1))
        dd = clean(m.group(2))
        if dt in spec_defaults:
            if (
                not dd
                or has_latin(dd)
                or dd in ENGLISH_ORIGINS
                or dd in ("Golden-Amber", "(Golden-Amber)")
            ):
                val = spec_defaults[dt]
            else:
                val = dd.replace("(Golden-Amber)", "(كهرماني ذهبي)")
            return (
                '<div class="spec-box">\n'
                f'          <dt>{dt}</dt>\n'
                f'          <dd>{escape(val)}</dd>\n'
                '        </div>'
            )
        return m.group(0)

    html = re.sub(
        r'<div class="spec-box">\s*<dt>(.*?)</dt>\s*<dd>(.*?)</dd>\s*</div>',
        spec_replace, html, flags=re.S
    )

    # 8) Hive number static (all occurrences)
    html = re.sub(
        r'(<span class="hive-num">).*?(</span>)',
        rf'\g<1>{num}\g<2>',
        html
    )

    # 9) Schedule title
    html = re.sub(
        r'<h2 class="schedule-title">.*?</h2>',
        f'<h2 class="schedule-title">خلية رقم <span class="hive-num">{num}</span></h2>',
        html, flags=re.S
    )

    # 10) Schedule meta values
    def meta_replace(m):
        label = clean(m.group(1))
        val = clean(m.group(2))
        if (not val or has_latin(val)) and label in DEFAULT_META:
            val = DEFAULT_META[label]
        return f'<div><span class="label">{label}:</span><span>{escape(val)}</span></div>'

    html = re.sub(
        r'<div><span class="label">(.*?):</span><span>(.*?)</span></div>',
        meta_replace, html
    )

    # 11) Footer
    html = re.sub(
        r'<footer class="site-footer">.*?</footer>',
        f'<footer class="site-footer">عسل الشمع الذهبي — {esc_name} ({hid})</footer>',
        html, count=1, flags=re.S
    )

    # 12) Static UI strings
    html = html.replace("← All Honeys", "← كل الأنواع")
    html = html.replace("سجل فحص الخلية ", "سجل فحص الخلية")

    path.write_text(html, encoding="utf-8")


def main():
    updated = 0
    missing = 0
    for i in range(1, 101):
        num = f"{i:03d}"
        p = Path(f"honey-{num}/honey-{num}.html")
        if not p.exists():
            print("Missing:", p)
            missing += 1
            continue
        update_file(p, num)
        updated += 1
        print("Updated Arabic:", p)
    print(f"Done: {updated} honey pages converted to Arabic, {missing} missing.")


if __name__ == "__main__":
    main()