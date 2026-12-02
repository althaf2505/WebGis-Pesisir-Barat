"""
Skrip Inspeksi dan Inventarisasi 7 Raster NDVI Bulanan (Maret - September 2026).
Memeriksa kondisi aktual file tanpa mengubah apapun:
1. Nama bulan
2. Nama file raster
3. Lokasi file
4. Format file
5. Resolusi spasial
6. Sistem koordinat (CRS)
7. Jumlah piksel valid
8. Nilai NDVI minimum
9. Nilai NDVI maksimum
10. Nilai NDVI rata-rata
11. Persentase piksel NoData
12. Status data: VALID, PERLU PERBAIKAN, atau TIDAK VALID.
"""
import os
import sys
import numpy as np
import pandas as pd
from osgeo import gdal, osr

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

MONTHS = [
    ("Maret 2026", "2026-03"),
    ("April 2026", "2026-04"),
    ("Mei 2026", "2026-05"),
    ("Juni 2026", "2026-06"),
    ("Juli 2026", "2026-07"),
    ("Agustus 2026", "2026-08"),
    ("September 2026", "2026-09")
]

def inspect():
    results = []
    
    # Periksa juga masker mangrove untuk konteks analisis
    mask_path = os.path.join(PROC_DIR, "masker_mangrove.tif")
    has_mask = os.path.exists(mask_path)
    if has_mask:
        ds_m = gdal.Open(mask_path)
        arr_m = ds_m.GetRasterBand(1).ReadAsArray()
        mg_pixel_total = int(np.sum(arr_m == 1))
        print(f"Masker Mangrove ditemukan: {arr_m.shape}, Total piksel mangrove AOI: {mg_pixel_total}")
    else:
        arr_m = None
        mg_pixel_total = 0

    for nama_bulan, ym in MONTHS:
        fn = f"s2_ndvi_{ym}.tif"
        fpath = os.path.join(PROC_DIR, fn)
        vm_fn = f"s2_valid_mask_{ym}.tif"
        vm_path = os.path.join(PROC_DIR, vm_fn)
        
        if not os.path.exists(fpath):
            results.append({
                "nama_bulan": nama_bulan,
                "nama_file": fn,
                "lokasi_file": fpath,
                "format": "TIDAK DITEMUKAN",
                "resolusi": "-",
                "crs": "-",
                "total_piksel": 0,
                "piksel_valid": 0,
                "ndvi_min": None,
                "ndvi_max": None,
                "ndvi_mean": None,
                "persen_nodata": 100.0,
                "piksel_mangrove_valid": 0,
                "persen_cakupan_mangrove": 0.0,
                "status": "TIDAK VALID"
            })
            continue

        try:
            ds = gdal.Open(fpath)
            driver = ds.GetDriver().ShortName
            gt = ds.GetGeoTransform()
            res_x, res_y = abs(gt[1]), abs(gt[5])
            
            srs = osr.SpatialReference()
            srs.ImportFromWkt(ds.GetProjection())
            auth_name = srs.GetAttrValue("AUTHORITY", 0)
            auth_code = srs.GetAttrValue("AUTHORITY", 1)
            crs_str = f"{auth_name}:{auth_code}" if auth_name and auth_code else srs.GetName()

            b1 = ds.GetRasterBand(1)
            nodata_val = b1.GetNoDataValue()
            arr = b1.ReadAsArray()
            
            total_pixels = arr.size
            
            # Mask valid raster secara global
            # NoData bisa berupa nodata_val atau NaN atau nilai ekstrim di luar [-1, 1]
            if nodata_val is not None and not np.isnan(nodata_val):
                valid_mask = (arr != nodata_val) & (~np.isnan(arr))
            else:
                valid_mask = (~np.isnan(arr))
                
            # Filter valid NDVI range [-1.0, 1.0]
            valid_ndvi_mask = valid_mask & (arr >= -1.0) & (arr <= 1.0)
            valid_count = int(np.sum(valid_ndvi_mask))
            nodata_count = total_pixels - valid_count
            pct_nodata = round((nodata_count / total_pixels) * 100.0, 2)
            
            if valid_count > 0:
                valid_vals = arr[valid_ndvi_mask]
                val_min = round(float(np.min(valid_vals)), 4)
                val_max = round(float(np.max(valid_vals)), 4)
                val_mean = round(float(np.mean(valid_vals)), 4)
            else:
                val_min = val_max = val_mean = None

            # Cek pada area masker mangrove jika ukurannya sama
            if arr_m is not None and arr.shape == arr_m.shape:
                mg_valid_mask = (arr_m == 1) & valid_ndvi_mask
                mg_valid_count = int(np.sum(mg_valid_mask))
                pct_mg_cov = round((mg_valid_count / mg_pixel_total) * 100.0, 2) if mg_pixel_total > 0 else 0.0
                if mg_valid_count > 0:
                    mg_vals = arr[mg_valid_mask]
                    mg_min = round(float(np.min(mg_vals)), 4)
                    mg_max = round(float(np.max(mg_vals)), 4)
                    mg_mean = round(float(np.mean(mg_vals)), 4)
                else:
                    mg_min = mg_max = mg_mean = None
            else:
                mg_valid_count = 0
                pct_mg_cov = 0.0
                mg_min = mg_max = mg_mean = None

            # Evaluasi Status
            # VALID jika CRS EPSG:32748, resolusi 10m, rentang [-1, 1], dan memiliki piksel valid
            if crs_str == "EPSG:32748" and abs(res_x - 10.0) < 0.1 and valid_count > 0:
                if pct_mg_cov > 0:
                    status = "VALID"
                else:
                    status = "PERLU PERBAIKAN"  # Tidak ada cakupan di mangrove (misal tertutup awan 100%)
            else:
                status = "PERLU PERBAIKAN"

            results.append({
                "nama_bulan": nama_bulan,
                "nama_file": fn,
                "lokasi_file": fpath,
                "format": driver,
                "resolusi": f"{res_x:.1f} m x {res_y:.1f} m",
                "crs": crs_str,
                "dimensi": f"{ds.RasterXSize} x {ds.RasterYSize}",
                "total_piksel": total_pixels,
                "piksel_valid": valid_count,
                "ndvi_min": val_min,
                "ndvi_max": val_max,
                "ndvi_mean": val_mean,
                "persen_nodata": pct_nodata,
                "piksel_mangrove_valid": mg_valid_count,
                "persen_cakupan_mangrove": pct_mg_cov,
                "mg_ndvi_min": mg_min,
                "mg_ndvi_max": mg_max,
                "mg_ndvi_mean": mg_mean,
                "status": status
            })

        except Exception as e:
            results.append({
                "nama_bulan": nama_bulan,
                "nama_file": fn,
                "lokasi_file": fpath,
                "format": "ERROR BACA",
                "resolusi": "-",
                "crs": "-",
                "dimensi": "-",
                "total_piksel": 0,
                "piksel_valid": 0,
                "ndvi_min": None,
                "ndvi_max": None,
                "ndvi_mean": None,
                "persen_nodata": 100.0,
                "piksel_mangrove_valid": 0,
                "persen_cakupan_mangrove": 0.0,
                "status": f"TIDAK VALID ({str(e)})"
            })

    df = pd.DataFrame(results)
    out_csv = os.path.join(ROOT_DIR, "NDVI_MONTHLY_INVENTORY.csv")
    df.to_csv(out_csv, index=False)
    print("\n=== HASIL INVENTARISASI 7 RASTER NDVI BULANAN ===")
    for r in results:
        print(f"\n--- {r['nama_bulan']} ({r['nama_file']}) ---")
        print(f"  Format: {r['format']} | CRS: {r['crs']} | Resolusi: {r['resolusi']} | Dimensi: {r.get('dimensi', '-')}")
        print(f"  Piksel Valid Seluruh Raster: {r['piksel_valid']:,} / {r['total_pixels'] if 'total_pixels' in r else r['total_piksel']:,} ({100 - r['persen_nodata']:.2f}%) | NoData: {r['persen_nodata']}%")
        print(f"  NDVI Global: Min={r['ndvi_min']}, Max={r['ndvi_max']}, Mean={r['ndvi_mean']}")
        print(f"  Piksel Mangrove Valid: {r['piksel_mangrove_valid']:,} ({r['persen_cakupan_mangrove']}% dari total {mg_pixel_total:,} piksel mangrove)")
        print(f"  NDVI Mangrove: Min={r['mg_ndvi_min']}, Max={r['mg_ndvi_max']}, Mean={r['mg_ndvi_mean']}")
        print(f"  Status Data: {r['status']}")

if __name__ == "__main__":
    inspect()
