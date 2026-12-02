import os
import json
import geopandas as gpd

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

print("=== AUDIT TITIK KTH DI GPKG / GEOJSON / WEBGIS ===")

# 1. Cek template digitasi gpkg
tpl_path = os.path.join(ROOT_DIR, "data", "templates", "template_digitasi.gpkg")
gdf_kth = gpd.read_file(tpl_path, layer="pembibitan_basecamp_kth")
print(f"data/templates/template_digitasi.gpkg (layer pembibitan_basecamp_kth): {len(gdf_kth)} fitur")
if len(gdf_kth) > 0:
    print(gdf_kth)

# 2. Cek apakah ada layer kth lain di data/processed
for root, dirs, files in os.walk(os.path.join(ROOT_DIR, "data")):
    for f in files:
        if "kth" in f.lower():
            print("Found KTH file in data:", os.path.join(root, f))

# 3. Cek webgis/js/map.js dan webgis/js/app.js untuk KTH
map_js = os.path.join(ROOT_DIR, "webgis", "js", "map.js")
with open(map_js, "r", encoding="utf-8") as f:
    map_text = f.read()

print("\nCari KTH di webgis/js/map.js:")
for line in map_text.splitlines():
    if any(k in line.lower() for k in ["kth", "hijau makmur", "mina mangrove", "pesisir"]):
        print("  ", line.strip())

# 4. Cek webgis/data/statistik_dashboard.json
stat_path = os.path.join(ROOT_DIR, "webgis", "data", "statistik_dashboard.json")
with open(stat_path, "r", encoding="utf-8") as f:
    stat_data = json.load(f)

print("\nCari KTH di webgis/data/statistik_dashboard.json:")
if "kelompok_tani_hutan" in stat_data:
    print(json.dumps(stat_data["kelompok_tani_hutan"], indent=2))
elif "kth" in stat_data:
    print(json.dumps(stat_data["kth"], indent=2))
else:
    for k, v in stat_data.items():
        if "kth" in k.lower():
            print(k, v)
