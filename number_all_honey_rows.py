#!/usr/bin/env python3
import re
from pathlib import Path

def number_honey_page(path: Path) -> bool:
    html = path.read_text(encoding="utf-8")
    original = html

    counter = [0]  # global across schedule pages in this file

    def process_tbody(m):
        tbody_inner = m.group(1)

        def process_tr(tr_match):
            tr = tr_match.group(0)
            counter[0] += 1
            n = counter[0]

            td_match = re.search(r'(<td[^>]*>)(.*?)(</td>)', tr, re.S)
            if td_match:
                open_tag = td_match.group(1)

                if 'count-cell' not in open_tag:
                    if 'class="' in open_tag:
                        open_tag = open_tag.replace('class="', 'class="count-cell ', 1)
                    else:
                        open_tag = open_tag[:-1] + ' class="body-cell count-cell">'

                tr = (
                    tr[:td_match.start()]
                    + open_tag
                    + str(n)
                    + td_match.group(3)
                    + tr[td_match.end():]
                )
            return tr

        new_inner = re.sub(r'<tr[^>]*>.*?</tr>', process_tr, tbody_inner, flags=re.S)
        return '<tbody>' + new_inner + '</tbody>'

    html_new = re.sub(r'<tbody>(.*?)</tbody>', process_tbody, html, flags=re.S)

    if html_new != original:
        path.write_text(html_new, encoding="utf-8")
        return True
    return False


updated = 0
for i in range(1, 101):
    num = f"{i:03d}"
    p = Path(f"honey-{num}/honey-{num}.html")
    if not p.exists():
        print("Missing:", p)
        continue
    if number_honey_page(p):
        updated += 1
        print("Numbered:", p)
    else:
        print("Already numbered:", p)

print(f"\nDone. Updated {updated} files.")