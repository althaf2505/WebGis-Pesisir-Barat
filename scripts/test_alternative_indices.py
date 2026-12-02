"""
Uji Indeks Alternatif: GNDVI (Band 8 vs Band 3), NDRE (Band 8 vs Band 5), SAVI pada Scene S2C 2026-07-27
"""
import os
import json
import numpy as np
import pandas as pd
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Bounds mangrove Pasir Sakti
bounds = [589350.0, 9383610.0, 591000.0, 9392080.0]

with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r") as f:
    stac_data = json.load(f)

feat = None
for s in stac_data["2026-07"]:
    if "20260727" in s["id"] and "48MWU" in s["id"]:
        feat = s
        break

assets = feat["assets"]
green_url = f"/vsicurl/{assets['green']['href']}"
red_url = f"/vsicurl/{assets['red']['href']}"
nir_url = f"/vsicurl/{assets['nir']['href']}"
scl_url = f"/vsicurl/{assets['scl']['href']}"

# Red edge band 5 jika ada di STAC
re1_url = f"/vsicurl/{assets['rededge1']['href']}" if "rededge1" in assets else None

opts = gdal.WarpOptions(format="MEM", outputBounds=bounds, xRes=10.0, yRes=10.0, dstSRS="EPSG:32748")
ds_g = gdal.Warp("", green_url, options=opts)
ds_r = gdal.Warp("", red_url, options=opts)
ds_n = gdal.Warp("", nir_url, options=opts)
ds_s = gdal.Warp("", scl_url, options=gdal.WarpOptions(format="MEM", outputBounds=bounds, xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour))

arr_g = ds_g.GetRasterBand(1).ReadAsArray()
arr_r = ds_r.GetRasterBand(1).ReadAsArray()
arr_n = ds_n.GetRasterBand(1).ReadAsArray()
arr_s = ds_s.GetRasterBand(1).ReadAsArray()

ds_m = gdal.Warp("", os.path.join(PROC_DIR, "masker_mangrove.tif"), options=opts)
arr_m = ds_m.GetRasterBand(1).ReadAsArray()

valid_veg = (arr_m == 1) & np.isin(arr_s, [4, 5]) & (arr_r > 0) & (arr_n > 0) & (arr_g > 0)

g_sr = arr_g[valid_veg].astype(np.float32) * 0.0001 - 0.1
r_sr = arr_r[valid_veg].astype(np.float32) * 0.0001 - 0.1
n_sr = arr_n[valid_veg].astype(np.float32) * 0.0001 - 0.1

print(f"Total Piksel Vegetasi Mangrove: {len(g_sr):,}")
print(f"Green SR: Min={np.min(g_sr):.4f}, P10={np.percentile(g_sr, 10):.4f}, P50={np.percentile(g_sr, 50):.4f}, Max={np.max(g_sr):.4f}")
print(f"Piksel Green SR <= 0: {np.sum(g_sr <= 0):,} ({np.sum(g_sr <= 0)/len(g_sr)*100:.2f}%)")
print(f"Red SR: Min={np.min(r_sr):.4f}, P10={np.percentile(r_sr, 10):.4f}, P50={np.percentile(r_sr, 50):.4f}, Max={np.max(r_sr):.4f}")
print(f"Piksel Red SR <= 0: {np.sum(r_sr <= 0):,} ({np.sum(r_sr <= 0)/len(r_sr)*100:.2f}%)")

# 1. GNDVI = (NIR - Green) / (NIR + Green)
v_gndvi = (g_sr > 0) & (n_sr > 0) & ((n_sr + g_sr) > 0.01)
gndvi = (n_sr[v_gndvi] - g_sr[v_gndvi]) / (n_sr[v_gndvi] + g_sr[v_gndvi])

print(f"\n[GNDVI (Green NDVI)]: Piksel Valid={len(gndvi):,} ({len(gndvi)/len(g_sr)*100:.2f}%)")
print(f"  Min={np.min(gndvi):.4f}, Max={np.max(gndvi):.4f}, Mean={np.mean(gndvi):.4f}, Median={np.median(gndvi):.4f}")
print(f"  Piksel >= 1.0: {np.sum(gndvi >= 1.0)} (Nol Clipping!)")

# 2. SAVI (Soil Adjusted Vegetation Index, L=0.5)
# SAVI = (NIR - Red) / (NIR + Red + 0.5) * 1.5
savi_denom = n_sr + r_sr + 0.5
v_savi = savi_denom > 0.05
savi = ((n_sr[v_savi] - r_sr[v_savi]) / savi_denom[v_savi]) * 1.5
print(f"\n[SAVI (L=0.5)]: Piksel Valid={len(savi):,} ({len(savi)/len(r_sr)*100:.2f}%)")
print(f"  Min={np.min(savi):.4f}, Max={np.max(savi):.4f}, Mean={np.mean(savi):.4f}, Median={np.median(savi):.4f}")
print(f"  Piksel >= 1.0: {np.sum(savi >= 1.0)}")
