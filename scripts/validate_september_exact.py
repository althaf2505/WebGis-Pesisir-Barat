"""
Verifikasi Independen Metrik Bulan September 2026
Mengecek ulang klaim 89.09% cakupan valid dan median 0.8597 langsung dari:
1. data/processed/ndvi_standardized/NDVI_2026_09.tif
2. data/processed/s2_ndvi_2026-09.tif
3. data/processed/masker_mangrove.tif
4. data/processed/batas_pasir_sakti.gpkg
"""
import os
import numpy as np
import pandas as pd
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")
NDVI_DIR = os.path.join(PROC_DIR, "ndvi_standardized")

import geopandas as gpd
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
mg_gdf = gpd.read_file(os.path.join(PROC_DIR, "masker_mangrove.gpkg"), layer="masker_mangrove")
mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")

ds_m = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
drv_mem = gdal.GetDriverByName("MEM")
ds_mask_ps = drv_mem.Create("", ds_m.RasterXSize, ds_m.RasterYSize, 1, gdal.GDT_Byte)
ds_mask_ps.SetGeoTransform(ds_m.GetGeoTransform())
ds_mask_ps.SetProjection(ds_m.GetProjection())

tmp_gpkg = os.path.join(ROOT_DIR, "scripts", "temp_val_sep.gpkg")
mg_ps.to_file(tmp_gpkg, driver="GPKG", layer="mg_ps")
ds_src = gdal.OpenEx(tmp_gpkg)
gdal.RasterizeLayer(ds_mask_ps, [1], ds_src.GetLayer(), burn_values=[1])
arr_mask_target = ds_mask_ps.GetRasterBand(1).ReadAsArray() == 1
ds_src = None
if os.path.exists(tmp_gpkg):
    os.remove(tmp_gpkg)

total_target_pixels = int(np.sum(arr_mask_target))
print(f"Total Piksel Mangrove Pasir Sakti: {total_target_pixels:,}")

# 1. Buka NDVI_2026_09.tif
ds_sep = gdal.Open(os.path.join(NDVI_DIR, "NDVI_2026_09.tif"))
b_sep = ds_sep.GetRasterBand(1)
nd_val = b_sep.GetNoDataValue()
arr_sep = b_sep.ReadAsArray()

vals_target = arr_sep[arr_mask_target]
v_all = (~np.isnan(vals_target)) & (vals_target != nd_val)
n_all = int(np.sum(v_all))
print(f"Piksel Bebas Awan (Metode A - Termasuk Clipped): {n_all:,} ({n_all/total_target_pixels*100:.2f}%)")
print(f"  Piksel tepat 1.0000: {np.sum(vals_target[v_all] == 1.0):,} ({np.sum(vals_target[v_all] == 1.0)/n_all*100:.2f}%)")
print(f"  Piksel tepat -1.0000: {np.sum(vals_target[v_all] == -1.0):,} ({np.sum(vals_target[v_all] == -1.0)/n_all*100:.2f}%)")
print(f"  Median Metode A: {np.median(vals_target[v_all]):.4f}")
print(f"  Mean Metode A: {np.mean(vals_target[v_all]):.4f}")

# 2. Jika dieksklusi piksel == 1.0000 dan == -1.0000 (Metode B):
v_excl = v_all & (vals_target < 1.0) & (vals_target > -1.0)
n_excl = int(np.sum(v_excl))
vals_excl = vals_target[v_excl]

print(f"\nPiksel Setelah Eksklusi Nilai Ekstrem (Metode B):")
print(f"  Jumlah Piksel: {n_excl:,}")
print(f"  Persentase Cakupan terhadap Kawasan Mangrove: {n_excl / total_target_pixels * 100:.2f}% (apakah 89.09%?)")
print(f"  Persentase terhadap Piksel Bebas Awan: {n_excl / n_all * 100:.2f}%")
print(f"  Median: {np.median(vals_excl):.4f} (apakah 0.8597?)")
print(f"  Mean: {np.mean(vals_excl):.4f}")
print(f"  Std Dev: {np.std(vals_excl):.4f}")
print(f"  Min: {np.min(vals_excl):.4f}, Max: {np.max(vals_excl):.4f}")
print(f"  P25: {np.percentile(vals_excl, 25):.4f}, P75: {np.percentile(vals_excl, 75):.4f}")
