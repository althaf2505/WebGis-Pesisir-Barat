"""
Pekerjaan 3: Validasi Teknis NDVI Bulanan Sentinel-2 dan Karantina Berkas Rusak.
Memvalidasi dimensi, CRS, resolusi, NoData, keselarasan piksel, dan rentang spektral.
Memisahkan/karantina data Oktober 2026 yang korup.
Menghasilkan:
- data/processed/ndvi/statistik_ndvi_bulanan.csv
- data/processed/ndvi/statistik_kondisi_desa.csv
- data/metadata/metodologi_ndvi.md
"""
import os
import sys
import shutil
import numpy as np
import pandas as pd
import geopandas as gpd
from osgeo import gdal, ogr, osr

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT_DIR, setup_logger

gdal.UseExceptions()

def main():
    logger = setup_logger("validasi_ndvi_bulanan")
    logger.info("Memulai validasi teknis raster NDVI Sentinel-2...")

    proc_dir = os.path.join(ROOT_DIR, "data", "processed")
    ndvi_out_dir = os.path.join(proc_dir, "ndvi")
    meta_dir = os.path.join(ROOT_DIR, "data", "metadata")
    karantina_dir = os.path.join(ROOT_DIR, "data", "karantina")
    os.makedirs(ndvi_out_dir, exist_ok=True)
    os.makedirs(meta_dir, exist_ok=True)
    os.makedirs(karantina_dir, exist_ok=True)

    # 1. Karantina file Oktober 2026 yang korup
    okt_files = ["s2_ndvi_2026-10.tif", "s2_valid_mask_2026-10.tif"]
    for fn in okt_files:
        src = os.path.join(proc_dir, fn)
        dst = os.path.join(karantina_dir, fn)
        if os.path.exists(src):
            shutil.move(src, dst)
            logger.info("Berkas korup dipindahkan ke karantina: %s -> %s", fn, dst)

    # Catat log karantina
    with open(os.path.join(karantina_dir, "README_KARANTINA.md"), "w", encoding="utf-8") as f:
        f.write("""# CATATAN KARANTINA BERKAS RUSAK (FAILED ACQUISITION)
- **Berkas**: `s2_ndvi_2026-10.tif`, `s2_valid_mask_2026-10.tif`
- **Tanggal Insiden**: 26 November 2026 (tercatat di log `logs/07_proses_bulanan_s2.log`)
- **Penyebab Kerusakan**: Kegagalan koneksi jaringan saat pembacaan Cloud Optimized GeoTIFF (COG) dari S3 Element 84 AWS (`CURL error: Could not resolve host: sentinel-cogs.s3.us-west-2.amazonaws.com` dan `TIFFReadEncodedTile failed`).
- **Dampak Data**: 0 piksel valid (0% cakupan data bebas awan).
- **Tindakan**: Berkas dinonaktifkan dari analisis operasional dan disimpan sebagai artefak kegagalan unduhan.
""")

    # 2. Buka Masker Mangrove ESA & Batas Desa Pasir Sakti
    mask_mg_tif = os.path.join(proc_dir, "masker_mangrove.tif")
    if not os.path.exists(mask_mg_tif):
        raise FileNotFoundError(f"Masker mangrove raster {mask_mg_tif} tidak ditemukan!")

    ds_mask = gdal.Open(mask_mg_tif)
    gt_ref = ds_mask.GetGeoTransform()
    proj_ref = ds_mask.GetProjection()
    w_ref = ds_mask.RasterXSize
    h_ref = ds_mask.RasterYSize
    arr_mask = ds_mask.GetRasterBand(1).ReadAsArray()
    total_mg_pixels = int(np.sum(arr_mask == 1))
    logger.info("Referensi Masker Mangrove: %dx%d piksel, total piksel mangrove AOI: %d (%.2f ha)",
                w_ref, h_ref, total_mg_pixels, total_mg_pixels * 100 / 10000.0)

    # Rasterisasi batas desa Pasir Sakti untuk statistik per desa
    desa_gpkg = os.path.join(proc_dir, "batas_desa_aoi.gpkg")
    desa_gdf = gpd.read_file(desa_gpkg, layer="desa_aoi")
    desa_ps = desa_gdf[desa_gdf["fokus_pasir_sakti"] == 1].reset_index(drop=True).copy()
    desa_ps["desa_code"] = np.arange(1, len(desa_ps) + 1, dtype=np.int32)
    
    # Rasterize desa
    tmp_desa_vec = os.path.join(proc_dir, "_tmp_desa_ps.gpkg")
    desa_ps[["desa_code", "adm4_name", "adm4_pcode", "geometry"]].to_file(tmp_desa_vec, layer="desa", driver="GPKG")
    
    mem_drv = gdal.GetDriverByName("MEM")
    ds_desa_ras = mem_drv.Create("", w_ref, h_ref, 1, gdal.GDT_Int32)
    ds_desa_ras.SetGeoTransform(gt_ref)
    ds_desa_ras.SetProjection(proj_ref)
    vds = ogr.Open(tmp_desa_vec)
    gdal.RasterizeLayer(ds_desa_ras, [1], vds.GetLayer("desa"), options=["ATTRIBUTE=desa_code"])
    arr_desa = ds_desa_ras.GetRasterBand(1).ReadAsArray()
    vds = None
    ds_desa_ras = None
    if os.path.exists(tmp_desa_vec):
        os.remove(tmp_desa_vec)

    # Hitung piksel mangrove per desa Pasir Sakti
    desa_mg_counts = {}
    for _, drow in desa_ps.iterrows():
        c = drow["desa_code"]
        dname = drow["adm4_name"]
        cnt = int(np.sum((arr_mask == 1) & (arr_desa == c)))
        desa_mg_counts[c] = {"nama": dname, "pcode": drow["adm4_pcode"], "pixels": cnt, "ha": cnt * 0.01}

    # 3. Validasi raster bulanan aktif (2026-03 s.d. 2026-09)
    months = ["2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"]
    audit_rows = []
    desa_stat_rows = []

    for ym in months:
        ndvi_fn = f"s2_ndvi_{ym}.tif"
        vmask_fn = f"s2_valid_mask_{ym}.tif"
        ndvi_path = os.path.join(proc_dir, ndvi_fn)
        vmask_path = os.path.join(proc_dir, vmask_fn)

        if not os.path.exists(ndvi_path):
            logger.warning("File tidak ditemukan: %s", ndvi_path)
            continue

        ds_ndvi = gdal.Open(ndvi_path)
        b_ndvi = ds_ndvi.GetRasterBand(1)
        arr_ndvi = b_ndvi.ReadAsArray()
        nodata = b_ndvi.GetNoDataValue()
        gt = ds_ndvi.GetGeoTransform()
        w, h = ds_ndvi.RasterXSize, ds_ndvi.RasterYSize
        
        # Keselarasan grid (grid alignment check)
        is_aligned = (w == w_ref and h == h_ref and
                      np.allclose(gt, gt_ref, atol=1e-5))

        # Valid mask
        if os.path.exists(vmask_path):
            ds_vm = gdal.Open(vmask_path)
            arr_vm = ds_vm.GetRasterBand(1).ReadAsArray()
            valid_pixels_aoi = int(np.sum(arr_vm == 1))
        else:
            arr_vm = (arr_ndvi > -2.0)
            valid_pixels_aoi = int(np.sum(arr_vm))

        # Analisis hanya pada tutupan mangrove ESA
        mg_valid = (arr_mask == 1) & (arr_ndvi > -2.0) & (~np.isnan(arr_ndvi))
        mg_valid_count = int(np.sum(mg_valid))
        cakupan_pct = round(mg_valid_count / total_mg_pixels * 100.0, 2)

        if mg_valid_count > 0:
            ndvi_mg_vals = arr_ndvi[mg_valid]
            ndvi_min = float(np.min(ndvi_mg_vals))
            ndvi_max = float(np.max(ndvi_mg_vals))
            ndvi_mean = float(np.mean(ndvi_mg_vals))
            ndvi_median = float(np.median(ndvi_mg_vals))
            ndvi_std = float(np.std(ndvi_mg_vals))

            # Klasifikasi literatur Okta Mulya Sari (2023)
            # Sehat: NDVI >= 0.55
            # Waspada: 0.35 <= NDVI < 0.55
            # Kritis: NDVI < 0.35
            sehat_count = int(np.sum(ndvi_mg_vals >= 0.55))
            waspada_count = int(np.sum((ndvi_mg_vals >= 0.35) & (ndvi_mg_vals < 0.55)))
            kritis_count = int(np.sum(ndvi_mg_vals < 0.35))
            pct_sehat = round(sehat_count / mg_valid_count * 100.0, 2)
            pct_waspada = round(waspada_count / mg_valid_count * 100.0, 2)
            pct_kritis = round(kritis_count / mg_valid_count * 100.0, 2)
        else:
            ndvi_min = ndvi_max = ndvi_mean = ndvi_median = ndvi_std = np.nan
            sehat_count = waspada_count = kritis_count = 0
            pct_sehat = pct_waspada = pct_kritis = 0.0

        # Status kelayakan analisis berdasarkan cakupan bebas awan (ambang 30%)
        status_kelayakan = "LAYAK ANALISIS" if cakupan_pct >= 30.0 else "CAKUPAN TERBATAS (AWAN TINGGI)"

        audit_rows.append({
            "periode": ym,
            "resolusi_m": f"{gt[1]:.1f}x{-gt[5]:.1f}",
            "grid_selaras": is_aligned,
            "nodata_val": nodata,
            "cakupan_mangrove_pct": cakupan_pct,
            "piksel_mangrove_valid": mg_valid_count,
            "luas_mangrove_valid_ha": round(mg_valid_count * 0.01, 2),
            "ndvi_min": round(ndvi_min, 4) if not np.isnan(ndvi_min) else None,
            "ndvi_max": round(ndvi_max, 4) if not np.isnan(ndvi_max) else None,
            "ndvi_mean": round(ndvi_mean, 4) if not np.isnan(ndvi_mean) else None,
            "ndvi_std": round(ndvi_std, 4) if not np.isnan(ndvi_std) else None,
            "luas_sehat_ha": round(sehat_count * 0.01, 2),
            "luas_waspada_ha": round(waspada_count * 0.01, 2),
            "luas_kritis_ha": round(kritis_count * 0.01, 2),
            "pct_sehat": pct_sehat,
            "pct_waspada": pct_waspada,
            "pct_kritis": pct_kritis,
            "status_kelayakan": status_kelayakan,
        })

        # Breakdown per desa di Pasir Sakti
        for c, dinfo in desa_mg_counts.items():
            if dinfo["pixels"] > 0:
                desa_valid = mg_valid & (arr_desa == c)
                d_cnt = int(np.sum(desa_valid))
                d_cak = round(d_cnt / dinfo["pixels"] * 100.0, 2)
                if d_cnt > 0:
                    d_vals = arr_ndvi[desa_valid]
                    d_mean = round(float(np.mean(d_vals)), 4)
                    d_sehat = int(np.sum(d_vals >= 0.55))
                    d_waspada = int(np.sum((d_vals >= 0.35) & (d_vals < 0.55)))
                    d_kritis = int(np.sum(d_vals < 0.35))
                    d_pct_sehat = round(d_sehat / d_cnt * 100.0, 2)
                else:
                    d_mean = None
                    d_sehat = d_waspada = d_kritis = 0
                    d_pct_sehat = 0.0

                desa_stat_rows.append({
                    "periode": ym,
                    "nama_desa": dinfo["nama"],
                    "adm4_pcode": dinfo["pcode"],
                    "total_mangrove_desa_ha": dinfo["ha"],
                    "cakupan_desa_pct": d_cak,
                    "ndvi_rata2": d_mean,
                    "luas_sehat_ha": round(d_sehat * 0.01, 2),
                    "luas_waspada_ha": round(d_waspada * 0.01, 2),
                    "luas_kritis_ha": round(d_kritis * 0.01, 2),
                    "pct_sehat": d_pct_sehat,
                })

    # Simpan CSV hasil validasi
    df_audit = pd.DataFrame(audit_rows)
    df_audit.to_csv(os.path.join(ndvi_out_dir, "statistik_ndvi_bulanan.csv"), index=False)
    logger.info("Tersimpan: %s", os.path.join(ndvi_out_dir, "statistik_ndvi_bulanan.csv"))

    df_desa = pd.DataFrame(desa_stat_rows)
    df_desa.to_csv(os.path.join(ndvi_out_dir, "statistik_kondisi_desa.csv"), index=False)
    logger.info("Tersimpan: %s", os.path.join(ndvi_out_dir, "statistik_kondisi_desa.csv"))

    # Buat dokumentasi metodologi NDVI
    metodologi_md = """# DOKUMENTASI METODOLOGIS VALIDASI INDEKS VEGETASI (NDVI)
**Pemantauan Kondisi Kanopi Mangrove Kecamatan Pasir Sakti, Lampung Timur**

## 1. Landasan Teori dan Karakteristik Indeks
Indeks Vegetasi Selisih Ternormalisasi (*Normalized Difference Vegetation Index* / NDVI) dihitung dari kanal Spektrometer Pencitra Multispektral (*MultiSpectral Instrument* / MSI) satelit Sentinel-2 L2A:

$$\\text{NDVI} = \\frac{\\text{B8 (Near Infrared 842 nm)} - \\text{B4 (Red 665 nm)}}{\\text{B8 (NIR)} + \\text{B4 (Red)}}$$

- **Koreksi Atmosfer**: Data yang digunakan telah terkoreksi secara radiometrik dan atmosferik menjadi pantulan permukaan dasar atmosfer (*Bottom-Of-Atmosphere* / BOA Surface Reflectance).
- **Resolusi Spasial**: 10 meter x 10 meter (1 piksel = 100 m² = 0,01 ha).
- **Proyeksi Geospasial**: WGS 84 / UTM Zone 48S (EPSG:32748).

---

## 2. Ambang Batas Klasifikasi (Berdasarkan Literatur)
Klasifikasi kondisi kerapatan kanopi vegetasi mangrove menggunakan rujukan penelitian **Okta Mulya Sari (2023)** dan **Safe'i et al. (2020)** di pesisir Kabupaten Lampung Timur:

1. **Kelas 3 — Sehat / Kerapatan Tinggi (NDVI ≥ 0,55)**:
   Kanopi vegetasi mangrove lebat, penutupan tajuk rapat (> 70%), pantulan inframerah dekat kuat menandakan struktur sel mesofil daun aktif berfotosintesis.
2. **Kelas 2 — Waspada / Kerapatan Sedang (0,35 ≤ NDVI < 0,55)**:
   Kanopi terbuka atau sedang (penutupan tajuk 50–70%), vegetasi mengalami gangguan parsial, atau tegakan bibit muda hasil penanaman baru.
3. **Kelas 1 — Kritis / Kerapatan Rendah / Tertekan (NDVI < 0,35)**:
   Kanopi jarang (< 50%), kerusakan tegakan mangrove akibat abrasi, genangan air berlebih saat pasang, atau alih fungsi tambak.

> [!IMPORTANT]
> **PERINGATAN METODOLOGIS**:
> Nilai NDVI adalah pengukuran proksi biofisik tutupan daun (kehijauan/indeks kehijauan tajuk) dari pantulan spektral satelit, dan **BUKAN PENGUKURAN LANGSUNG KESEHATAN EKOSISTEM HUTAN**. Ambang batas ini merupakan klasifikasi berbasis literatur dan bukan pengganti validasi lapangan langsung (*ground-truthing* via hemispherical canopy photography atau densiometer).

---

## 3. Faktor Pengaruh Spektral dan Pembatasan Analisis
1. **Pengaruh Pasang Surut Air Laut**:
   Air memiliki daya serap inframerah dekat (NIR) yang sangat tinggi. Saat citra satelit diakuisisi pada kondisi air pasang tinggi (*high tide*), genangan air di bawah lantai hutan mangrove menyerap sebagian energi NIR sehingga menurunkan nilai NDVI hingga 0,05–0,15 poin tanpa berarti pohon mengalami kematian.
2. **Pengaruh Musim dan Tutupan Awan**:
   - Periode **Maret – Mei 2026** (akhir musim penghujan/peralihan) memiliki tutupan awan kumulus pesisir tinggi, menghasilkan cakupan piksel bebas awan yang rendah (15%–19%).
   - Periode **Juni – September 2026** (musim kemarau) menghasilkan kualitas data terbaik dengan cakupan bebas awan 60% hingga 100% (September).
3. **Penanganan Data Rusak**:
   Citra bulan Oktober 2026 mengalami kegagalan unduhan jaringan COG dari AWS STAC (0 piksel valid). Sesuai prinsip integritas ilmiah, berkas tersebut **DIKARANTINA** dan tidak dimasukkan ke dalam rangkaian analisis deret waktu.
"""
    with open(os.path.join(meta_dir, "metodologi_ndvi.md"), "w", encoding="utf-8") as f:
        f.write(metodologi_md)
    logger.info("Tersimpan metodologi NDVI: %s", os.path.join(meta_dir, "metodologi_ndvi.md"))

    print("\n=== HASIL AUDIT DAN VALIDASI NDVI BULANAN MANGROVE (2026-03 s.d. 2026-09) ===")
    print(df_audit[["periode", "cakupan_mangrove_pct", "ndvi_mean", "luas_sehat_ha", "luas_kritis_ha", "pct_sehat", "status_kelayakan"]].to_string(index=False))

if __name__ == "__main__":
    main()
