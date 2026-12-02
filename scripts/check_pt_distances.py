import os
import geopandas as gpd
from shapely.geometry import Point

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
transek_path = os.path.join(ROOT_DIR, "data", "processed", "transek_garis_pantai_epr.gpkg")
gdf_tr = gpd.read_file(transek_path, layer="transek_epr")

desa_path = os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg")
gdf_desa = gpd.read_file(desa_path, layer="desa_aoi")
desa_pesisir = gdf_desa[gdf_desa["adm4_name"].isin(["Labuhan Ratu", "Purworejo", "Mulyo Sari"])].copy()

print("=== JARAK TITIK TRANSEK KE DESA PESISIR ===")
# Pada script 11:
# start_x = pt.x - (transect_len * 0.4) * np.cos(normal_angle)
# end_x = pt.x + (transect_len * 0.6) * np.cos(normal_angle)
# Jadi titik pantai pt berada pada 40% dari panjang transect (0.4 dari start)!
for idx, r in gdf_tr.iterrows():
    # Ambil titik pada 0.4 dari geometri
    pt = r.geometry.interpolate(0.4, normalized=True)
    dists = {d_row["adm4_name"]: d_row.geometry.distance(pt) for _, d_row in desa_pesisir.iterrows()}
    if r["desa"] == "Luar Pasir Sakti":
        print(f"ID {r['id_transek']:3d} | dists: {dists} | cur_epr: {r['epr_m_thn']}")
