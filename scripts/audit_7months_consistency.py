"""
Audit Konsistensi 7 Bulan Raster Standar NDVI dan Hitung CVP Eksak
"""
import os
import numpy as np
import pandas as pd
from osgeo import gdal
import geopandas as gpd

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")
NDVI_DIR = os.path.join(PROC_DIR, "ndvi_standardized")

# Buka raster referensi
ds_ref = gdal.Open(os.path.join(NDVI_DIR, "NDVI_2026_09.tif"))
gt_ref = ds_ref.GetGeoTransform()
w_ref = ds_ref.RasterXSize
h_ref = ds_ref.RasterYSize
proj_ref = ds_ref.GetProjection()

# Batas target mangrove Pasir Sakti
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
mg_gdf = gpd.read_file(os.path.join(PROC_DIR, "masker_mangrove.gpkg"), layer="masker_mangrove")
mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")

drv_mem = gdal.GetDriverByName("MEM")
ds_mask_target = drv_mem.Create("", w_ref, h_ref, 1, gdal.GDT_Byte)
ds_mask_target.SetGeoTransform(gt_ref)
ds_mask_target.SetProjection(proj_ref)

tmp_gpkg = os.path.join(ROOT_DIR, "scripts", "temp_7m_mask.gpkg")
mg_ps.to_file(tmp_gpkg, driver="GPKG", layer="mg_ps")
ds_src = gdal.OpenEx(tmp_gpkg)
gdal.RasterizeLayer(ds_mask_target, [1], ds_src.GetLayer(), burn_values=[1])
arr_mask_target = ds_mask_target.GetRasterBand(1).ReadAsArray() == 1
ds_src = None
if os.path.exists(tmp_gpkg):
    os.remove(tmp_gpkg)

total_mg_pixels = int(np.sum(arr_mask_target))
total_mg_ha = total_mg_pixels * 0.01

print(f"Target Mangrove Pasir Sakti: {total_mg_pixels} piksel ({total_mg_ha:.2f} ha)")

months = ["2026_03", "2026_04", "2026_05", "2026_06", "2026_07", "2026_08", "2026_09"]
records = []
valid_masks_pure = []
valid_masks_curr = []

for m in months:
    fpath = os.path.join(NDVI_DIR, f"NDVI_{m}.tif")
    ds = gdal.Open(fpath)
    b = ds.GetRasterBand(1)
    nd = b.GetNoDataValue()
    arr = b.ReadAsArray()
    
    vals = arr[arr_mask_target]
    v_curr = (~np.isnan(vals)) & (vals != nd)
    n_curr = int(np.sum(v_curr))
    
    # Simpan mask 2D untuk CVP
    m_curr_2d = np.zeros_like(arr, dtype=bool)
    m_curr_2d[arr_mask_target] = v_curr
    valid_masks_curr.append(m_curr_2d)
    
    # Valid murni: eksklusi -1.0 dan 1.0
    v_pure = v_curr & (vals > -1.0) & (vals < 1.0)
    n_pure = int(np.sum(v_pure))
    
    m_pure_2d = np.zeros_like(arr, dtype=bool)
    m_pure_2d[arr_mask_target] = v_pure
    valid_masks_pure.append(m_pure_2d)
    
    # Hitung piksel ekstrem
    n_eq_1 = int(np.sum(v_curr & (vals == 1.0)))
    n_eq_m1 = int(np.sum(v_curr & (vals == -1.0)))
    
    pure_vals = vals[v_pure]
    if n_pure > 0:
        min_v = float(np.min(pure_vals))
        p25_v = float(np.percentile(pure_vals, 25))
        med_v = float(np.median(pure_vals))
        mean_v = float(np.mean(pure_vals))
        p75_v = float(np.percentile(pure_vals, 75))
        max_v = float(np.max(pure_vals))
        std_v = float(np.std(pure_vals))
    else:
        min_v = p25_v = med_v = mean_v = p75_v = max_v = std_v = np.nan
        
    records.append({
        "bulan": m.replace("_", "-"),
        "total_target": total_mg_pixels,
        "bebas_awan_piksel": n_curr,
        "bebas_awan_pct": round(n_curr / total_mg_pixels * 100, 2),
        "bebas_awan_ha": round(n_curr * 0.01, 2),
        "clipped_1_piksel": n_eq_1,
        "clipped_1_pct": round(n_eq_1 / total_mg_pixels * 100, 2),
        "clipped_m1_piksel": n_eq_m1,
        "clipped_m1_pct": round(n_eq_m1 / total_mg_pixels * 100, 2),
        "valid_murni_piksel": n_pure,
        "valid_murni_pct": round(n_pure / total_mg_pixels * 100, 2),
        "valid_murni_ha": round(n_pure * 0.01, 2),
        "min": round(min_v, 4),
        "p25": round(p25_v, 4),
        "median": round(med_v, 4),
        "mean": round(mean_v, 4),
        "p75": round(p75_v, 4),
        "max": round(max_v, 4),
        "std": round(std_v, 4)
    })

df_audit = pd.DataFrame(records)
print("=== HASIL AUDIT KONSISTENSI 7 BULAN NDVI STANDAR ===")
print(df_audit.to_string(index=False))

# Hitung CVP
cvp_curr = np.all(np.stack(valid_masks_curr, axis=0), axis=0)
cvp_pure = np.all(np.stack(valid_masks_pure, axis=0), axis=0)

n_cvp_curr = int(np.sum(cvp_curr))
n_cvp_pure = int(np.sum(cvp_pure))

print(f"\nCVP Bebas Awan (termasuk nilai ekstrem): {n_cvp_curr} piksel ({n_cvp_curr*0.01:.2f} ha / {n_cvp_curr/total_mg_pixels*100:.2f}%)")
print(f"CVP Valid Murni (eksklusi -1.0 dan 1.0): {n_cvp_pure} piksel ({n_cvp_pure*0.01:.2f} ha / {n_cvp_pure/total_mg_pixels*100:.2f}%)")
