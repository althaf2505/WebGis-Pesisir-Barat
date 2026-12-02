import os
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

transek_path = os.path.join(ROOT_DIR, "data", "processed", "transek_garis_pantai_epr.gpkg")
gdf_tr = gpd.read_file(transek_path, layer="transek_epr")

desa_path = os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg")
gdf_desa = gpd.read_file(desa_path, layer="desa_aoi")

print("=== DETAIL SEBARAN 102 TRANSEK ===")
rows = []
for idx, r in gdf_tr.iterrows():
    pt = Point(r.geometry.coords[0])
    # Jarak ke setiap desa pesisir
    dists = {}
    for _, d_row in gdf_desa.iterrows():
        dists[d_row["adm4_name"]] = d_row.geometry.distance(pt)
    
    # Sort desa by distance
    sorted_d = sorted(dists.items(), key=lambda x: x[1])
    d1_name, d1_dist = sorted_d[0]
    d2_name, d2_dist = sorted_d[1]
    
    rows.append({
        "id": r["id_transek"],
        "cur_desa": r["desa"],
        "cur_epr": r["epr_m_thn"],
        "d1_name": d1_name,
        "d1_dist": round(d1_dist, 1),
        "d2_name": d2_name,
        "d2_dist": round(d2_dist, 1),
        "dist_pw": round(dists.get("Purworejo", 99999), 1),
        "dist_ms": round(dists.get("Mulyo Sari", 99999), 1),
        "dist_lr": round(dists.get("Labuhan Ratu", 99999), 1),
        "y": round(pt.y, 1),
        "x": round(pt.x, 1),
    })

df = pd.DataFrame(rows)

# Cek bagian ID 1 - 10
print("\n--- TRANSEK ID 1 - 10 ---")
print(df.iloc[0:10][["id", "cur_desa", "cur_epr", "d1_name", "d1_dist", "dist_ms", "dist_pw", "y"]].to_string(index=False))

# Cek bagian ID 20 - 30
print("\n--- TRANSEK ID 20 - 30 ---")
print(df.iloc[19:30][["id", "cur_desa", "cur_epr", "d1_name", "d1_dist", "dist_ms", "dist_pw", "y"]].to_string(index=False))

# Cek bagian ID 31 - 74
print("\n--- TRANSEK ID 31 - 74 (Sampel setiap 5) ---")
print(df.iloc[30:74:5][["id", "cur_desa", "cur_epr", "d1_name", "d1_dist", "dist_pw", "dist_lr", "y"]].to_string(index=False))

# Cek bagian ID 70 - 80
print("\n--- TRANSEK ID 70 - 80 ---")
print(df.iloc[69:80][["id", "cur_desa", "cur_epr", "d1_name", "d1_dist", "dist_pw", "dist_lr", "y"]].to_string(index=False))

# Cek bagian ID 95 - 102
print("\n--- TRANSEK ID 95 - 102 ---")
print(df.iloc[94:102][["id", "cur_desa", "cur_epr", "d1_name", "d1_dist", "dist_lr", "y"]].to_string(index=False))
