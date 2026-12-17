import os

TEMPLATE_FILE = "honey-template.html"

with open(TEMPLATE_FILE, "r", encoding="utf-8") as f:
    template = f.read()

# Exact 100 products matching index.html
raw_products = [
    ("GWH-001", "Acacia Honey", "Romania", "$14.50"),
    ("GWH-002", "Alfalfa Honey", "USA", "$11.00"),
    ("GWH-003", "Almond Honey", "Spain", "$15.00"),
    ("GWH-004", "Apple Blossom Honey", "France", "$13.00"),
    ("GWH-005", "Avocado Honey", "Mexico", "$16.00"),
    ("GWH-006", "Basswood Honey", "Germany", "$13.50"),
    ("GWH-007", "Blackberry Honey", "United Kingdom", "$12.50"),
    ("GWH-008", "Blueberry Honey", "Canada", "$14.00"),
    ("GWH-009", "Buckwheat Honey", "Russia", "$12.00"),
    ("GWH-010", "Carob Honey", "Italy", "$15.50"),
    ("GWH-011", "Chestnut Honey", "Portugal", "$16.50"),
    ("GWH-012", "Clover Honey", "New Zealand", "$10.50"),
    ("GWH-013", "Coffee Blossom Honey", "Ethiopia", "$17.00"),
    ("GWH-014", "Dandelion Honey", "Poland", "$11.50"),
    ("GWH-015", "Eucalyptus Honey", "Australia", "$13.00"),
    ("GWH-016", "Fireweed Honey", "Alaska", "$18.00"),
    ("GWH-017", "Goldenrod Honey", "USA", "$12.00"),
    ("GWH-018", "Heather Honey", "Scotland", "$19.00"),
    ("GWH-019", "Huckleberry Honey", "USA", "$16.00"),
    ("GWH-020", "Jarrah Honey", "Australia", "$24.00"),
    ("GWH-021", "Lavender Honey", "France", "$15.00"),
    ("GWH-022", "Leatherwood Honey", "Tasmania", "$20.00"),
    ("GWH-023", "Linden Blossom Honey", "Hungary", "$13.00"),
    ("GWH-024", "Macadamia Honey", "Hawaii", "$17.50"),
    ("GWH-025", "Manuka Honey", "New Zealand", "$39.00"),
    ("GWH-026", "Mesquite Honey", "USA", "$13.50"),
    ("GWH-027", "Mint Honey", "Morocco", "$12.50"),
    ("GWH-028", "Orange Blossom Honey", "Spain", "$13.00"),
    ("GWH-029", "Oregano Honey", "Greece", "$15.00"),
    ("GWH-030", "Pine Honey", "Turkey", "$16.00"),
    ("GWH-031", "Raspberry Honey", "USA", "$14.50"),
    ("GWH-032", "Rosemary Honey", "Italy", "$14.00"),
    ("GWH-033", "Sage Honey", "USA", "$12.50"),
    ("GWH-034", "Safflower Honey", "India", "$11.00"),
    ("GWH-035", "Sourwood Honey", "USA", "$22.00"),
    ("GWH-036", "Star Thistle Honey", "USA", "$13.00"),
    ("GWH-037", "Sunflower Honey", "Ukraine", "$10.00"),
    ("GWH-038", "Tupelo Honey", "USA", "$23.00"),
    ("GWH-039", "Thyme Honey", "Greece", "$15.50"),
    ("GWH-040", "Wildflower Honey", "Mixed", "$11.50"),
    ("GWH-041", "Sagebrush Honey", "USA", "$13.00"),
    ("GWH-042", "Saguaro Blossom Honey", "USA", "$21.00"),
    ("GWH-043", "Saw Palmetto Honey", "USA", "$16.00"),
    ("GWH-044", "Snowberry Honey", "USA", "$14.00"),
    ("GWH-045", "Spruce Honey", "Finland", "$18.00"),
    ("GWH-046", "Sweet Clover Honey", "Canada", "$12.00"),
    ("GWH-047", "Tallow Tree Honey", "USA", "$12.50"),
    ("GWH-048", "Tamarisk Honey", "Jordan", "$17.00"),
    ("GWH-049", "Tasmanian Gum Honey", "Australia", "$19.00"),
    ("GWH-050", "Vetch Honey", "USA", "$11.50"),
    ("GWH-051", "White Sage Honey", "USA", "$20.00"),
    ("GWH-052", "Wild Cherry Honey", "Japan", "$22.00"),
    ("GWH-053", "Yarrow Honey", "Switzerland", "$15.00"),
    ("GWH-054", "Sidr Honey", "Yemen", "$45.00"),
    ("GWH-055", "Neem Honey", "India", "$12.00"),
    ("GWH-056", "Jamun Honey", "India", "$13.00"),
    ("GWH-057", "Lychee Honey", "China", "$14.00"),
    ("GWH-058", "Mango Honey", "India", "$13.50"),
    ("GWH-059", "Pineapple Honey", "Costa Rica", "$15.00"),
    ("GWH-060", "Banana Honey", "Brazil", "$12.00"),
    ("GWH-061", "Coconut Honey", "Philippines", "$13.00"),
    ("GWH-062", "Meadowfoam Honey", "USA", "$18.00"),
    ("GWH-063", "Mustard Honey", "India", "$10.50"),
    ("GWH-064", "Rapeseed Honey", "Germany", "$9.50"),
    ("GWH-065", "Cotton Honey", "Egypt", "$11.00"),
    ("GWH-066", "Citrus Honey", "Morocco", "$12.50"),
    ("GWH-067", "Lavender Honey", "Spain", "$14.00"),
    ("GWH-068", "Thyme Honey", "Morocco", "$13.50"),
    ("GWH-069", "Chestnut Honey", "Italy", "$17.00"),
    ("GWH-070", "Heather Honey", "Norway", "$18.50"),
    ("GWH-071", "Fir Honey", "Switzerland", "$20.00"),
    ("GWH-072", "Acacia Honey", "Slovakia", "$13.50"),
    ("GWH-073", "Linden Honey", "Czechia", "$12.50"),
    ("GWH-074", "Sunflower Honey", "Romania", "$10.00"),
    ("GWH-075", "Sunflower Honey", "Bulgaria", "$9.50"),
    ("GWH-076", "Clover Honey", "Poland", "$10.00"),
    ("GWH-077", "Dandelion Honey", "Austria", "$12.00"),
    ("GWH-078", "Raspberry Honey", "Serbia", "$14.00"),
    ("GWH-079", "Blackberry Honey", "Bulgaria", "$12.50"),
    ("GWH-080", "Basil Honey", "Italy", "$16.00"),
    ("GWH-081", "Lemon Blossom Honey", "Italy", "$14.50"),
    ("GWH-082", "Orange Blossom Honey", "Italy", "$13.50"),
    ("GWH-083", "Chestnut Honey", "Greece", "$16.00"),
    ("GWH-084", "Pine Honey", "Greece", "$15.00"),
    ("GWH-085", "Thyme Honey", "Spain", "$14.00"),
    ("GWH-086", "Rosemary Honey", "Spain", "$13.50"),
    ("GWH-087", "Eucalyptus Honey", "Spain", "$12.00"),
    ("GWH-088", "Avocado Honey", "Chile", "$16.50"),
    ("GWH-089", "Ulmo Honey", "Chile", "$24.00"),
    ("GWH-090", "Gallberry Honey", "USA", "$15.00"),
    ("GWH-091", "Orange Blossom Honey", "USA", "$12.50"),
    ("GWH-092", "Buckwheat Honey", "USA", "$13.00"),
    ("GWH-093", "Clover Honey", "USA", "$10.00"),
    ("GWH-094", "Wildflower Honey", "USA", "$11.00"),
    ("GWH-095", "Rewarewa Honey", "New Zealand", "$19.00"),
    ("GWH-096", "Kamahi Honey", "New Zealand", "$18.00"),
    ("GWH-097", "Tawari Honey", "New Zealand", "$22.00"),
    ("GWH-098", "Blackbutt Honey", "Australia", "$17.00"),
    ("GWH-099", "Stringybark Honey", "Australia", "$16.50"),
    ("GWH-100", "Red Gum Honey", "Australia", "$18.00"),
]

# Remove stray root files honey-101 ... honey-110 if any
for i in range(101, 111):
    stray = f"honey-{i}.html"
    if os.path.exists(stray):
        os.remove(stray)
        print("Removed stray:", stray)

for pid, name, origin, price in raw_products:
    num = pid.split("-")[1]              # "001"
    folder = f"honey-{num}"
    os.makedirs(folder, exist_ok=True)

    html = template
    replacements = {
        "{{ID}}": pid,
        "{{NAME}}": name,
        "{{ORIGIN}}": origin,
        "{{PRICE}}": price,
        "{{NECTAR}}": name.replace(" Honey", "") + " blossoms",
        "{{FLAVOR}}": "Floral, balanced sweetness (edit to customize)",
        "{{WEIGHT}}": "500 g glass jar",
        "{{DESCRIPTION}}": (
            f"A single-origin raw honey harvested in {origin}. "
            "Naturally crystallized over time with a rich aroma and clean finish. "
            "Replace this text with your exact batch notes, harvest season, and tasting notes."
        ),
    }
    for k, v in replacements.items():
        html = html.replace(k, v)

    # Ensure relative paths inside honey-XXX/
    html = html.replace('href="index.html"', 'href="../index.html"')
    html = html.replace('src="Logo.jpg"', 'src="../Logo.jpg"')

    real_path = os.path.join(folder, f"honey-{num}.html")
    with open(real_path, "w", encoding="utf-8") as f:
        f.write(html)

    # Remove old duplicate index.html inside folder
    old_index = os.path.join(folder, "index.html")
    if os.path.exists(old_index):
        os.remove(old_index)
        print("Removed duplicate:", old_index)

    # Remove root honey-XXX.html (no longer needed with direct folder URLs)
    root_old = f"honey-{num}.html"
    if os.path.exists(root_old):
        os.remove(root_old)
        print("Removed old root file:", root_old)

    print("Wrote", real_path)

print("Done: generated 100 honey pages inside their folders and cleaned root files.")