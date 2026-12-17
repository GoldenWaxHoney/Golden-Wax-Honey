import os
import re

NEW_COLGROUP = """<colgroup>
              <col class="col-count">
              <col class="col-date">
              <col class="col-frames">
              <col class="col-condition">
              <col class="col-signature">
            </colgroup>"""

NEW_THEAD = """<thead>
              <tr>
                <th>العدد</th>
                <th>تاريخ الفحص</th>
                <th>عدد الإطارات</th>
                <th>الحالة</th>
                <th>توقيع النحال</th>
              </tr>
            </thead>"""

ROW = "              <tr><td class=\"body-cell\"></td><td class=\"body-cell\"></td><td class=\"body-cell\"></td><td class=\"body-cell\"></td><td class=\"body-cell\"></td></tr>"
NEW_TBODY = "<tbody>\n" + "\n".join([ROW] * 12) + "\n            </tbody>"

OVERRIDE_CSS = """<style id="schedule-split-override">
.schedule-table col.col-count{width:8%;}
.schedule-table col.col-date{width:18%;}
.schedule-table col.col-frames{width:18%;}
.schedule-table col.col-condition{width:28%;}
.schedule-table col.col-signature{width:28%;}
.schedule-table tbody{height:calc(100% - 46px);}
.schedule-table tbody tr{height:auto;}
.schedule-table td.body-cell{
  border:1px solid #333;
  height:auto;
  vertical-align:top;
  padding:6px 8px;
  font-size:.85rem;
}
</style>"""

for i in range(1, 101):
    num = f"{i:03d}"
    path = f"honey-{num}/honey-{num}.html"
    if not os.path.exists(path):
        print("Missing:", path)
        continue

    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    # 1) Update or add CSS override in <head>
    if 'id="schedule-split-override"' in html:
        html = re.sub(
            r'<style id="schedule-split-override">.*?</style>',
            OVERRIDE_CSS,
            html,
            flags=re.S
        )
    else:
        html = html.replace("</head>", OVERRIDE_CSS + "\n</head>")

    # 2) Replace colgroup, thead, tbody in every schedule table
    html, c1 = re.subn(r"<colgroup>.*?</colgroup>", NEW_COLGROUP, html, flags=re.S)
    html, c2 = re.subn(r"<thead>.*?</thead>", NEW_THEAD, html, flags=re.S)
    html, c3 = re.subn(r"<tbody>.*?</tbody>", NEW_TBODY, html, flags=re.S)

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Updated {path} — colgroup:{c1}, thead:{c2}, tbody:{c3}")

print("Done: split 'الحالة وتوقيع النحال' into two columns on all 100 pages.")