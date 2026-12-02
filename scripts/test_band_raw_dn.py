"""
Audit Uji Nyata Nilai Piksel Band 4 (Red) dan Band 8 (NIR) langsung dari COG AWS Element 84.
Mengecek apakah nilai DN di COG berkisar di 0-1000, apakah offset -0.1 membuat Red SR menjadi <= 0.
"""
import os
import json
import numpy as np
import geopandas as gpd
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

# Buka masker mangrove & batas Pasir Sakti
ds_m = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
arr_m = ds_m.GetRasterBand(1).ReadAsArray()
gt = ds_m.GetGeoTransform()
proj = ds_m.GetProjection()

ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
# Ambil bounding box mangrove Pasir Sakti
mg_gpkg = os.path.join(PROC_DIR, "masker_mangrove.gpkg")
mg_gdf = gpd.read_file(mg_gpkg, layer="masker_mangrove")
mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")
bounds = mg_ps.total_bounds # [minx, miny, maxx, maxy]

print(f"Bounding Box Mangrove Pasir Sakti: {bounds}")

# Ambil satu scene dari bulan Juli (2026-07) di mana 81% bernilai 1.0
with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r") as f:
    stac_data = json.load(f)

# Scene 2026-07-27 S2C tile 48MWU
feat_target = None
for f in stac_data["2026-07"]:
    if "20260727" in f["id"] and "48MWU" in f["id"]:
        feat_target = f
        break

if not feat_target:
    feat_target = stac_data["2026-07"][0]

print(f"\nMemeriksa Scene: {feat_target['id']}")
assets = feat_target["assets"]
red_url = f"/vsicurl/{assets['red']['href']}"
nir_url = f"/vsicurl/{assets['nir']['href']}"
scl_url = f"/vsicurl/{assets['scl']['href']}"

# Warp area kecil (bounds mangrove Pasir Sakti) ke memori
opts_red = gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748")
ds_red = gdal.Warp("", red_url, options=opts_red)
arr_red_dn = ds_red.GetRasterBand(1).ReadAsArray()

ds_nir = gdal.Warp("", nir_url, options=opts_red)
arr_nir_dn = ds_nir.GetRasterBand(1).ReadAsArray()

ds_scl = gdal.Warp("", scl_url, options=gdal.WarpOptions(format="MEM", outputBounds=[bounds[0], bounds[1], bounds[2], bounds[3]], xRes=10.0, yRes=10.0, dstSRS="EPSG:32748", resampleAlg=gdal.GRA_NearestNeighbour))
arr_scl = ds_scl.GetRasterBand(1).ReadAsArray()

print(f"Bentuk array terpotong: {arr_red_dn.shape}")
print(f"Red DN: Min={np.min(arr_red_dn)}, Max={np.max(arr_red_dn)}, P10={np.percentile(arr_red_dn, 10)}, P50={np.percentile(arr_red_dn, 50)}")
print(f"NIR DN: Min={np.min(arr_nir_dn)}, Max={np.max(arr_nir_dn)}, P10={np.percentile(arr_nir_dn, 10)}, P50={np.percentile(arr_nir_dn, 50)}")

# Cek pada piksel vegetasi (SCL == 4 atau 5)
veg_mask = np.isin(arr_scl, [4, 5])
print(f"Jumlah piksel vegetasi (SCL=4,5): {np.sum(veg_mask):,}")

if np.sum(veg_mask) > 0:
    red_veg = arr_red_dn[veg_mask]
    nir_veg = arr_nir_dn[veg_mask]
    print(f"Red DN pada Vegetasi: Min={np.min(red_veg)}, Max={np.max(red_veg)}, P10={np.percentile(red_veg, 10)}, P50={np.percentile(red_veg, 50)}")
    print(f"NIR DN pada Vegetasi: Min={np.min(nir_veg)}, Max={np.max(nir_veg)}, P10={np.percentile(nir_veg, 10)}, P50={np.percentile(nir_veg, 50)}")
    
    # 1. KOREKSI DENGAN OFFSET -0.1 (Seperti di script 07):
    # red_sr = red_dn * 0.0001 - 0.1
    red_sr_with_offset = red_veg.astype(np.float32) * 0.0001 - 0.1
    nir_sr_with_offset = nir_veg.astype(np.float32) * 0.0001 - 0.1
    
    n_red_sr_le_zero = np.sum(red_sr_with_offset <= 0)
    print(f"\n[DENGAN OFFSET -0.1]:")
    print(f"  Piksel di mana Red SR <= 0.0: {n_red_sr_le_zero:,} / {red_veg.size:,} ({n_red_sr_le_zero/red_veg.size*100:.2f}%)")
    
    denom_off = nir_sr_with_offset + red_sr_with_offset
    ndvi_with_off = (nir_sr_with_offset - red_sr_with_offset) / np.where(denom_off > 0.001, denom_off, 1.0)
    n_ge_1 = np.sum(ndvi_with_off >= 1.0)
    print(f"  Piksel NDVI >= 1.0 (sebelum clip): {n_ge_1:,} ({n_ge_1/red_veg.size*100:.2f}%)")
    print(f"  Setelah np.clip: {n_ge_1:,} piksel terpotong menjadi TEPAT 1.0000!")

    # 2. TANPA OFFSET (HANYA SCALE 0.0001):
    # red_sr = red_dn * 0.0001
    red_sr_no_offset = red_veg.astype(np.float32) * 0.0001
    nir_sr_no_offset = nir_veg.astype(np.float32) * 0.0001
    denom_no_off = nir_sr_no_offset + red_sr_no_offset
    ndvi_no_off = (nir_sr_no_offset - red_sr_no_offset) / np.where(denom_no_off > 0.001, denom_no_off, 1.0)
    print(f"\n[TANPA OFFSET (HANYA DN * 0.0001)]:")
    print(f"  NDVI: Min={np.min(ndvi_no_off):.4f}, Max={np.max(ndvi_no_off):.4f}, Mean={np.mean(ndvi_no_off):.4f}, Median={np.median(ndvi_no_off):.4f}")
    print(f"  Piksel NDVI == 1.0: {np.sum(ndvi_no_off == 1.0)}")
    print(f"  Piksel NDVI >= 0.99: {np.sum(ndvi_no_off >= 0.99)}")
    print(f"  Persentil NDVI: P10={np.percentile(ndvi_no_off, 10):.4f}, P25={np.percentile(ndvi_no_off, 25):.4f}, P50={np.percentile(ndvi_no_off, 50):.4f}, P75={np.percentile(ndvi_no_off, 75):.4f}, P90={np.percentile(ndvi_no_off, 90):.4f}")
