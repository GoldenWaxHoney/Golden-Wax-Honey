import os
import shutil

for i in range(1, 101):
    num = f"{i:03d}"
    src = f"honey-{num}.html"
    folder = f"honey-{num}"
    dest = os.path.join(folder, f"honey-{num}.html")

    os.makedirs(folder, exist_ok=True)

    if os.path.exists(src):
        content = open(src, encoding="utf-8").read()
        is_redirect = 'http-equiv="refresh"' in content

        if not is_redirect:
            shutil.move(src, dest)
        elif not os.path.exists(dest):
            shutil.copy(src, dest)

    # Root redirect so metal QR codes keep working
    redirect = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta http-equiv="refresh" content="0; url=honey-{num}/honey-{num}.html">
  <link rel="canonical" href="honey-{num}/honey-{num}.html">
  <title>Redirecting...</title>
</head>
<body>
  <p>Redirecting to <a href="honey-{num}/honey-{num}.html">Honey {num}</a>...</p>
</body>
</html>"""

    with open(src, "w", encoding="utf-8") as f:
        f.write(redirect)

print("Done: moved 100 honey pages into honey-XXX/honey-XXX.html with root redirects.")