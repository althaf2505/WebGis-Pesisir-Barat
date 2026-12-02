import os
import pandas as pd
import geopandas as gpd

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

transek_path = os.path.join(ROOT_DIR, "data", "processed", "transek_garis_pantai_epr.gpkg")
gdf_tr = gpd.read_file(transek_path, layer="transek_epr")
print("=== GPKG TRANSEK EPR ===")
print("Jumlah transek:", len(gdf_tr))
print("Kolom:", list(gdf_tr.columns))
print("\nStatistik per desa:")
for desa, grp in gdf_tr.groupby("desa"):
    print(f"  {desa} ({len(grp)} transek):")
    print(f"    EPR mean: {grp['epr_m_thn'].mean():.2f} m/thn (min: {grp['epr_m_thn'].min():.2f}, max: {grp['epr_m_thn'].max():.2f})")
    print(f"    NSM mean: {grp['nsm_m'].mean():.2f} m (min: {grp['nsm_m'].min():.2f}, max: {grp['nsm_m'].max():.2f})")
    if "kelas_dinamika" in grp.columns:
        print("    Distribusi kelas:", grp["kelas_dinamika"].value_counts().to_dict())

csv_path = os.path.join(ROOT_DIR, "data", "processed", "statistik_abrasi_akresi.csv")
if os.path.exists(csv_path):
    print("\n=== CSV STATISTIK ABRASI AKRESI ===")
    df_stat = pd.read_csv(csv_path)
    print(df_stat.to_string(index=False))

geojson_path = os.path.join(ROOT_DIR, "webgis", "data", "transek_garis_pantai_epr.geojson")
if os.path.exists(geojson_path):
    gdf_gj = gpd.read_file(geojson_path)
    print("\n=== GEOJSON TRANSEK EPR ===")
    print("Jumlah fitur:", len(gdf_gj))
    print("Kolom:", list(gdf_gj.columns))
