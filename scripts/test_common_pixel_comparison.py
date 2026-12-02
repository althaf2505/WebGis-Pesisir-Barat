"""
Pengujian Ilmiah: Perbandingan Maret vs September 2026 pada Piksel Bersama (Common Valid Pixels)
Memastikan apakah perbandingan vegetasi valid secara spasial pada piksel yang sama.
"""
import os
import numpy as np
from osgeo import gdal

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Buka masker mangrove & batas Pasir Sakti
ds_m = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
arr_m = ds_m.GetRasterBand(1).ReadAsArray()

# Buka raster Maret dan September
ds_mar = gdal.Open(os.path.join(PROC_DIR, "s2_ndvi_2026-03.tif"))
arr_mar = ds_mar.GetRasterBand(1).ReadAsArray()

ds_sep = gdal.Open(os.path.join(PROC_DIR, "s2_ndvi_2026-09.tif"))
arr_sep = ds_sep.GetRasterBand(1).ReadAsArray()

# Piksel mangrove yang valid di Maret DAN valid di September
common_valid = (arr_m == 1) & (arr_mar != -9999.0) & (arr_sep != -9999.0) & (~np.isnan(arr_mar)) & (~np.isnan(arr_sep))
cnt_common = int(np.sum(common_valid))

print(f"Piksel Mangrove Bersama yang Valid di Maret & September: {cnt_common:,} piksel ({cnt_common*0.01:.2f} ha)")

if cnt_common > 0:
    v_mar = arr_mar[common_valid]
    v_sep = arr_sep[common_valid]
    diff = v_sep - v_mar  # Delta NDVI (Sept - Maret)
    
    print(f"Rata-rata NDVI Maret (pada piksel bersama): {np.mean(v_mar):.4f}")
    print(f"Rata-rata NDVI September (pada piksel bersama): {np.mean(v_sep):.4f}")
    print(f"Rata-rata Perubahan Delta NDVI: {np.mean(diff):.4f}")
    
    turun = np.sum(diff < -0.1)
    stabil = np.sum((diff >= -0.1) & (diff <= 0.1))
    naik = np.sum(diff > 0.1)
    
    print(f"Piksel Menurun (Delta < -0.1): {turun} ({turun/cnt_common*100:.2f}%)")
    print(f"Piksel Stabil (-0.1 <= Delta <= 0.1): {stabil} ({stabil/cnt_common*100:.2f}%)")
    print(f"Piksel Meningkat (Delta > 0.1): {naik} ({naik/cnt_common*100:.2f}%)")
