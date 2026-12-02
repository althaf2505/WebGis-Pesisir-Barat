"""
Hitung SAVI dan NDVI eksak pada scene terbaik September 2026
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

# Scene 2026-09-17 S2A 48MWU (cloud cover 8.5%)
feat = None
for s in stac_data["2026-09"]:
    if "20260917" in s["id"] and "48MWU" in s["id"]:
        feat = s
        break
if not feat:
    feat = stac_data["2026-09"][0]

assets = feat["assets"]
red_url = f"/vsicurl/{assets['red']['href']}"
nir_url = f"/vsicurl/{assets['nir']['href']}"
scl_url = f"/vsicurl/{assets['scl']['href']}"

opts = gdal.WarpOptions(format="MEM", outputBounds=bounds, xRes=10.0, yRes=10.0, dstSRS="EPSG:32748")
ds_r = gdal.Warp("", red_url, options=opts)
ds_n = gdal.Warp("", nir_url, options=opts)
ds_s = gdal.Warp("", scl_url, options=gdal.WarpOptions(format="MEM", outputBounds=bounds, xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour))

arr_r = ds_r.GetRasterBand(1).ReadAsArray()
arr_n = ds_n.GetRasterBand(1).ReadAsArray()
arr_s = ds_s.GetRasterBand(1).ReadAsArray()

ds_m = gdal.Warp("", os.path.join(PROC_DIR, "masker_mangrove.tif"), options=opts)
arr_m = ds_m.GetRasterBand(1).ReadAsArray()

valid_veg = (arr_m == 1) & np.isin(arr_s, [4, 5]) & (arr_r > 0) & (arr_n > 0)

r_sr = arr_r[valid_veg].astype(np.float32) * 0.0001 - 0.1
n_sr = arr_n[valid_veg].astype(np.float32) * 0.0001 - 0.1

print(f"Total Piksel Mangrove September: {len(r_sr):,}")
print(f"Piksel Red SR <= 0: {np.sum(r_sr <= 0):,} ({np.sum(r_sr <= 0)/len(r_sr)*100:.2f}%)")
print(f"Piksel NIR SR <= 0: {np.sum(n_sr <= 0):,} ({np.sum(n_sr <= 0)/len(n_sr)*100:.2f}%)")

# NDVI murni (Red > 0 & NIR > 0 & Denom > 0.01)
v_ndvi = (r_sr > 0) & (n_sr > 0) & ((n_sr + r_sr) > 0.01)
ndvi = (n_sr[v_ndvi] - r_sr[v_ndvi]) / (n_sr[v_ndvi] + r_sr[v_ndvi])
print(f"NDVI September: Min={np.min(ndvi):.4f}, Max={np.max(ndvi):.4f}, Mean={np.mean(ndvi):.4f}, Median={np.median(ndvi):.4f}, P25={np.percentile(ndvi, 25):.4f}, P75={np.percentile(ndvi, 75):.4f}")

# SAVI (L=0.5)
savi_denom = n_sr + r_sr + 0.5
v_savi = savi_denom > 0.05
savi = ((n_sr[v_savi] - r_sr[v_savi]) / savi_denom[v_savi]) * 1.5
print(f"SAVI September: Min={np.min(savi):.4f}, Max={np.max(savi):.4f}, Mean={np.mean(savi):.4f}, Median={np.median(savi):.4f}, P25={np.percentile(savi, 25):.4f}, P75={np.percentile(savi, 75):.4f}")
