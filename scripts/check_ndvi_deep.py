"""
Pemeriksaan mendalam nilai NoData, metadata band, dan distribusi nilai pada 7 raster NDVI.
"""
import os
import numpy as np
from osgeo import gdal

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

MONTHS = ["2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"]

for ym in MONTHS:
    fpath = os.path.join(PROC_DIR, f"s2_ndvi_{ym}.tif")
    vm_path = os.path.join(PROC_DIR, f"s2_valid_mask_{ym}.tif")
    
    ds = gdal.Open(fpath)
    b = ds.GetRasterBand(1)
    nodata = b.GetNoDataValue()
    arr = b.ReadAsArray()
    
    # Baca valid mask
    if os.path.exists(vm_path):
        dsvm = gdal.Open(vm_path)
        bvm = dsvm.GetRasterBand(1)
        arr_vm = bvm.ReadAsArray()
        vm_nodata = bvm.GetNoDataValue()
    else:
        arr_vm = None

    print(f"\n=== Bulan: {ym} ===")
    print(f"NoData Value di Header TIF: {nodata}")
    print(f"Bentuk Array: {arr.shape}, Dtype: {arr.dtype}")
    
    # Nilai unik di ujung bawah
    unique_low = np.unique(arr[arr < -0.5])[:5] if np.any(arr < -0.5) else []
    print(f"Contoh nilai < -0.5: {unique_low}")
    
    # Cek nilai jika difilter valid mask
    if arr_vm is not None:
        masked_ndvi = arr[arr_vm == 1]
        print(f"Valid mask piksel=1: {masked_ndvi.size:,}")
        if masked_ndvi.size > 0:
            p1, p5, p50, p95, p99 = np.percentile(masked_ndvi, [1, 5, 50, 95, 99])
            print(f"  NDVI Masked: Min={np.min(masked_ndvi):.4f}, Max={np.max(masked_ndvi):.4f}, Mean={np.mean(masked_ndvi):.4f}")
            print(f"  Persentil: P1={p1:.4f}, P5={p5:.4f}, P50={p50:.4f}, P95={p95:.4f}, P99={p99:.4f}")
    else:
        print("Tidak ada file valid mask!")
