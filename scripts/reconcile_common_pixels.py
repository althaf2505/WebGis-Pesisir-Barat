"""
Audit Ulang Presisi Common Valid Pixels:
1. Irisan 7 bulan sekaligus (All-7 Common)
2. Irisan berpasangan Maret vs September (Pairwise Mar-Sep)
3. Rekonsiliasi denominator: Seluruh Mangrove vs Teramati vs Common
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from osgeo import gdal, ogr

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Masker Mangrove
ds_m = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
arr_m = ds_m.GetRasterBand(1).ReadAsArray()
gt = ds_m.GetGeoTransform()
proj = ds_m.GetProjection()

# Batas Pasir Sakti
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
tmp_ps = os.path.join(PROC_DIR, "_tmp_ps_reconcile.gpkg")
ps_gdf[["adm3_name", "geometry"]].to_file(tmp_ps, layer="ps", driver="GPKG")
mem_drv = gdal.GetDriverByName("MEM")
ds_ps_ras = mem_drv.Create("", ds_m.RasterXSize, ds_m.RasterYSize, 1, gdal.GDT_Byte)
ds_ps_ras.SetGeoTransform(gt)
ds_ps_ras.SetProjection(proj)
vds = ogr.Open(tmp_ps)
gdal.RasterizeLayer(ds_ps_ras, [1], vds.GetLayer("ps"), burn_values=[1])
arr_ps = ds_ps_ras.GetRasterBand(1).ReadAsArray()
vds = None
ds_ps_ras = None
if os.path.exists(tmp_ps):
    os.remove(tmp_ps)

# 1. Masker Pasir Sakti & AOI
mask_ps = (arr_m == 1) & (arr_ps == 1)
total_ps_pixels = int(np.sum(mask_ps))
total_aoi_pixels = int(np.sum(arr_m == 1))

print(f"Total Piksel Mangrove Pasir Sakti (Fokus): {total_ps_pixels:,} ({total_ps_pixels*0.01:.2f} ha)")
print(f"Total Piksel Mangrove Seluruh AOI: {total_aoi_pixels:,} ({total_aoi_pixels*0.01:.2f} ha)\n")

months = ["2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"]
rasters = {}
valid_masks_ps = {}

for ym in months:
    fp = os.path.join(PROC_DIR, f"s2_ndvi_{ym}.tif")
    ds = gdal.Open(fp)
    b = ds.GetRasterBand(1)
    arr = b.ReadAsArray()
    nodata = b.GetNoDataValue()
    
    # Piksel valid mangrove Pasir Sakti
    v = mask_ps & (arr != nodata) & (~np.isnan(arr)) & (arr >= -1.0) & (arr <= 1.0)
    rasters[ym] = arr
    valid_masks_ps[ym] = v

# A. Common All-7
all7_mask = mask_ps.copy()
for ym in months:
    all7_mask &= valid_masks_ps[ym]

cnt_all7 = int(np.sum(all7_mask))
print(f"Common All-7 Pixels (Valid di ke-7 bulan sekaligus): {cnt_all7} piksel ({cnt_all7*0.01:.2f} ha / {cnt_all7/total_ps_pixels*100:.2f}%)")

stats_all7 = []
for ym in months:
    vals = rasters[ym][all7_mask]
    stats_all7.append({
        "Bulan": ym,
        "Mean": round(float(np.mean(vals)), 4),
        "Median": round(float(np.median(vals)), 4),
        "Min": round(float(np.min(vals)), 4),
        "Max": round(float(np.max(vals)), 4),
        "Std": round(float(np.std(vals)), 4),
        "Piksel_1": int(np.sum(vals == 1.0)),
        "Piksel_Min1": int(np.sum(vals == -1.0))
    })
df_all7 = pd.DataFrame(stats_all7)
print("\nStatistik pada Common All-7 (408 piksel):")
print(df_all7.to_string(index=False))

# B. Pairwise Maret vs September
pair_mask = mask_ps & valid_masks_ps["2026-03"] & valid_masks_ps["2026-09"]
cnt_pair = int(np.sum(pair_mask))
print(f"\nPairwise Maret vs September: {cnt_pair:,} piksel ({cnt_pair*0.01:.2f} ha / {cnt_pair/total_ps_pixels*100:.2f}%)")

v_mar = rasters["2026-03"][pair_mask]
v_sep = rasters["2026-09"][pair_mask]
diff = v_sep - v_mar

# Klasifikasi perubahan (Ambang batas tren -0.08 dan +0.08)
turun = int(np.sum(diff < -0.08))
stabil = int(np.sum((diff >= -0.08) & (diff <= 0.08)))
naik = int(np.sum(diff > 0.08))

print(f"  NDVI Maret Mean: {np.mean(v_mar):.4f}, Median: {np.median(v_mar):.4f}")
print(f"  NDVI September Mean: {np.mean(v_sep):.4f}, Median: {np.median(v_sep):.4f}")
print(f"  Delta Mean (Sep - Mar): {np.mean(diff):.4f}")
print(f"  Turun (< -0.08): {turun} piksel ({turun/cnt_pair*100:.2f}%)")
print(f"  Stabil (-0.08 s.d. +0.08): {stabil} piksel ({stabil/cnt_pair*100:.2f}%)")
print(f"  Naik (> +0.08): {naik} piksel ({naik/cnt_pair*100:.2f}%)")
