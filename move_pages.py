import os
import shutil

for i in range(1, 101):
    num = f"{i:03d}"
    src = f"honey-{num}.html"
    folder = f"honey-{num}"
    dest = os.path.join(folder, "index.html")

    os.makedirs(folder, exist_ok=True)

    if os.path.exists(src):
        content = open(src, encoding="utf-8").read()
        is_redirect = 'http-equiv="refresh"' in content

        if not is_redirect:
            # Move the real honey page into its folder
            shutil.move(src, dest)
        elif not os.path.exists(dest):
            # Safety fallback if folder page is missing
            shutil.copy(src, dest)

    # Always keep/overwrite the root redirect so metal QR codes never break
    redirect = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta http-equiv="refresh" content="0; url=honey-{num}/index.html">
  <link rel="canonical" href="honey-{num}/index.html">
  <title>Redirecting...</title>
</head>
<body>
  <p>Redirecting to <a href="honey-{num}/index.html">Honey {num}</a>...</p>
</body>
</html>"""

    with open(src, "w", encoding="utf-8") as f:
        f.write(redirect)

print("Done: moved 100 honey pages into folders and created root redirects.")