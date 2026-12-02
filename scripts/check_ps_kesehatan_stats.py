import os
from osgeo import gdal, ogr
import numpy as np

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

kes_path = os.path.join(ROOT_DIR, "data", "processed", "s2_kesehatan_2026-09.tif")
ps_path = os.path.join(ROOT_DIR, "data", "processed", "batas_pasir_sakti.gpkg")

ds_kes = gdal.Open(kes_path)
gt = ds_kes.GetGeoTransform()
proj = ds_kes.GetProjection()
w, h = ds_kes.RasterXSize, ds_kes.RasterYSize
arr_kes = ds_kes.GetRasterBand(1).ReadAsArray()

# Rasterize Pasir Sakti
drv = gdal.GetDriverByName("MEM")
ds_mem = drv.Create("", w, h, 1, gdal.GDT_Byte)
ds_mem.SetGeoTransform(gt)
ds_mem.SetProjection(proj)
ds_mem.GetRasterBand(1).Fill(0)

vds = ogr.Open(ps_path)
vlyr = vds.GetLayer(0)
gdal.RasterizeLayer(ds_mem, [1], vlyr, burn_values=[1])
arr_ps = ds_mem.GetRasterBand(1).ReadAsArray()

mask_ps = (arr_ps == 1) & (arr_kes > 0)
u_ps, c_ps = np.unique(arr_kes[mask_ps], return_counts=True)

print("=== STATISTIK KESEHATAN SEPTEMBER 2026 DI KECAMATAN PASIR SAKTI ===")
total_px = np.sum(c_ps)
print(f"Total piksel mangrove Pasir Sakti: {total_px} ({total_px*0.01:.2f} ha)")
for u, c in zip(u_ps, c_ps):
    label = {1: "Kritis", 2: "Waspada", 3: "Sehat"}.get(u, f"Unknown ({u})")
    ha = c * 0.01
    pct = (c / total_px) * 100.0
    print(f"  Kelas {u} ({label}): {c} piksel ({ha:.2f} ha, {pct:.1f}%)")
