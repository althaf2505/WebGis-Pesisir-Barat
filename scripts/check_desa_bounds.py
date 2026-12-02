import os
import geopandas as gpd

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
desa_path = os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg")
gdf_desa = gpd.read_file(desa_path, layer="desa_aoi")

ps_desas = gdf_desa[gdf_desa["fokus_pasir_sakti"] == 1]
print("=== DESA DI KECAMATAN PASIR SAKTI ===")
for _, r in ps_desas.iterrows():
    b = r.geometry.bounds
    print(f"Desa {r['adm4_name']}: Y_min={b[1]:.1f}, Y_max={b[3]:.1f}, X_min={b[0]:.1f}, X_max={b[2]:.1f}")
