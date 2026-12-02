"""
Audit Multi-Bulan Nilai DN Red dan NIR pada Masker Mangrove Pasir Sakti
"""
import os
import json
import numpy as np
import geopandas as gpd
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Batas mangrove Pasir Sakti
ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
mg_gdf = gpd.read_file(os.path.join(PROC_DIR, "masker_mangrove.gpkg"), layer="masker_mangrove")
mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")
bounds = mg_ps.total_bounds

with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r") as f:
    stac_data = json.load(f)

# Cek 1 scene per bulan (Maret, Mei, Juli, September)
test_months = ["2026-03", "2026-05", "2026-07", "2026-09"]

print(f"{'Bulan':<8} | {'Scene ID':<30} | {'Red DN Min-Max':<16} | {'Red DN P50':<10} | {'NIR DN P50':<10} | {'% Red SR<=0':<12} | {'NDVI (raw DN) P50':<18} | {'NDVI (offset) P50':<18}")
print("-" * 135)

for m in test_months:
    # Cari scene 48MWU dengan tutupan awan terendah
    scenes = [s for s in stac_data[m] if "48MWU" in s["id"]]
    scenes.sort(key=lambda x: x["properties"]["eo:cloud_cover"])
    target = scenes[0]
    
    sid = target["id"]
    red_url = f"/vsicurl/{target['assets']['red']['href']}"
    nir_url = f"/vsicurl/{target['assets']['nir']['href']}"
    scl_url = f"/vsicurl/{target['assets']['scl']['href']}"
    
    opts = gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748")
    ds_red = gdal.Warp("", red_url, options=opts)
    ds_nir = gdal.Warp("", nir_url, options=opts)
    ds_scl = gdal.Warp("", scl_url, options=gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour))
    
    arr_red = ds_red.GetRasterBand(1).ReadAsArray()
    arr_nir = ds_nir.GetRasterBand(1).ReadAsArray()
    arr_scl = ds_scl.GetRasterBand(1).ReadAsArray()
    
    # Ambil vegetasi (SCL 4 & 5)
    mask = np.isin(arr_scl, [4, 5]) & (arr_red > 0) & (arr_nir > 0)
    if np.sum(mask) == 0:
        continue
    
    r = arr_red[mask].astype(np.float32)
    n = arr_nir[mask].astype(np.float32)
    
    # Dengan offset (-0.1)
    r_off = r * 0.0001 - 0.1
    n_off = n * 0.0001 - 0.1
    pct_le_0 = np.sum(r_off <= 0) / r.size * 100.0
    
    denom_off = n_off + r_off
    ndvi_off = np.clip((n_off - r_off) / np.where(denom_off > 0.001, denom_off, 1.0), -1.0, 1.0)
    
    # Tanpa offset (raw DN * 0.0001)
    denom_raw = n + r
    ndvi_raw = (n - r) / np.where(denom_raw > 0, denom_raw, 1.0)
    
    print(f"{m:<8} | {sid[:28]:<30} | {int(np.min(r))}-{int(np.max(r)):<10} | {np.median(r):<10.1f} | {np.median(n):<10.1f} | {pct_le_0:<11.2f}% | {np.median(ndvi_raw):<18.4f} | {np.median(ndvi_off):<18.4f}")
