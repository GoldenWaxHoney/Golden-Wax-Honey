import os

# 1. Remove stray root honey-101.html ... honey-110.html
for i in range(101, 111):
    f = f"honey-{i}.html"
    if os.path.exists(f):
        os.remove(f)
        print("Removed stray:", f)

# 2. Remove duplicate index.html inside each honey-XXX folder
for i in range(1, 101):
    num = f"{i:03d}"
    folder = f"honey-{num}"
    real_page = os.path.join(folder, f"honey-{num}.html")
    dup_index = os.path.join(folder, "index.html")

    if os.path.exists(real_page) and os.path.exists(dup_index):
        os.remove(dup_index)
        print("Removed duplicate:", dup_index)
    elif os.path.exists(dup_index) and not os.path.exists(real_page):
        # Safety: rename instead of losing the page
        os.rename(dup_index, real_page)
        print("Renamed to real page:", real_page)

print("Cleanup complete.")