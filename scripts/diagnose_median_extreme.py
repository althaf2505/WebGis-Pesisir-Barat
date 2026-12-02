"""
Skrip Diagnostik Mendalam: Mengapa median = 1.0000 dan min = -1.0000?
Memeriksa distribusi nilai NDVI pada masker mangrove Pasir Sakti dan seluruh raster.
"""
import os
import numpy as np
import geopandas as gpd
from osgeo import gdal, ogr

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Buka masker mangrove & batas Pasir Sakti
ds_m = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
arr_m = ds_m.GetRasterBand(1).ReadAsArray()
gt = ds_m.GetGeoTransform()
proj = ds_m.GetProjection()

ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
tmp_ps = os.path.join(PROC_DIR, "_tmp_ps_diag.gpkg")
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

mask_mg_ps = (arr_m == 1) & (arr_ps == 1)
total_ps = int(np.sum(mask_mg_ps))

months = ["2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"]

print(f"Total Piksel Mangrove Pasir Sakti: {total_ps:,}\n")

for ym in months:
    fp = os.path.join(PROC_DIR, f"s2_ndvi_{ym}.tif")
    ds = gdal.Open(fp)
    b = ds.GetRasterBand(1)
    nodata = b.GetNoDataValue()
    arr = b.ReadAsArray()
    
    # Ambil piksel mangrove Pasir Sakti yang bukan NoData
    valid = mask_mg_ps & (arr != nodata) & (~np.isnan(arr)) & (arr >= -1.0) & (arr <= 1.0)
    vals = arr[valid]
    
    cnt = vals.size
    if cnt == 0:
        print(f"Bulan {ym}: 0 piksel valid!")
        continue
        
    n_exact_1 = int(np.sum(vals == 1.0))
    n_exact_minus_1 = int(np.sum(vals == -1.0))
    n_gt_0_99 = int(np.sum(vals >= 0.99))
    n_lt_0 = int(np.sum(vals < 0))
    n_0_to_0_35 = int(np.sum((vals >= 0) & (vals < 0.35)))
    n_0_35_to_0_55 = int(np.sum((vals >= 0.35) & (vals < 0.55)))
    n_0_55_to_0_99 = int(np.sum((vals >= 0.55) & (vals < 0.99)))
    
    # Histogram sederhana
    print(f"=== BULAN {ym} (Total Valid: {cnt:,} piksel) ===")
    print(f"  Piksel TEPAT 1.0000: {n_exact_1:,} ({n_exact_1/cnt*100:.2f}%)")
    print(f"  Piksel >= 0.99 (hampir 1): {n_gt_0_99:,} ({n_gt_0_99/cnt*100:.2f}%)")
    print(f"  Piksel TEPAT -1.0000: {n_exact_minus_1:,} ({n_exact_minus_1/cnt*100:.2f}%)")
    print(f"  Piksel < 0 (Air/Lumpur/Basah): {n_lt_0:,} ({n_lt_0/cnt*100:.2f}%)")
    print(f"  Distribusi: [ <0 ]: {n_lt_0} | [ 0-0.35 ]: {n_0_to_0_35} | [ 0.35-0.55 ]: {n_0_35_to_0_55} | [ 0.55-0.99 ]: {n_0_55_to_0_99} | [ >=0.99 ]: {n_gt_0_99}")
    print(f"  Kuantil: Min={np.min(vals):.4f}, P10={np.percentile(vals, 10):.4f}, P25={np.percentile(vals, 25):.4f}, Median(P50)={np.median(vals):.4f}, P75={np.percentile(vals, 75):.4f}, P90={np.percentile(vals, 90):.4f}, Max={np.max(vals):.4f}")
    print(f"  Rata-rata: {np.mean(vals):.4f}, Std: {np.std(vals):.4f}\n")
