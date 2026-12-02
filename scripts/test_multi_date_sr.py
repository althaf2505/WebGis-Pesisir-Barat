"""
Uji Nilai Red Reflectance across multiple dates in a month
"""
import os
import json
import numpy as np
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Bounds mangrove Pasir Sakti
bounds = [589350.0, 9383610.0, 591000.0, 9392080.0]

with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r") as f:
    stac_data = json.load(f)

# Cek Juli 2026
month_scenes = stac_data["2026-07"]
# Urutkan berdasarkan cloud cover
month_scenes.sort(key=lambda x: x["properties"]["eo:cloud_cover"])

print("=== NILAI PIKSEL MANGROVE PER TANGGAL AKUISISI JULI 2026 ===")
for s in month_scenes[:4]:
    sid = s["id"]
    dt = s["properties"]["datetime"][:10]
    tile = s["properties"]["grid:code"]
    cc = s["properties"]["eo:cloud_cover"]
    
    red_url = f"/vsicurl/{s['assets']['red']['href']}"
    nir_url = f"/vsicurl/{s['assets']['nir']['href']}"
    scl_url = f"/vsicurl/{s['assets']['scl']['href']}"
    
    opts = gdal.WarpOptions(format="MEM", outputBounds=bounds, xRes=10.0, yRes=10.0, dstSRS="EPSG:32748")
    ds_r = gdal.Warp("", red_url, options=opts)
    ds_n = gdal.Warp("", nir_url, options=opts)
    ds_s = gdal.Warp("", scl_url, options=gdal.WarpOptions(format="MEM", outputBounds=bounds, xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour))
    
    r_dn = ds_r.GetRasterBand(1).ReadAsArray()
    n_dn = ds_n.GetRasterBand(1).ReadAsArray()
    scl = ds_s.GetRasterBand(1).ReadAsArray()
    
    veg = np.isin(scl, [4, 5]) & (r_dn > 0)
    if np.sum(veg) == 0:
        continue
        
    r_veg = r_dn[veg]
    n_veg = n_dn[veg]
    
    # Hitung Red SR
    r_sr = r_veg.astype(np.float32) * 0.0001 - 0.1
    n_sr = n_veg.astype(np.float32) * 0.0001 - 0.1
    
    pct_r_neg = np.sum(r_sr <= 0) / r_veg.size * 100
    print(f"Tanggal {dt} ({tile}, CC {cc:.1f}%):")
    print(f"  Piksel Veg: {r_veg.size:,} | Red DN P50: {np.median(r_veg):.1f} | NIR DN P50: {np.median(n_veg):.1f} | % Red SR <= 0: {pct_r_neg:.2f}%")
