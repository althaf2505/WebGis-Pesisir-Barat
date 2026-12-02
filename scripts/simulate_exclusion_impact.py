"""
Simulasi Kuantitatif Dampak Pengeluaran Piksel Reflektansi Tidak Valid (NDVI == 1.0000)
pada Ketujuh Bulan Pemantauan (Maret - September 2026)
"""
import os
import numpy as np
import pandas as pd
from osgeo import gdal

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

tmp_gpkg = os.path.join(ROOT_DIR, "scripts", "temp_sim_mask.gpkg")
mg_ps.to_file(tmp_gpkg, driver="GPKG", layer="mg_ps")
ds_src = gdal.OpenEx(tmp_gpkg)
gdal.RasterizeLayer(ds_mask_ps, [1], ds_src.GetLayer(), burn_values=[1])
arr_mask_target = ds_mask_ps.GetRasterBand(1).ReadAsArray() == 1
ds_src = None
if os.path.exists(tmp_gpkg):
    os.remove(tmp_gpkg)

total_mg_pixels = int(np.sum(arr_mask_target))
total_mg_ha = total_mg_pixels * 100.0 / 10000.0 # 10m x 10m = 100 m2 per piksel

months = ["2026_03", "2026_04", "2026_05", "2026_06", "2026_07", "2026_08", "2026_09"]
data_arrays = {}
valid_masks_current = {}
valid_masks_scenario_exclude = {}

print(f"Total Luas Kawasan Mangrove Pasir Sakti: {total_mg_pixels:,} piksel ({total_mg_ha:.2f} ha)\n")

records = []

for m in months:
    fpath = os.path.join(NDVI_DIR, f"NDVI_{m}.tif")
    ds = gdal.Open(fpath)
    b = ds.GetRasterBand(1)
    nd = b.GetNoDataValue()
    arr = b.ReadAsArray()
    data_arrays[m] = arr
    
    # Target mangrove
    vals = arr[arr_mask_target]
    
    # 1. Masker Valid Saat Ini (termasuk yang 1.0000)
    v_curr = (~np.isnan(vals)) & (vals != nd)
    valid_masks_current[m] = np.zeros_like(arr, dtype=bool)
    valid_masks_current[m][arr_mask_target] = v_curr
    
    n_curr = int(np.sum(v_curr))
    curr_vals = vals[v_curr]
    mean_curr = float(np.mean(curr_vals))
    med_curr = float(np.median(curr_vals))
    
    # 2. Skenario Eksklusi Ketat: Buang piksel == 1.0000 (karena Red SR <= 0) dan piksel == -1.0000
    v_excl = v_curr & (vals < 1.0) & (vals > -1.0)
    valid_masks_scenario_exclude[m] = np.zeros_like(arr, dtype=bool)
    valid_masks_scenario_exclude[m][arr_mask_target] = v_excl
    
    n_excl = int(np.sum(v_excl))
    excl_vals = vals[v_excl]
    
    if n_excl > 0:
        mean_excl = float(np.mean(excl_vals))
        med_excl = float(np.median(excl_vals))
        p25_excl = float(np.percentile(excl_vals, 25))
        p75_excl = float(np.percentile(excl_vals, 75))
    else:
        mean_excl = med_excl = p25_excl = p75_excl = 0.0
        
    records.append({
        "bulan": m.replace('_', '-'),
        "piksel_saat_ini": n_curr,
        "cakupan_saat_ini_pct": round(n_curr / total_mg_pixels * 100, 2),
        "mean_saat_ini": round(mean_curr, 4),
        "median_saat_ini": round(med_curr, 4),
        "piksel_setelah_eksklusi": n_excl,
        "cakupan_setelah_eksklusi_pct": round(n_excl / total_mg_pixels * 100, 2),
        "penurunan_piksel_pct": round((n_curr - n_excl) / n_curr * 100, 2),
        "mean_setelah_eksklusi": round(mean_excl, 4),
        "median_setelah_eksklusi": round(med_excl, 4),
        "luas_ha_tersisa": round(n_excl * 100 / 10000, 2)
    })

df_res = pd.DataFrame(records)
print("=== PERBANDINGAN SEBELUM DAN SESUDAH EKSKLUSI PIKSEL RED_SR <= 0 (NDVI == 1.0) ===")
print(df_res.to_string(index=False))

# Hitung Common Valid Pixels (CVP) 7 Bulan
# Saat ini:
stack_curr = np.stack([valid_masks_current[m] for m in months], axis=0)
cvp_curr = np.sum(np.all(stack_curr, axis=0))

# Setelah eksklusi:
stack_excl = np.stack([valid_masks_scenario_exclude[m] for m in months], axis=0)
cvp_excl = np.sum(np.all(stack_excl, axis=0))

print(f"\n=== COMMON VALID PIXELS (CVP) 7 BULAN (MARET - SEPTEMBER) ===")
print(f"CVP Saat Ini: {cvp_curr:,} piksel ({cvp_curr*100/10000:.2f} ha) -> {cvp_curr/total_mg_pixels*100:.2f}% dari kawasan mangrove")
print(f"CVP Setelah Eksklusi: {cvp_excl:,} piksel ({cvp_excl*100/10000:.2f} ha) -> {cvp_excl/total_mg_pixels*100:.2f}% dari kawasan mangrove")
print(f"Penurunan CVP: {cvp_curr - cvp_excl:,} piksel ({((cvp_curr - cvp_excl)/cvp_curr)*100:.2f}% hilang)")

df_res.to_csv("docs/simulasi_eksklusi_radiometrik.csv", index=False)
