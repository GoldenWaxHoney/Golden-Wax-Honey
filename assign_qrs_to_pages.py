import os
import re

BASE_URL = "https://goldenwaxhoney.github.io/Golden-Wax-Honey/"

for i in range(1, 101):
    num = f"{i:03d}"
    folder = f"honey-{num}"
    html_path = os.path.join(folder, f"honey-{num}.html")

    if not os.path.exists(html_path):
        print("Missing:", html_path)
        continue

    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Fix custom image: if honey-XXX.jpg exists, use it instead of photo.jpg
    custom_jpg = f"honey-{num}.jpg"
    if os.path.exists(os.path.join(folder, custom_jpg)):
        html = html.replace('src="photo.jpg"', f'src="{custom_jpg}"')

    url = f"{BASE_URL}honey-{num}/honey-{num}.html"

    qr_block = f"""    <!-- STATIC_QR_START -->
    <div class="static-qr-box" style="margin-top:22px;padding:16px;border:1px dashed var(--line);border-radius:14px;text-align:center;background:var(--ivory);">
      <img src="qr.png" alt="QR Code GWH-{num}" style="width:190px;height:190px;background:#fff;padding:8px;border-radius:10px;border:1px solid var(--line);">
      <div style="margin-top:8px;font-size:.78rem;color:var(--muted);direction:ltr;word-break:break-all;">
        GWH-{num} · {url}
      </div>
    </div>
    <!-- STATIC_QR_END -->
"""

    # Replace existing block if already present
    if "<!-- STATIC_QR_START -->" in html:
        html = re.sub(
            r"    <!-- STATIC_QR_START -->.*?<!-- STATIC_QR_END -->\n?",
            qr_block,
            html,
            flags=re.S
        )
    else:
        # Insert before the qr-note or before </article>
        if '<div class="qr-note">' in html:
            html = html.replace('<div class="qr-note">', qr_block + '\n    <div class="qr-note">')
        elif "</article>" in html:
            html = html.replace("</article>", qr_block + "\n  </article>")
        else:
            print("No insertion point found in", html_path)
            continue

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Assigned qr.png to {html_path} -> {url}")

print("Done: all honey pages now embed their saved QR code.")