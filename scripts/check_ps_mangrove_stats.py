"""
Analisis statistik detail 7 raster NDVI pada:
1. Seluruh Raster AOI (Global)
2. Masker Mangrove AOI
3. Masker Mangrove Pasir Sakti (Fokus Penelitian: 111.82 ha / 11.182 piksel)
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from osgeo import gdal, ogr

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Buka masker mangrove
ds_m = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
arr_m = ds_m.GetRasterBand(1).ReadAsArray()
gt = ds_m.GetGeoTransform()
proj = ds_m.GetProjection()

# Masker Pasir Sakti
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
tmp_ps_path = os.path.join(PROC_DIR, "_tmp_ps_mask.gpkg")
ps_gdf[["adm3_name", "geometry"]].to_file(tmp_ps_path, layer="ps", driver="GPKG")

mem_drv = gdal.GetDriverByName("MEM")
ds_ps_ras = mem_drv.Create("", ds_m.RasterXSize, ds_m.RasterYSize, 1, gdal.GDT_Byte)
ds_ps_ras.SetGeoTransform(gt)
ds_ps_ras.SetProjection(proj)
vds = ogr.Open(tmp_ps_path)
gdal.RasterizeLayer(ds_ps_ras, [1], vds.GetLayer("ps"), burn_values=[1])
arr_ps = ds_ps_ras.GetRasterBand(1).ReadAsArray()
vds = None
ds_ps_ras = None
if os.path.exists(tmp_ps_path):
    os.remove(tmp_ps_path)

mask_mg_ps = (arr_m == 1) & (arr_ps == 1)
total_mg_ps_pixels = int(np.sum(mask_mg_ps))
print(f"Total Piksel Mangrove Pasir Sakti: {total_mg_ps_pixels:,} ({total_mg_ps_pixels*0.01:.2f} ha)")

months = [
    ("Maret 2026", "2026-03"),
    ("April 2026", "2026-04"),
    ("Mei 2026", "2026-05"),
    ("Juni 2026", "2026-06"),
    ("Juli 2026", "2026-07"),
    ("Agustus 2026", "2026-08"),
    ("September 2026", "2026-09")
]

records = []
for bln, ym in months:
    fn = f"s2_ndvi_{ym}.tif"
    fp = os.path.join(PROC_DIR, fn)
    ds = gdal.Open(fp)
    b = ds.GetRasterBand(1)
    nodata = b.GetNoDataValue()
    arr = b.ReadAsArray()
    
    # Global valid (tidak sama dengan NoData -9999 dan bukan NaN dan rentang -1 s.d. 1)
    valid_global = (arr != nodata) & (~np.isnan(arr)) & (arr >= -1.0) & (arr <= 1.0)
    cnt_global = int(np.sum(valid_global))
    pct_nodata = round((1.0 - cnt_global / arr.size) * 100.0, 2)
    vals_global = arr[valid_global]
    
    # Pasir Sakti Mangrove
    valid_mg_ps = mask_mg_ps & valid_global
    cnt_mg_ps = int(np.sum(valid_mg_ps))
    pct_cov_ps = round((cnt_mg_ps / total_mg_ps_pixels) * 100.0, 2)
    vals_mg_ps = arr[valid_mg_ps] if cnt_mg_ps > 0 else np.array([])
    
    # Status
    # Cek apakah awan menutupi sebagian besar atau tidak
    if pct_cov_ps >= 30.0:
        status = "VALID"
    elif pct_cov_ps > 0:
        status = "PERLU PERBAIKAN (AWAN TINGGI)"
    else:
        status = "TIDAK VALID"
        
    records.append({
        "Bulan": bln,
        "File": fn,
        "Lokasi": fp,
        "Format": ds.GetDriver().ShortName,
        "Resolusi": f"{abs(gt[1]):.1f}m x {abs(gt[5]):.1f}m",
        "CRS": "EPSG:32748",
        "Piksel_Valid_Global": cnt_global,
        "NDVI_Min_Global": round(float(np.min(vals_global)), 4),
        "NDVI_Max_Global": round(float(np.max(vals_global)), 4),
        "NDVI_Mean_Global": round(float(np.mean(vals_global)), 4),
        "Persen_NoData": pct_nodata,
        "Piksel_Mangrove_PS": cnt_mg_ps,
        "Luas_Mangrove_PS_ha": round(cnt_mg_ps * 0.01, 2),
        "Cakupan_Mangrove_PS_pct": pct_cov_ps,
        "NDVI_Mean_Mangrove_PS": round(float(np.mean(vals_mg_ps)), 4) if cnt_mg_ps > 0 else None,
        "NDVI_Min_Mangrove_PS": round(float(np.min(vals_mg_ps)), 4) if cnt_mg_ps > 0 else None,
        "NDVI_Max_Mangrove_PS": round(float(np.max(vals_mg_ps)), 4) if cnt_mg_ps > 0 else None,
        "Status": status
    })

df = pd.DataFrame(records)
print(df[["Bulan", "File", "CRS", "Resolusi", "Piksel_Valid_Global", "NDVI_Min_Global", "NDVI_Max_Global", "NDVI_Mean_Global", "Persen_NoData", "Status"]].to_string())
print("\nDetail Pada Masker Mangrove Pasir Sakti:")
print(df[["Bulan", "Piksel_Mangrove_PS", "Luas_Mangrove_PS_ha", "Cakupan_Mangrove_PS_pct", "NDVI_Min_Mangrove_PS", "NDVI_Max_Mangrove_PS", "NDVI_Mean_Mangrove_PS"]].to_string())
