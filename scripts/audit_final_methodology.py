"""
Audit Final Metodologi NDVI dan SAVI
Memeriksa secara eksak:
1. Masking SAVI: SCL [4,5] vs [4,5,6], r_dn > 0 vs r_sr > 0
2. Validasi September 2026: 11.168, 9.950, 11.073 piksel
3. Rekonsiliasi angka 7 bulan NDVI dan SAVI
4. CVP (Common Valid Pixels)
"""
import os
import json
import numpy as np
import pandas as pd
from osgeo import gdal
import geopandas as gpd

gdal.UseExceptions()
gdal.SetConfigOption("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
gdal.SetConfigOption("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif,.TIF")
gdal.SetConfigOption("VSI_CACHE", "TRUE")
gdal.SetConfigOption("VSI_CACHE_SIZE", "32000000")
gdal.SetConfigOption("GDAL_HTTP_TIMEOUT", "30")

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")
NDVI_DIR = os.path.join(PROC_DIR, "ndvi_standardized")

# Bounds target Pasir Sakti
# Menggunakan raster referensi standar NDVI_2026_09.tif
ds_ref = gdal.Open(os.path.join(NDVI_DIR, "NDVI_2026_09.tif"))
gt_ref = ds_ref.GetGeoTransform()
w_ref = ds_ref.RasterXSize
h_ref = ds_ref.RasterYSize
proj_ref = ds_ref.GetProjection()
xmin = gt_ref[0]
ymax = gt_ref[3]
xmax = xmin + w_ref * gt_ref[1]
ymin = ymax + h_ref * gt_ref[5]
bounds_ref = [xmin, ymin, xmax, ymax]

# 1. Buka batas & masker pada grid referensi yang sama persis
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
mg_gdf = gpd.read_file(os.path.join(PROC_DIR, "masker_mangrove.gpkg"), layer="masker_mangrove")
mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")

drv_mem = gdal.GetDriverByName("MEM")
ds_mask_target = drv_mem.Create("", w_ref, h_ref, 1, gdal.GDT_Byte)
ds_mask_target.SetGeoTransform(gt_ref)
ds_mask_target.SetProjection(proj_ref)

tmp_gpkg = os.path.join(ROOT_DIR, "scripts", "temp_final_mask.gpkg")
mg_ps.to_file(tmp_gpkg, driver="GPKG", layer="mg_ps")
ds_src = gdal.OpenEx(tmp_gpkg)
gdal.RasterizeLayer(ds_mask_target, [1], ds_src.GetLayer(), burn_values=[1])
arr_mask_target = ds_mask_target.GetRasterBand(1).ReadAsArray() == 1
ds_src = None
if os.path.exists(tmp_gpkg):
    os.remove(tmp_gpkg)

total_target_pixels = int(np.sum(arr_mask_target))
print(f"Total Target Mangrove Pasir Sakti: {total_target_pixels} piksel ({total_target_pixels*0.01:.2f} ha)")

# 2. Audit September 2026 dari scene COG langsung
with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r") as f:
    stac_data = json.load(f)

feat_sep = None
for s in stac_data["2026-09"]:
    if "20260917" in s["id"] and "48MWU" in s["id"]:
        feat_sep = s
        break
if not feat_sep:
    feat_sep = stac_data["2026-09"][0]

opts = gdal.WarpOptions(format="MEM", width=w_ref, height=h_ref, outputBounds=bounds_ref, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_Bilinear)
opts_nn = gdal.WarpOptions(format="MEM", width=w_ref, height=h_ref, outputBounds=bounds_ref, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour)

print("\n--- AUDIT SEPTEMBER 2026 DARI SCENE COG ASLI ---")
assets = feat_sep["assets"]
ds_r = gdal.Warp("", f"/vsicurl/{assets['red']['href']}", options=opts)
ds_n = gdal.Warp("", f"/vsicurl/{assets['nir']['href']}", options=opts)
ds_s = gdal.Warp("", f"/vsicurl/{assets['scl']['href']}", options=opts_nn)

arr_r = ds_r.GetRasterBand(1).ReadAsArray()
arr_n = ds_n.GetRasterBand(1).ReadAsArray()
arr_s = ds_s.GetRasterBand(1).ReadAsArray()

# Filter target
r_t = arr_r[arr_mask_target]
n_t = arr_n[arr_mask_target]
s_t = arr_s[arr_mask_target]

# Distribusi SCL pada target mangrove Pasir Sakti
unique_scl, counts_scl = np.unique(s_t, return_counts=True)
print("Distribusi SCL di area target mangrove Pasir Sakti (September 2026):")
scl_names = {0:"NoData", 1:"Saturated/Defective", 2:"Dark Area", 3:"Cloud Shadow", 4:"Vegetation", 5:"Not Vegetated", 6:"Water", 7:"Unclassified", 8:"Cloud Med", 9:"Cloud High", 10:"Cirrus", 11:"Snow"}
for u, c in zip(unique_scl, counts_scl):
    print(f"  SCL {u} ({scl_names.get(u, 'Unknown')}): {c:,} piksel ({c/total_target_pixels*100:.2f}%)")

# Reflektansi L2A
r_sr = r_t.astype(np.float32) * 0.0001 - 0.1
n_sr = n_t.astype(np.float32) * 0.0001 - 0.1

print("\nDistribusi Reflektansi Red_SR dan NIR_SR (seluruh 11.168 piksel target):")
print(f"  Red_DN: Min={np.min(r_t)}, Max={np.max(r_t)}, Median={np.median(r_t)}")
print(f"  NIR_DN: Min={np.min(n_t)}, Max={np.max(n_t)}, Median={np.median(n_t)}")
print(f"  Red_SR: Min={np.min(r_sr):.4f}, Max={np.max(r_sr):.4f}, Median={np.median(r_sr):.4f}")
print(f"  NIR_SR: Min={np.min(n_sr):.4f}, Max={np.max(n_sr):.4f}, Median={np.median(n_sr):.4f}")

# Cek berapa piksel dengan Red_DN > 0 tetapi Red_SR <= 0 (yaitu DN <= 1000)
dn_pos_sr_neg = np.sum((r_t > 0) & (r_sr <= 0))
print(f"  Piksel r_dn > 0 TAPI r_sr <= 0 (DN in [1, 1000]): {dn_pos_sr_neg:,} piksel ({dn_pos_sr_neg/total_target_pixels*100:.2f}%)")

# Uji Masking:
mask_45 = np.isin(s_t, [4, 5])
mask_456 = np.isin(s_t, [4, 5, 6])
scl_reject = [0, 1, 3, 8, 9, 10, 11]
mask_clear = ~np.isin(s_t, scl_reject)

print("\n--- UJI MASKING SAVI DAN NDVI PADA SEPTEMBER 2026 ---")
for name, m in [("SCL [4, 5] (Vegetasi & Tanah Saja)", mask_45), 
                ("SCL [4, 5, 6] (Termasuk Air)", mask_456), 
                ("SCL Non-Awan (~scl_reject)", mask_clear)]:
    n_clear = int(np.sum(m))
    r_sub = r_sr[m]
    n_sub = n_sr[m]
    r_dn_sub = r_t[m]
    n_dn_sub = n_t[m]
    
    red_neg = np.sum(r_sub <= 0)
    nir_neg = np.sum(n_sub <= 0)
    both_pos = np.sum((r_sub > 0) & (n_sub > 0))
    
    # SAVI: denom = n_sr + r_sr + 0.5 > 0.05
    savi_denom = n_sub + r_sub + 0.5
    v_savi = savi_denom > 0.05
    n_savi = int(np.sum(v_savi))
    savi_vals = ((n_sub[v_savi] - r_sub[v_savi]) / savi_denom[v_savi]) * 1.5
    
    # NDVI murni: r_sr > 0 & n_sr > 0 & (n_sr + r_sr) > 0.01
    ndvi_denom = n_sub + r_sub
    v_ndvi = (r_sub > 0) & (n_sub > 0) & (ndvi_denom > 0.01)
    n_ndvi = int(np.sum(v_ndvi))
    ndvi_vals = (n_sub[v_ndvi] - r_sub[v_ndvi]) / ndvi_denom[v_ndvi]
    
    print(f"\nMask: {name}")
    print(f"  Piksel Clear: {n_clear:,} ({n_clear/total_target_pixels*100:.2f}%)")
    print(f"  Piksel Red_SR <= 0: {red_neg:,} ({red_neg/total_target_pixels*100:.2f}%)")
    print(f"  Piksel NIR_SR <= 0: {nir_neg:,} ({nir_neg/total_target_pixels*100:.2f}%)")
    print(f"  Piksel Red_SR > 0 & NIR_SR > 0: {both_pos:,} ({both_pos/total_target_pixels*100:.2f}%)")
    print(f"  Piksel SAVI Valid: {n_savi:,} ({n_savi/total_target_pixels*100:.2f}%) | Median: {np.median(savi_vals):.4f} | Mean: {np.mean(savi_vals):.4f} | Min: {np.min(savi_vals):.4f} | Max: {np.max(savi_vals):.4f}")
    print(f"  Piksel NDVI Valid Murni: {n_ndvi:,} ({n_ndvi/total_target_pixels*100:.2f}%) | Median: {np.median(ndvi_vals):.4f} | Mean: {np.mean(ndvi_vals):.4f} | Min: {np.min(ndvi_vals):.4f} | Max: {np.max(ndvi_vals):.4f}")

# 3. Verifikasi ulang raster standardized NDVI_2026_09.tif
print("\n--- AUDIT RASTER STANDARDIZED NDVI_2026_09.tif ---")
ds_std_09 = gdal.Open(os.path.join(NDVI_DIR, "NDVI_2026_09.tif"))
b_09 = ds_std_09.GetRasterBand(1)
arr_std_09 = b_09.ReadAsArray()
vals_std_09 = arr_std_09[arr_mask_target]
nd_09 = b_09.GetNoDataValue()

v_curr = (~np.isnan(vals_std_09)) & (vals_std_09 != nd_09)
n_curr = int(np.sum(v_curr))
vals_valid = vals_std_09[v_curr]

n_eq_1 = int(np.sum(vals_valid == 1.0))
n_eq_minus_1 = int(np.sum(vals_valid == -1.0))
v_pure = (vals_valid > -1.0) & (vals_valid < 1.0)
n_pure = int(np.sum(v_pure))
pure_vals = vals_valid[v_pure]

print(f"Total Piksel Bebas Awan (NoData excluded): {n_curr:,} ({n_curr/total_target_pixels*100:.2f}%)")
print(f"Piksel Tepat == 1.0000: {n_eq_1:,} ({n_eq_1/total_target_pixels*100:.2f}%)")
print(f"Piksel Tepat == -1.0000: {n_eq_minus_1:,} ({n_eq_minus_1/total_target_pixels*100:.2f}%)")
print(f"Piksel Valid Murni (-1.0 < vals < 1.0): {n_pure:,} ({n_pure/total_target_pixels*100:.2f}%)")
print(f"Statistik Valid Murni:")
print(f"  Min: {np.min(pure_vals):.4f}")
print(f"  P25: {np.percentile(pure_vals, 25):.4f}")
print(f"  Median: {np.median(pure_vals):.4f}")
print(f"  Mean: {np.mean(pure_vals):.4f}")
print(f"  P75: {np.percentile(pure_vals, 75):.4f}")
print(f"  Max: {np.max(pure_vals):.4f}")
print(f"  Std: {np.std(pure_vals):.4f}")
