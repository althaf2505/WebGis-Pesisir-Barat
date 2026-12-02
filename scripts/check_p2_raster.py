import os
from osgeo import gdal
import numpy as np

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

kes_path = os.path.join(ROOT_DIR, "data", "processed", "s2_kesehatan_2026-09.tif")
ds = gdal.Open(kes_path)
band = ds.GetRasterBand(1)
data = band.ReadAsArray()
nodata = band.GetNoDataValue()
gt = ds.GetGeoTransform()
res_x = abs(gt[1])
res_y = abs(gt[5])
pixel_area_ha = (res_x * res_y) / 10000.0

valid = data != nodata if nodata is not None else ~np.isnan(data)
unique, counts = np.unique(data[valid], return_counts=True)

print("=== RASTER KESEHATAN SEPTEMBER 2026 ===")
print("Path:", kes_path)
print("Projection:", ds.GetProjection())
print("GeoTransform:", gt)
print("Resolution:", res_x, res_y)
print("Nodata value:", nodata)
print("Total valid pixels in raster:", np.sum(valid), f"({np.sum(valid)*pixel_area_ha:.2f} ha)")
print("Unique classes & counts:")
# Kelas: 1=Sehat, 2=Waspada, 3=Kritis atau sebaliknya? Let's check
for u, c in zip(unique, counts):
    ha = c * pixel_area_ha
    print(f"  Class {u}: {c} piksel ({ha:.2f} ha)")

# Cek masking mangrove
mask_path = os.path.join(ROOT_DIR, "data", "processed", "masker_mangrove.gpkg")
print("\nMasker mangrove path:", mask_path)

# Cek NDVI standardized September
ndvi_path = os.path.join(ROOT_DIR, "data", "processed", "ndvi_standardized", "NDVI_2026_09.tif")
if os.path.exists(ndvi_path):
    ds_n = gdal.Open(ndvi_path)
    b_n = ds_n.GetRasterBand(1)
    data_n = b_n.ReadAsArray()
    nd_n = b_n.GetNoDataValue()
    val_n = ~np.isnan(data_n) if nd_n is None else (data_n != nd_n) & ~np.isnan(data_n)
    print("\n=== RASTER NDVI STANDARDIZED 2026_09 ===")
    print("Valid pixels:", np.sum(val_n))
    valid_vals = data_n[val_n]
    print(f"Min: {np.min(valid_vals):.4f}, Max: {np.max(valid_vals):.4f}, Median: {np.median(valid_vals):.4f}")
    # Thresholds: Sehat >= 0.55, Waspada 0.35-0.55, Kritis < 0.35
    sehat_px = np.sum(valid_vals >= 0.55)
    waspada_px = np.sum((valid_vals >= 0.35) & (valid_vals < 0.55))
    kritis_px = np.sum(valid_vals < 0.35)
    print(f"Berdasarkan ambang: Sehat={sehat_px} ({sehat_px*pixel_area_ha:.2f} ha), Waspada={waspada_px} ({waspada_px*pixel_area_ha:.2f} ha), Kritis={kritis_px} ({kritis_px*pixel_area_ha:.2f} ha)")

# Cek raster s2_ndvi_2026-09.tif yang asli
s2_orig = os.path.join(ROOT_DIR, "data", "processed", "s2_ndvi_2026-09.tif")
if os.path.exists(s2_orig):
    ds_o = gdal.Open(s2_orig)
    b_o = ds_o.GetRasterBand(1)
    data_o = b_o.ReadAsArray()
    nd_o = b_o.GetNoDataValue()
    val_o = ~np.isnan(data_o) if nd_o is None else (data_o != nd_o) & ~np.isnan(data_o)
    print("\n=== RASTER S2_NDVI_2026-09 ASLI ===")
    print("Valid pixels:", np.sum(val_o))
    valid_o = data_o[val_o]
    print(f"Min: {np.min(valid_o):.4f}, Max: {np.max(valid_o):.4f}, Median: {np.median(valid_o):.4f}")
    s_o = np.sum(valid_o >= 0.55)
    w_o = np.sum((valid_o >= 0.35) & (valid_o < 0.55))
    k_o = np.sum(valid_o < 0.35)
    print(f"Berdasarkan ambang: Sehat={s_o} ({s_o*pixel_area_ha:.2f} ha), Waspada={w_o} ({w_o*pixel_area_ha:.2f} ha), Kritis={k_o} ({k_o*pixel_area_ha:.2f} ha)")
