import os
import sys
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

transek_path = os.path.join(ROOT_DIR, "data", "processed", "transek_garis_pantai_epr.gpkg")
gdf_tr = gpd.read_file(transek_path, layer="transek_epr")

desa_path = os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg")
gdf_desa = gpd.read_file(desa_path, layer="desa_aoi")

ps_path = os.path.join(ROOT_DIR, "data", "processed", "batas_pasir_sakti.gpkg")
gdf_ps = gpd.read_file(ps_path, layer="pasir_sakti")

print("=== AUDIT TRANSEK P3 DSAS ===")
print("Total transek:", len(gdf_tr))
print("CRS Transek:", gdf_tr.crs)
print("CRS Desa:", gdf_desa.crs)

# Cek distribusi desa saat ini
print("\nDistribusi desa saat ini:")
print(gdf_tr["desa"].value_counts())

# Periksa 58 transek yang berlabel 'Luar Pasir Sakti'
tr_luar = gdf_tr[gdf_tr["desa"] == "Luar Pasir Sakti"]
print(f"\nRentang ID transek 'Luar Pasir Sakti': min={tr_luar['id_transek'].min()}, max={tr_luar['id_transek'].max()}")
print(f"Jarak pantai (m) rentang: min={tr_luar['jarak_pantai_m'].min()}, max={tr_luar['jarak_pantai_m'].max()}")

# Ambil titik tengah (midpoint) dan titik pangkal (startpoint darat) tiap transek
midpoints = [geom.interpolate(0.5, normalized=True) for geom in gdf_tr.geometry]
startpoints = [Point(geom.coords[0]) for geom in gdf_tr.geometry]
endpoints = [Point(geom.coords[-1]) for geom in gdf_tr.geometry]

# Periksa jarak startpoint ke batas desa-desa di AOI
desa_pesisir_ps = gdf_desa[gdf_desa["adm4_name"].isin(["Labuhan Ratu", "Purworejo", "Mulyo Sari"])].copy()

print("\n--- Analisis Jarak Startpoint Transek ke Desa Pesisir Pasir Sakti ---")
records = []
for idx, row in gdf_tr.iterrows():
    pt_start = Point(row.geometry.coords[0])
    pt_mid = row.geometry.interpolate(0.5, normalized=True)
    
    # Cari desa terdekat di seluruh gdf_desa (86 desa)
    nearest_desa = None
    min_dist_all = float("inf")
    is_in_ps = False
    
    for _, d_row in gdf_desa.iterrows():
        d_val = d_row.geometry.distance(pt_start)
        if d_val < min_dist_all:
            min_dist_all = d_val
            nearest_desa = d_row["adm4_name"]
            is_in_ps = d_row["fokus_pasir_sakti"] == 1

    # Cari jarak spesifik ke 3 desa pesisir Pasir Sakti
    dist_lr = desa_pesisir_ps[desa_pesisir_ps["adm4_name"] == "Labuhan Ratu"].geometry.iloc[0].distance(pt_start)
    dist_pw = desa_pesisir_ps[desa_pesisir_ps["adm4_name"] == "Purworejo"].geometry.iloc[0].distance(pt_start)
    dist_ms = desa_pesisir_ps[desa_pesisir_ps["adm4_name"] == "Mulyo Sari"].geometry.iloc[0].distance(pt_start)

    # Cek jarak ke poligon batas Pasir Sakti secara keseluruhan
    dist_ps_poly = gdf_ps.geometry.iloc[0].distance(pt_start)

    records.append({
        "id_transek": row["id_transek"],
        "current_desa": row["desa"],
        "current_epr": row["epr_m_thn"],
        "jarak_pantai_m": row["jarak_pantai_m"],
        "dist_ps_poly": dist_ps_poly,
        "nearest_desa_all": nearest_desa,
        "is_nearest_in_ps": is_in_ps,
        "dist_nearest_m": min_dist_all,
        "dist_lr": dist_lr,
        "dist_pw": dist_pw,
        "dist_ms": dist_ms,
        "y_coord": pt_start.y,
        "x_coord": pt_start.x
    })

df_audit = pd.DataFrame(records)

print("\nRingkasan Berdasarkan ID Transek:")
for grp_name, sub in df_audit.groupby("current_desa"):
    print(f"\nKelompok: {grp_name} ({len(sub)} transek)")
    print(f"  ID range: {sub['id_transek'].min()} s.d. {sub['id_transek'].max()}")
    print(f"  Y coord range (Lintang UTM): {sub['y_coord'].min():.1f} s.d. {sub['y_coord'].max():.1f}")
    print(f"  Nearest desa breakdown:")
    print(sub["nearest_desa_all"].value_counts())
    print(f"  Jarak rata-rata ke Purworejo: {sub['dist_pw'].mean():.1f} m (min: {sub['dist_pw'].min():.1f}, max: {sub['dist_pw'].max():.1f})")
    print(f"  Jarak rata-rata ke Pasir Sakti Polygon: {sub['dist_ps_poly'].mean():.1f} m (min: {sub['dist_ps_poly'].min():.1f}, max: {sub['dist_ps_poly'].max():.1f})")
