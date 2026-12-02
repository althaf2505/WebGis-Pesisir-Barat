"""
Uji Sensitivitas Ambang Floor Red (0.005, 0.010, 0.015, 0.020, 0.030)
Menggunakan data nyata Band 4 (Red) dan Band 8 (NIR) scene S2C_48MWU_20260727_0_L2A
pada masker mangrove Pasir Sakti.
"""
import os
import json
import numpy as np
import pandas as pd
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Buka masker mangrove & batas Pasir Sakti
import geopandas as gpd
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
mg_gdf = gpd.read_file(os.path.join(PROC_DIR, "masker_mangrove.gpkg"), layer="masker_mangrove")
mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")
bounds = mg_ps.total_bounds

with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r") as f:
    stac_data = json.load(f)

# Scene 2026-07-27 S2C
feat = None
for s in stac_data["2026-07"]:
    if "20260727" in s["id"] and "48MWU" in s["id"]:
        feat = s
        break
if not feat:
    feat = stac_data["2026-07"][0]

assets = feat["assets"]
red_url = f"/vsicurl/{assets['red']['href']}"
nir_url = f"/vsicurl/{assets['nir']['href']}"
scl_url = f"/vsicurl/{assets['scl']['href']}"

opts = gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748")
ds_red = gdal.Warp("", red_url, options=opts)
ds_nir = gdal.Warp("", nir_url, options=opts)
ds_scl = gdal.Warp("", scl_url, options=gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour))

arr_red = ds_red.GetRasterBand(1).ReadAsArray()
arr_nir = ds_nir.GetRasterBand(1).ReadAsArray()
arr_scl = ds_scl.GetRasterBand(1).ReadAsArray()

# Buka masker mangrove dalam geometri memori ini
# Buat raster masker mangrove pada bounds yang sama
ds_m_orig = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
ds_m_warp = gdal.Warp("", ds_m_orig, options=opts)
arr_m = ds_m_warp.GetRasterBand(1).ReadAsArray()

# Masker vegetasi valid: SCL vegetasi (4,5) dan berada di dalam masker mangrove
valid_veg = (arr_m == 1) & np.isin(arr_scl, [4, 5]) & (arr_red > 0) & (arr_nir > 0)
n_total_veg = np.sum(valid_veg)

r_dn = arr_red[valid_veg].astype(np.float32)
n_dn = arr_nir[valid_veg].astype(np.float32)

# Hitung Surface Reflectance asli dengan offset ESA (-0.1)
r_sr_raw = r_dn * 0.0001 - 0.1
n_sr_raw = n_dn * 0.0001 - 0.1

n_neg_red = np.sum(r_sr_raw <= 0)
pct_neg_red = n_neg_red / len(r_dn) * 100

print(f"Total Piksel Mangrove Vegetasi Teramati: {len(r_dn):,}")
print(f"Piksel di mana Red_SR <= 0: {n_neg_red:,} ({pct_neg_red:.2f}%)\n")

# Uji Sensitivitas dengan berbagai Ambang Floor
floors = [0.005, 0.010, 0.015, 0.020, 0.030]
results = []

# 1. Metode A (Old clipped)
denom_a = n_sr_raw + r_sr_raw
ndvi_a = np.where(denom_a > 0.01, (n_sr_raw - r_sr_raw) / denom_a, np.nan)
ndvi_a_clip = np.clip(ndvi_a, -1.0, 1.0)
results.append({
    "metode_ambang": "Metode A (Clip 1.0)",
    "floor_value": "N/A (clip)",
    "piksel_terdampak": int(np.sum(ndvi_a >= 1.0)),
    "pct_terdampak": round(np.sum(ndvi_a >= 1.0) / len(r_dn) * 100, 2),
    "ndvi_min": round(float(np.nanmin(ndvi_a_clip)), 4),
    "ndvi_max": round(float(np.nanmax(ndvi_a_clip)), 4),
    "ndvi_mean": round(float(np.nanmean(ndvi_a_clip)), 4),
    "ndvi_median": round(float(np.nanmedian(ndvi_a_clip)), 4),
    "ndvi_std": round(float(np.nanstd(ndvi_a_clip)), 4),
    "ndvi_p25": round(float(np.nanpercentile(ndvi_a_clip, 25)), 4),
    "ndvi_p75": round(float(np.nanpercentile(ndvi_a_clip, 75)), 4)
})

# 2. Metode B (Strict exclusion)
v_b = (r_sr_raw > 0) & (n_sr_raw > 0) & ((n_sr_raw + r_sr_raw) > 0.01)
ndvi_b = (n_sr_raw[v_b] - r_sr_raw[v_b]) / (n_sr_raw[v_b] + r_sr_raw[v_b])
results.append({
    "metode_ambang": "Metode B (Eksklusi Ketat)",
    "floor_value": "0.0000 (Dibuang)",
    "piksel_terdampak": int(np.sum(~v_b)),
    "pct_terdampak": round(np.sum(~v_b) / len(r_dn) * 100, 2),
    "ndvi_min": round(float(np.min(ndvi_b)), 4),
    "ndvi_max": round(float(np.max(ndvi_b)), 4),
    "ndvi_mean": round(float(np.mean(ndvi_b)), 4),
    "ndvi_median": round(float(np.median(ndvi_b)), 4),
    "ndvi_std": round(float(np.std(ndvi_b)), 4),
    "ndvi_p25": round(float(np.percentile(ndvi_b, 25)), 4),
    "ndvi_p75": round(float(np.percentile(ndvi_b, 75)), 4)
})

# 3. Pengujian Floor Berjenjang (Model C yang sebenarnya dihitung per piksel)
for fl in floors:
    r_corr = np.where(r_sr_raw <= 0, fl, r_sr_raw)
    denom_c = n_sr_raw + r_corr
    v_c = (denom_c > 0.01) & (n_sr_raw > 0)
    ndvi_c = (n_sr_raw[v_c] - r_corr[v_c]) / denom_c[v_c]
    
    n_affected = int(np.sum(r_sr_raw <= 0))
    results.append({
        "metode_ambang": f"Model Floor {fl:.3f}",
        "floor_value": fl,
        "piksel_terdampak": n_affected,
        "pct_terdampak": round(n_affected / len(r_dn) * 100, 2),
        "ndvi_min": round(float(np.min(ndvi_c)), 4),
        "ndvi_max": round(float(np.max(ndvi_c)), 4),
        "ndvi_mean": round(float(np.mean(ndvi_c)), 4),
        "ndvi_median": round(float(np.median(ndvi_c)), 4),
        "ndvi_std": round(float(np.std(ndvi_c)), 4),
        "ndvi_p25": round(float(np.percentile(ndvi_c, 25)), 4),
        "ndvi_p75": round(float(np.percentile(ndvi_c, 75)), 4)
    })

df_sens = pd.DataFrame(results)
print("=== HASIL UJI SENSITIVITAS AMBANG FLOOR PADA PIKSEL NYATA (JULI 2026) ===")
print(df_sens.to_string(index=False))

df_sens.to_csv("docs/uji_sensitivitas_ambang_floor.csv", index=False)
