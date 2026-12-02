"""
Analisis Spasial dan Karakteristik Ekologis Piksel yang Dibuang (Red_SR <= 0 / NDVI == 1.0)
Menggunakan data/processed/esa_worldcover_aoi.tif
"""
import os
import numpy as np
import pandas as pd
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")
NDVI_DIR = os.path.join(PROC_DIR, "ndvi_standardized")

# Buka masker mangrove & batas Pasir Sakti
import geopandas as gpd
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
mg_gdf = gpd.read_file(os.path.join(PROC_DIR, "masker_mangrove.gpkg"), layer="masker_mangrove")
mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")

ds_m = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
drv_mem = gdal.GetDriverByName("MEM")
ds_mask_ps = drv_mem.Create("", ds_m.RasterXSize, ds_m.RasterYSize, 1, gdal.GDT_Byte)
ds_mask_ps.SetGeoTransform(ds_m.GetGeoTransform())
ds_mask_ps.SetProjection(ds_m.GetProjection())

tmp_gpkg = os.path.join(ROOT_DIR, "scripts", "temp_spatial_mask2.gpkg")
mg_ps.to_file(tmp_gpkg, driver="GPKG", layer="mg_ps")
ds_src = gdal.OpenEx(tmp_gpkg)
gdal.RasterizeLayer(ds_mask_ps, [1], ds_src.GetLayer(), burn_values=[1])
arr_mask_target = ds_mask_ps.GetRasterBand(1).ReadAsArray() == 1
ds_src = None
if os.path.exists(tmp_gpkg):
    os.remove(tmp_gpkg)

# Warp esa_worldcover_aoi.tif ke geometri yang sama dengan ds_m
esa_aoi = os.path.join(PROC_DIR, "esa_worldcover_aoi.tif")
opts = gdal.WarpOptions(format="MEM", outputBounds=[ds_m.GetGeoTransform()[0], ds_m.GetGeoTransform()[3] + ds_m.GetGeoTransform()[5]*ds_m.RasterYSize, ds_m.GetGeoTransform()[0] + ds_m.GetGeoTransform()[1]*ds_m.RasterXSize, ds_m.GetGeoTransform()[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour)
ds_esa_warp = gdal.Warp("", esa_aoi, options=opts)
arr_esa = ds_esa_warp.GetRasterBand(1).ReadAsArray()

# Analisis untuk beberapa bulan (Maret, Juli, Agustus, September)
test_months = ["2026_03", "2026_07", "2026_08", "2026_09"]
classes = {
    10: "Tree cover",
    20: "Shrubland",
    30: "Grassland",
    40: "Cropland",
    50: "Built-up",
    60: "Bare / sparse vegetation",
    80: "Permanent water bodies",
    90: "Herbaceous wetland",
    95: "Mangroves"
}

for m in test_months:
    fpath = os.path.join(NDVI_DIR, f"NDVI_{m}.tif")
    ds = gdal.Open(fpath)
    b = ds.GetRasterBand(1)
    nd = b.GetNoDataValue()
    arr = b.ReadAsArray()
    
    # Piksel valid
    v = (~np.isnan(arr)) & (arr != nd) & arr_mask_target
    
    # Dibuang (== 1.0)
    disc = v & (arr == 1.0)
    # Dipertahankan (< 1.0 & > -1.0)
    ret = v & (arr < 1.0) & (arr > -1.0)
    
    print(f"\n========================================================")
    print(f"BULAN {m.replace('_', '-')} (Total Bebas Awan: {np.sum(v):,} piksel)")
    print(f"  Piksel Dibuang (Red_SR <= 0): {np.sum(disc):,} ({np.sum(disc)/np.sum(v)*100:.2f}%)")
    print(f"  Piksel Dipertahankan: {np.sum(ret):,} ({np.sum(ret)/np.sum(v)*100:.2f}%)")
    
    esa_disc = arr_esa[disc]
    esa_ret = arr_esa[ret]
    
    print("\n  [Tutupan Lahan ESA pada Piksel DIBUANG]:")
    u_d, c_d = np.unique(esa_disc, return_counts=True)
    for u, c in zip(u_d, c_d):
        c_name = classes.get(u, f"Class {u}")
        print(f"    - {c_name} (Kode {u}): {c:,} piksel ({c/len(esa_disc)*100:.2f}%)")
        
    print("\n  [Tutupan Lahan ESA pada Piksel DIPERTAHANKAN]:")
    u_r, c_r = np.unique(esa_ret, return_counts=True)
    for u, c in zip(u_r, c_r):
        c_name = classes.get(u, f"Class {u}")
        print(f"    - {c_name} (Kode {u}): {c:,} piksel ({c/len(esa_ret)*100:.2f}%)")
