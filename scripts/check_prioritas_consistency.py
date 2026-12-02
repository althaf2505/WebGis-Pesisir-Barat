import os
import json
import pandas as pd
import geopandas as gpd

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

gpkg_path = os.path.join(ROOT_DIR, "data", "processed", "prioritas_rehabilitasi_kth.gpkg")
gdf_gpkg = gpd.read_file(gpkg_path, layer="prioritas_grid")
print("=== GPKG PRIORITAS REHABILITASI ===")
print("Total rows:", len(gdf_gpkg))
print("Columns:", list(gdf_gpkg.columns))
print(gdf_gpkg["kelas_prioritas"].value_counts())
print("\nLuas & Bibit per Prioritas di GPKG:")
for p, grp in gdf_gpkg.groupby("kelas_prioritas"):
    print(f"  {p}: {len(grp)} sel ({len(grp)} ha) | Bibit sum: {grp['kebutuhan_bibit'].sum():,}")

geojson_path = os.path.join(ROOT_DIR, "webgis", "data", "prioritas_rehabilitasi_kth.geojson")
gdf_geojson = gpd.read_file(geojson_path)
print("\n=== GEOJSON PRIORITAS REHABILITASI ===")
print("Total rows:", len(gdf_geojson))
print("Columns:", list(gdf_geojson.columns))
p_col = "kelas_prioritas" if "kelas_prioritas" in gdf_geojson.columns else "prioritas"
print(gdf_geojson[p_col].value_counts())
b_col = "kebutuhan_bibit" if "kebutuhan_bibit" in gdf_geojson.columns else "bibit_rekomendasi"
if b_col in gdf_geojson.columns:
    for p, grp in gdf_geojson.groupby(p_col):
        print(f"  {p}: {len(grp)} sel ({len(grp)} ha) | Bibit sum: {grp[b_col].sum():,}")

stats_json_path = os.path.join(ROOT_DIR, "webgis", "data", "statistik_dashboard.json")
with open(stats_json_path, "r", encoding="utf-8") as f:
    stats = json.load(f)

print("\n=== STATISTIK DASHBOARD JSON (ahp_prioritas) ===")
print(json.dumps(stats.get("ahp_prioritas", {}), indent=2))
