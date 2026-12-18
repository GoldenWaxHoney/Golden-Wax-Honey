import os
import re

with open("honey-template.html", "r", encoding="utf-8") as f:
    tpl = f.read()

# Extract main <style> from template
m = re.search(r"<style>.*?</style>", tpl, flags=re.S)
if not m:
    raise SystemExit("No <style> block found in honey-template.html")

new_style = m.group(0)

for i in range(1, 101):
    num = f"{i:03d}"
    path = f"honey-{num}/honey-{num}.html"
    if not os.path.exists(path):
        print("Missing:", path)
        continue

    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    # Replace the FIRST <style>...</style> block
    html, count = re.subn(r"<style>.*?</style>", new_style, html, count=1, flags=re.S)

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Updated CSS in {path} (replaced {count})")

print("Done: CSS synced to all 100 pages.")