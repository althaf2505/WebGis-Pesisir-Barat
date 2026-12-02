"""
Audit Komprehensif Multitemporal NDVI dan SAVI 7 Bulan (Maret - September 2026)
Membaca langsung scene bebas awan terbaik per bulan atau komposit bulanan dari STAC AWS COG
pada batas kawasan mangrove Kecamatan Pasir Sakti.
"""
import os
import json
import numpy as np
import pandas as pd
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Buka masker mangrove & batas Pasir Sakti
import geopandas as gpd
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
mg_gdf = gpd.read_file(os.path.join(PROC_DIR, "masker_mangrove.gpkg"), layer="masker_mangrove")
mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")
bounds = mg_ps.total_bounds # [minx, miny, maxx, maxy]

with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r") as f:
    stac_data = json.load(f)

# Total piksel masker mangrove Pasir Sakti
ds_m_orig = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
opts_m = gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour)
ds_m = gdal.Warp("", ds_m_orig, options=opts_m)
arr_m = ds_m.GetRasterBand(1).ReadAsArray()

# Rasterize mg_ps tepat
drv_mem = gdal.GetDriverByName("MEM")
ds_mask_ps = drv_mem.Create("", ds_m.RasterXSize, ds_m.RasterYSize, 1, gdal.GDT_Byte)
ds_mask_ps.SetGeoTransform(ds_m.GetGeoTransform())
ds_mask_ps.SetProjection(ds_m.GetProjection())

tmp_gpkg = os.path.join(ROOT_DIR, "scripts", "temp_7m_mask.gpkg")
mg_ps.to_file(tmp_gpkg, driver="GPKG", layer="mg_ps")
ds_src = gdal.OpenEx(tmp_gpkg)
gdal.RasterizeLayer(ds_mask_ps, [1], ds_src.GetLayer(), burn_values=[1])
arr_target = ds_mask_ps.GetRasterBand(1).ReadAsArray() == 1
ds_src = None
if os.path.exists(tmp_gpkg):
    os.remove(tmp_gpkg)

total_mg_pixels = int(np.sum(arr_target))
print(f"Total Piksel Mangrove Pasir Sakti: {total_mg_pixels:,} piksel ({total_mg_pixels*100/10000:.2f} ha)\n")

months = ["2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"]
records = []
monthly_valid_masks_ndvi = {}
monthly_valid_masks_savi = {}

for m in months:
    scenes = stac_data[m]
    # Filter scene tile 48MWU (mencakup Pasir Sakti) dan urutkan berdasarkan tutupan awan terendah
    scenes_mwu = [s for s in scenes if "48MWU" in s["id"]]
    scenes_mwu.sort(key=lambda x: x["properties"]["eo:cloud_cover"])
    best_scene = scenes_mwu[0]
    
    sid = best_scene["id"]
    s_date = best_scene["properties"]["datetime"][:10]
    s_time = best_scene["properties"]["datetime"][11:19]
    s_cc = best_scene["properties"]["eo:cloud_cover"]
    
    red_url = f"/vsicurl/{best_scene['assets']['red']['href']}"
    nir_url = f"/vsicurl/{best_scene['assets']['nir']['href']}"
    scl_url = f"/vsicurl/{best_scene['assets']['scl']['href']}"
    
    opts = gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748")
    ds_r = gdal.Warp("", red_url, options=opts)
    ds_n = gdal.Warp("", nir_url, options=opts)
    ds_s = gdal.Warp("", scl_url, options=gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour))
    
    arr_r_dn = ds_r.GetRasterBand(1).ReadAsArray()
    arr_n_dn = ds_n.GetRasterBand(1).ReadAsArray()
    arr_scl = ds_s.GetRasterBand(1).ReadAsArray()
    
    # Ambil nilai hanya di dalam poligon mangrove Pasir Sakti
    r_dn = arr_r_dn[arr_target]
    n_dn = arr_n_dn[arr_target]
    scl = arr_scl[arr_target]
    
    # Deteksi awan & bayangan awan (SCL = 3, 8, 9, 10, 11)
    is_cloud_shadow = np.isin(scl, [3, 8, 9, 10, 11])
    n_cloud_shadow = int(np.sum(is_cloud_shadow))
    
    # SCL Bebas Awan (Vegetasi=4, Lahan Terbuka=5, Air=6)
    is_clear = np.isin(scl, [4, 5, 6]) & (r_dn > 0) & (n_dn > 0)
    
    # Terapkan kalibrasi resmi ESA (scale 0.0001, offset -0.1)
    r_sr = r_dn.astype(np.float32) * 0.0001 - 0.1
    n_sr = n_dn.astype(np.float32) * 0.0001 - 0.1
    
    # Hitung piksel Red negatif dan NIR negatif pada area bebas awan
    is_r_neg = is_clear & (r_sr <= 0)
    is_n_neg = is_clear & (n_sr <= 0)
    n_r_neg = int(np.sum(is_r_neg))
    n_n_neg = int(np.sum(is_n_neg))
    
    # 1. Kriteria Valid NDVI Murni (Strict Physical):
    # Bebas awan, Red > 0, NIR > 0, dan Denom (NIR + Red) > 0.01
    denom_ndvi = n_sr + r_sr
    v_ndvi = is_clear & (r_sr > 0) & (n_sr > 0) & (denom_ndvi > 0.01)
    n_v_ndvi = int(np.sum(v_ndvi))
    
    # 2. Kriteria Valid SAVI:
    # Bebas awan, Denom (NIR + Red + 0.5) > 0.05
    # (Perhatikan: apakah membolehkan Red_SR <= 0 atau tidak)
    denom_savi = n_sr + r_sr + 0.5
    v_savi = is_clear & (denom_savi > 0.05)
    n_v_savi = int(np.sum(v_savi))
    
    # Hitung Indeks
    if n_v_ndvi > 0:
        ndvi_vals = (n_sr[v_ndvi] - r_sr[v_ndvi]) / denom_ndvi[v_ndvi]
        ndvi_stats = {
            "min": round(float(np.min(ndvi_vals)), 4),
            "max": round(float(np.max(ndvi_vals)), 4),
            "mean": round(float(np.mean(ndvi_vals)), 4),
            "median": round(float(np.median(ndvi_vals)), 4),
            "p25": round(float(np.percentile(ndvi_vals, 25)), 4),
            "p75": round(float(np.percentile(ndvi_vals, 75)), 4)
        }
    else:
        ndvi_stats = {"min": 0, "max": 0, "mean": 0, "median": 0, "p25": 0, "p75": 0}
        
    if n_v_savi > 0:
        savi_vals = ((n_sr[v_savi] - r_sr[v_savi]) / denom_savi[v_savi]) * 1.5
        savi_stats = {
            "min": round(float(np.min(savi_vals)), 4),
            "max": round(float(np.max(savi_vals)), 4),
            "mean": round(float(np.mean(savi_vals)), 4),
            "median": round(float(np.median(savi_vals)), 4),
            "p25": round(float(np.percentile(savi_vals, 25)), 4),
            "p75": round(float(np.percentile(savi_vals, 75)), 4)
        }
    else:
        savi_stats = {"min": 0, "max": 0, "mean": 0, "median": 0, "p25": 0, "p75": 0}
        
    # Simpan masker full untuk analisis CVP
    mask_full_ndvi = np.zeros_like(arr_r_dn, dtype=bool)
    mask_full_ndvi[arr_target] = v_ndvi
    monthly_valid_masks_ndvi[m] = mask_full_ndvi
    
    mask_full_savi = np.zeros_like(arr_r_dn, dtype=bool)
    mask_full_savi[arr_target] = v_savi
    monthly_valid_masks_savi[m] = mask_full_savi
    
    records.append({
        "bulan": m,
        "scene_id": sid,
        "tanggal": s_date,
        "jam_utc": s_time,
        "cloud_scene_pct": round(s_cc, 2),
        "total_piksel_mangrove": total_mg_pixels,
        "piksel_awan_bayangan": n_cloud_shadow,
        "piksel_red_negatif": n_r_neg,
        "piksel_nir_negatif": n_n_neg,
        "piksel_valid_ndvi": n_v_ndvi,
        "cakupan_ndvi_pct": round(n_v_ndvi / total_mg_pixels * 100, 2),
        "ndvi_min": ndvi_stats["min"],
        "ndvi_max": ndvi_stats["max"],
        "ndvi_mean": ndvi_stats["mean"],
        "ndvi_median": ndvi_stats["median"],
        "ndvi_p25": ndvi_stats["p25"],
        "ndvi_p75": ndvi_stats["p75"],
        "piksel_valid_savi": n_v_savi,
        "cakupan_savi_pct": round(n_v_savi / total_mg_pixels * 100, 2),
        "savi_min": savi_stats["min"],
        "savi_max": savi_stats["max"],
        "savi_mean": savi_stats["mean"],
        "savi_median": savi_stats["median"],
        "savi_p25": savi_stats["p25"],
        "savi_p75": savi_stats["p75"]
    })

df_audit = pd.DataFrame(records)
print("=== HASIL AUDIT MULTITEMPORAL NDVI DAN SAVI (7 BULAN 2026) ===")
print(df_audit[['bulan', 'tanggal', 'piksel_awan_bayangan', 'piksel_red_negatif', 'piksel_valid_ndvi', 'cakupan_ndvi_pct', 'ndvi_median', 'piksel_valid_savi', 'cakupan_savi_pct', 'savi_median']].to_string(index=False))

df_audit.to_csv("docs/audit_multitemporal_ndvi_savi_7bulan.csv", index=False)

# Hitung CVP 7 Bulan untuk NDVI vs SAVI
stack_ndvi = np.stack([monthly_valid_masks_ndvi[m] for m in months], axis=0)
cvp_ndvi = int(np.sum(np.all(stack_ndvi, axis=0)))

stack_savi = np.stack([monthly_valid_masks_savi[m] for m in months], axis=0)
cvp_savi = int(np.sum(np.all(stack_savi, axis=0)))

print(f"\n=== COMMON VALID PIXELS (CVP) 7 BULAN ===")
print(f"CVP NDVI Murni: {cvp_ndvi:,} piksel ({cvp_ndvi*100/10000:.2f} ha / {cvp_ndvi/total_mg_pixels*100:.2f}%)")
print(f"CVP SAVI (L=0.5): {cvp_savi:,} piksel ({cvp_savi*100/10000:.2f} ha / {cvp_savi/total_mg_pixels*100:.2f}%)")
