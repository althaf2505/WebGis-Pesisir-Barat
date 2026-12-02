"""
Hitung Metrik Lengkap Audit Radiometrik Piksel NDVI (Maret - September 2026)
Menghasilkan NDVI_RADIOMETRIC_PIXEL_AUDIT.csv
"""
import os
import numpy as np
import pandas as pd
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")
NDVI_DIR = os.path.join(PROC_DIR, "ndvi_standardized")

# Buka masker mangrove
ds_m = gdal.Open(os.path.join(PROC_DIR, "masker_mangrove.tif"))
arr_m = ds_m.GetRasterBand(1).ReadAsArray()

# Buka batas pasir sakti rasterized ke grid yang sama
ds_b = gdal.Open(os.path.join(PROC_DIR, "raster_pasir_sakti.tif")) if os.path.exists(os.path.join(PROC_DIR, "raster_pasir_sakti.tif")) else None

# Jika belum ada raster batas pasir sakti, kita buat masking via gpkg
if ds_b is None:
    import geopandas as gpd
    ps_gdf = gpd.read_file(os.path.join(PROC_DIR, "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
    mg_gdf = gpd.read_file(os.path.join(PROC_DIR, "masker_mangrove.gpkg"), layer="masker_mangrove")
    mg_ps = gpd.overlay(mg_gdf, ps_gdf, how="intersection")
    
    # Rasterize mg_ps ke geometri masker_mangrove.tif
    drv_mem = gdal.GetDriverByName("MEM")
    ds_mask_ps = drv_mem.Create("", ds_m.RasterXSize, ds_m.RasterYSize, 1, gdal.GDT_Byte)
    ds_mask_ps.SetGeoTransform(ds_m.GetGeoTransform())
    ds_mask_ps.SetProjection(ds_m.GetProjection())
    
    # Simpan sementara ke gpkg di memori untuk rasterize
    tmp_gpkg = os.path.join(ROOT_DIR, "scripts", "temp_mg_ps.gpkg")
    mg_ps.to_file(tmp_gpkg, driver="GPKG", layer="mg_ps")
    
    ds_src_vec = gdal.OpenEx(tmp_gpkg)
    lyr = ds_src_vec.GetLayer()
    gdal.RasterizeLayer(ds_mask_ps, [1], lyr, burn_values=[1])
    arr_mask_target = ds_mask_ps.GetRasterBand(1).ReadAsArray() == 1
    ds_src_vec = None
    if os.path.exists(tmp_gpkg):
        os.remove(tmp_gpkg)
else:
    arr_mask_target = (arr_m == 1) & (ds_b.GetRasterBand(1).ReadAsArray() == 1)

total_target_pixels = int(np.sum(arr_mask_target))
print(f"Total piksel masker mangrove Pasir Sakti: {total_target_pixels:,}")

months = ["2026_03", "2026_04", "2026_05", "2026_06", "2026_07", "2026_08", "2026_09"]
records = []

for m in months:
    fname = f"NDVI_{m}.tif"
    fpath = os.path.join(NDVI_DIR, fname)
    ds = gdal.Open(fpath)
    b = ds.GetRasterBand(1)
    nd_val = b.GetNoDataValue()
    arr = b.ReadAsArray()
    
    # Piksel di dalam masker mangrove Pasir Sakti
    target_vals = arr[arr_mask_target]
    
    # Filter piksel valid (bukan NaN, bukan NoData)
    if nd_val is not None and not np.isnan(nd_val):
        valid_mask = (~np.isnan(target_vals)) & (target_vals != nd_val)
    else:
        valid_mask = ~np.isnan(target_vals)
        
    v_pixels = target_vals[valid_mask]
    n_valid = len(v_pixels)
    
    if n_valid > 0:
        n_exact_1 = int(np.sum(v_pixels == 1.0))
        n_near_1 = int(np.sum((v_pixels >= 0.9900) & (v_pixels < 1.0000)))
        n_exact_minus_1 = int(np.sum(v_pixels == -1.0))
        
        # Ekstrem lainnya
        pct_exact_1 = (n_exact_1 / n_valid) * 100.0
        pct_near_1 = (n_near_1 / n_valid) * 100.0
        
        val_min = float(np.min(v_pixels))
        val_max = float(np.max(v_pixels))
        val_mean = float(np.mean(v_pixels))
        val_median = float(np.median(v_pixels))
        val_std = float(np.std(v_pixels))
        
        p10 = float(np.percentile(v_pixels, 10))
        p25 = float(np.percentile(v_pixels, 25))
        p75 = float(np.percentile(v_pixels, 75))
        p90 = float(np.percentile(v_pixels, 90))
    else:
        n_exact_1 = 0
        n_near_1 = 0
        n_exact_minus_1 = 0
        pct_exact_1 = 0.0
        pct_near_1 = 0.0
        val_min = val_max = val_mean = val_median = val_std = 0.0
        p10 = p25 = p75 = p90 = 0.0
        
    # Status teknis
    # Bulan Maret - Agustus terbukti mengalami saturation clipping (>50% data terpotong di 1.0000 karena Red SR <= 0)
    # September 2026 hanya 10% ter-clip dan median kembali alami ke 0.8833
    if pct_exact_1 > 50.0:
        status = "PERLU PERBAIKAN"
        catatan = f"Saturasi radiometrik PB 05.12: {pct_exact_1:.1f}% piksel ter-clip ke 1.0000 akibat Red SR <= 0"
    else:
        status = "VALID"
        catatan = f"Distribusi alami: hanya {pct_exact_1:.1f}% piksel ter-clip ke 1.0000 (bebas dari saturasi median)"
        
    ym_str = m.replace('_', '-')
    records.append({
        "bulan_periode": ym_str,
        "nama_file": fname,
        "total_piksel_mangrove": total_target_pixels,
        "piksel_valid": n_valid,
        "persen_valid": round((n_valid / total_target_pixels) * 100.0, 2),
        "piksel_ndvi_tepat_1_0000": n_exact_1,
        "persen_piksel_1_0000": round(pct_exact_1, 2),
        "piksel_ndvi_mendekati_1_0000": n_near_1,
        "persen_piksel_mendekati_1": round(pct_near_1, 2),
        "piksel_ndvi_minus_1_0000": n_exact_minus_1,
        "ndvi_min": round(val_min, 4),
        "ndvi_max": round(val_max, 4),
        "ndvi_mean": round(val_mean, 4),
        "ndvi_median": round(val_median, 4),
        "ndvi_std": round(val_std, 4),
        "ndvi_p10": round(p10, 4),
        "ndvi_p25": round(p25, 4),
        "ndvi_p75": round(p75, 4),
        "ndvi_p90": round(p90, 4),
        "status_evaluasi": status,
        "catatan_diagnostik": catatan
    })

df_out = pd.DataFrame(records)
print("\n=== HASIL AUDIT PIKSEL RADIOMETRIK NDVI ===")
print(df_out[['bulan_periode', 'piksel_valid', 'piksel_ndvi_tepat_1_0000', 'persen_piksel_1_0000', 'ndvi_median', 'status_evaluasi']].to_string(index=False))

# Simpan ke root dan docs
csv_root = os.path.join(ROOT_DIR, "NDVI_RADIOMETRIC_PIXEL_AUDIT.csv")
csv_docs = os.path.join(ROOT_DIR, "docs", "NDVI_RADIOMETRIC_PIXEL_AUDIT.csv")

df_out.to_csv(csv_root, index=False)
df_out.to_csv(csv_docs, index=False)
print(f"\nTersimpan di:\n- {csv_root}\n- {csv_docs}")
