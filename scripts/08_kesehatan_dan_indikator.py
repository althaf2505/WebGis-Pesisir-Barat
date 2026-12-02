"""
Tahap B bagian 2:
1. Menghitung kelas kesehatan mangrove bulanan (Sehat / Waspada / Kritis) dari NDVI + tren bulan ke bulan.
2. Menghitung indikator per desa per bulan (pct_mangrove_sehat, ndvi_rata2, luas_waspada_ha,
   luas_kritis_ha, cakupan_data_pct, peringatan_dini).
3. Memisahkan periode aktif (indikator_waktu.csv) dan periode demo (indikator_waktu_demo.csv).
4. Menghitung & membekukan Natural Breaks (5 kelas) dari gabungan seluruh bulan aktif ke config.yaml.
"""
import os
import sys
import yaml

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, ROOT_DIR, setup_logger

import geopandas as gpd
import numpy as np
import pandas as pd
from osgeo import gdal, ogr, osr

gdal.UseExceptions()


def jenks_breaks(values, n_classes=5):
    """Implementasi algoritma Fisher-Jenks Natural Breaks 1D tanpa dependensi eksternal."""
    vals = np.sort(np.asarray(values, dtype=np.float64))
    vals = vals[~np.isnan(vals)]
    if len(vals) == 0:
        return [0.0, 20.0, 40.0, 60.0, 80.0, 100.0]
    uniq = np.unique(vals)
    if len(uniq) <= n_classes:
        lo, hi = float(vals.min()), float(vals.max())
        if hi <= lo:
            hi = lo + 100.0
        return [round(float(x), 2) for x in np.linspace(lo, hi, n_classes + 1)]

    n = len(vals)
    mat1 = np.zeros((n + 1, n_classes + 1), dtype=np.int64)
    mat2 = np.full((n + 1, n_classes + 1), np.inf, dtype=np.float64)
    for i in range(1, n_classes + 1):
        mat1[1, i] = 1
        mat2[1, i] = 0.0
        for j in range(2, n + 1):
            mat2[j, i] = np.inf

    for l in range(2, n + 1):
        s1 = s2 = w = 0.0
        for m in range(1, l + 1):
            i3 = l - m + 1
            val = vals[i3 - 1]
            s2 += val * val
            s1 += val
            w += 1.0
            v = s2 - (s1 * s1) / w
            i4 = i3 - 1
            if i4 != 0:
                for j in range(2, n_classes + 1):
                    if mat2[l, j] >= (v + mat2[i4, j - 1]):
                        mat1[l, j] = i3
                        mat2[l, j] = v + mat2[i4, j - 1]
        mat1[l, 1] = 1
        mat2[l, 1] = v

    k = n
    kclass = [0.0] * (n_classes + 1)
    kclass[n_classes] = float(vals[-1])
    kclass[0] = float(vals[0])
    count_num = n_classes
    while count_num >= 2:
        idx = int(mat1[k, count_num]) - 2
        kclass[count_num - 1] = float(vals[max(0, idx)])
        k = int(mat1[k, count_num]) - 1
        count_num -= 1
    return [round(x, 2) for x in kclass]


def rasterize_desa(desa_gdf, ref_tif):
    ds_ref = gdal.Open(ref_tif)
    w, h = ds_ref.RasterXSize, ds_ref.RasterYSize
    gt = ds_ref.GetGeoTransform()
    proj = ds_ref.GetProjection()
    ds_ref = None

    desa_gdf = desa_gdf.reset_index(drop=True).copy()
    desa_gdf["desa_idx"] = np.arange(1, len(desa_gdf) + 1, dtype=np.int32)
    tmp_vec = os.path.join("data", "processed", "_tmp_desa_idx.gpkg")
    desa_gdf[["desa_idx", "adm4_pcode", "geometry"]].to_file(tmp_vec, layer="desa_idx", driver="GPKG")

    drv = gdal.GetDriverByName("MEM")
    ds_out = drv.Create("", w, h, 1, gdal.GDT_Int32)
    ds_out.SetGeoTransform(gt)
    ds_out.SetProjection(proj)
    ds_out.GetRasterBand(1).Fill(0)

    vds = ogr.Open(tmp_vec)
    vlyr = vds.GetLayer("desa_idx")
    gdal.RasterizeLayer(ds_out, [1], vlyr, options=["ATTRIBUTE=desa_idx"])
    arr = ds_out.GetRasterBand(1).ReadAsArray()
    vds = None
    ds_out = None
    if os.path.exists(tmp_vec):
        os.remove(tmp_vec)
    return arr, desa_gdf


def classify_month(ndvi_curr, ndvi_prev, mangrove_mask, cfg):
    """Klasifikasi 1=Kritis, 2=Waspada, 3=Sehat, 0=NoData/Non-Mangrove."""
    amb = cfg["kesehatan"]["ambang_ndvi"]
    sehat_min = float(amb["sehat_min"])
    waspada_min = float(amb["waspada_min"])
    tren_drop = float(cfg["kesehatan"]["ambang_tren_turun_kritis"])

    valid = (mangrove_mask == 1) & (ndvi_curr > -2.0) & (~np.isnan(ndvi_curr))
    cls = np.zeros_like(mangrove_mask, dtype=np.uint8)
    cls[valid & (ndvi_curr < waspada_min)] = 1
    cls[valid & (ndvi_curr >= waspada_min) & (ndvi_curr < sehat_min)] = 2
    cls[valid & (ndvi_curr >= sehat_min)] = 3

    if ndvi_prev is not None:
        both = valid & (ndvi_prev > -2.0) & (~np.isnan(ndvi_prev))
        drop = both & ((ndvi_curr - ndvi_prev) <= tren_drop)
        # Turunkan 1 kelas bila terjadi penurunan NDVI tajam dibanding bulan lalu
        cls[drop & (cls == 3)] = 2
        cls[drop & (cls == 2)] = 1
    return cls


def save_class_tif(path, arr, ref_tif):
    ds_ref = gdal.Open(ref_tif)
    drv = gdal.GetDriverByName("GTiff")
    ds = drv.Create(path, ds_ref.RasterXSize, ds_ref.RasterYSize, 1, gdal.GDT_Byte, ["COMPRESS=LZW", "TILED=YES"])
    ds.SetGeoTransform(ds_ref.GetGeoTransform())
    ds.SetProjection(ds_ref.GetProjection())
    b = ds.GetRasterBand(1)
    b.SetNoDataValue(0)
    b.WriteArray(arr)
    ds.FlushCache()
    ds = None
    ds_ref = None


def month_range(start_ym, end_ym):
    y, m = map(int, start_ym.split("-"))
    ey, em = map(int, end_ym.split("-"))
    out = []
    while (y, m) <= (ey, em):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def compute_indicators_for_months(months, desa_arr, desa_gdf, mangrove_mask, ref_tif, cfg, logger):
    rows = []
    prev_ndvi = None
    prev_pct_by_desa = {}

    cak_terbatas = float(cfg["periode"]["cakupan_terbatas"])
    drop_thr = float(cfg["kesehatan"]["peringatan_dini_turun_pct"])
    pixel_ha = 0.01  # 10m x 10m = 100 m2 = 0.01 ha

    # Pre-index piksel mangrove tiap desa
    desa_mg_masks = {}
    for _, r in desa_gdf.iterrows():
        idx = int(r["desa_idx"])
        m_mask = (desa_arr == idx) & (mangrove_mask == 1)
        n_tot = int(np.sum(m_mask))
        if n_tot > 0:
            desa_mg_masks[idx] = m_mask

    for ym in months:
        ndvi_path = os.path.join("data", "processed", f"s2_ndvi_{ym}.tif")
        ds = gdal.Open(ndvi_path)
        ndvi = ds.GetRasterBand(1).ReadAsArray().astype(np.float32)
        ds = None
        ndvi[ndvi <= -9000.0] = np.nan

        cls = classify_month(ndvi, prev_ndvi, mangrove_mask, cfg)
        save_class_tif(os.path.join("data", "processed", f"s2_kesehatan_{ym}.tif"), cls, ref_tif)

        mg_tot_aoi = int(np.sum(mangrove_mask == 1))
        mg_val_aoi = int(np.sum((mangrove_mask == 1) & (~np.isnan(ndvi))))
        cov_aoi = (mg_val_aoi / mg_tot_aoi * 100.0) if mg_tot_aoi > 0 else 0.0
        logger.info("Bulan %s: cakupan mangrove AOI = %.2f%% | Sehat=%d px, Waspada=%d px, Kritis=%d px",
                    ym, cov_aoi, int(np.sum(cls == 3)), int(np.sum(cls == 2)), int(np.sum(cls == 1)))

        for _, r in desa_gdf.iterrows():
            idx = int(r["desa_idx"])
            pcode = r["adm4_pcode"]
            nama = r["adm4_name"]
            kec = r["adm3_name"]
            fokus = bool(r["fokus_pasir_sakti"])

            if idx not in desa_mg_masks:
                rows.append({
                    "periode": ym,
                    "adm4_pcode": pcode,
                    "nama_desa": nama,
                    "nama_kecamatan": kec,
                    "fokus_pasir_sakti": fokus,
                    "luas_masker_mangrove_ha": 0.0,
                    "cakupan_data_pct": np.nan,
                    "status_cakupan": "Tidak Ada Mangrove",
                    "ndvi_rata2": np.nan,
                    "luas_sehat_ha": 0.0,
                    "luas_waspada_ha": 0.0,
                    "luas_kritis_ha": 0.0,
                    "pct_mangrove_sehat": np.nan,
                    "delta_pct_sehat": np.nan,
                    "peringatan_dini": "Tidak",
                    "status_validasi": cfg["kesehatan"]["status_validasi"],
                    "status_kalibrasi": cfg["kesehatan"]["status_kalibrasi"],
                    "sumber": "Sentinel-2 L2A (Earth Search STAC) + ESA WorldCover 2021 + HDX COD-AB",
                })
                continue

            m_mask = desa_mg_masks[idx]
            n_tot = int(np.sum(m_mask))
            cls_d = cls[m_mask]
            ndvi_d = ndvi[m_mask]
            valid_d = ~np.isnan(ndvi_d)
            n_val = int(np.sum(valid_d))
            cov_pct = n_val / n_tot * 100.0

            if cov_pct == 0:
                status_cov = "Data Kosong (Tertutup Awan)"
            elif cov_pct < cak_terbatas:
                status_cov = "Data Terbatas"
            else:
                status_cov = "Memadai"

            n_sehat = int(np.sum(cls_d == 3))
            n_waspada = int(np.sum(cls_d == 2))
            n_kritis = int(np.sum(cls_d == 1))

            ndvi_mean = float(np.nanmean(ndvi_d)) if n_val > 0 else np.nan
            pct_sehat = (n_sehat / n_val * 100.0) if n_val > 0 else np.nan

            prev_pct = prev_pct_by_desa.get(pcode, np.nan)
            delta = (pct_sehat - prev_pct) if (not np.isnan(pct_sehat) and not np.isnan(prev_pct)) else np.nan
            warn = "Ya" if (not np.isnan(delta) and delta <= -drop_thr) else "Tidak"
            if not np.isnan(pct_sehat):
                prev_pct_by_desa[pcode] = pct_sehat

            rows.append({
                "periode": ym,
                "adm4_pcode": pcode,
                "nama_desa": nama,
                "nama_kecamatan": kec,
                "fokus_pasir_sakti": fokus,
                "luas_masker_mangrove_ha": round(n_tot * pixel_ha, 2),
                "cakupan_data_pct": round(cov_pct, 2),
                "status_cakupan": status_cov,
                "ndvi_rata2": round(ndvi_mean, 4) if not np.isnan(ndvi_mean) else np.nan,
                "luas_sehat_ha": round(n_sehat * pixel_ha, 2),
                "luas_waspada_ha": round(n_waspada * pixel_ha, 2),
                "luas_kritis_ha": round(n_kritis * pixel_ha, 2),
                "pct_mangrove_sehat": round(pct_sehat, 2) if not np.isnan(pct_sehat) else np.nan,
                "delta_pct_sehat": round(delta, 2) if not np.isnan(delta) else np.nan,
                "peringatan_dini": warn,
                "status_validasi": cfg["kesehatan"]["status_validasi"],
                "status_kalibrasi": cfg["kesehatan"]["status_kalibrasi"],
                "sumber": "Sentinel-2 L2A (Earth Search STAC) + ESA WorldCover 2021 + HDX COD-AB",
            })

        prev_ndvi = ndvi
    return pd.DataFrame(rows)


def main():
    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("08_kesehatan_dan_indikator")

    ref_tif = os.path.join("data", "processed", "masker_mangrove.tif")
    ds_m = gdal.Open(ref_tif)
    mangrove_mask = ds_m.GetRasterBand(1).ReadAsArray()
    ds_m = None

    desa_gdf = gpd.read_file(os.path.join("data", "processed", "batas_desa_aoi.gpkg"), layer="desa_aoi")
    ps_gdf = gpd.read_file(os.path.join("data", "processed", "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
    desa_arr, desa_gdf = rasterize_desa(desa_gdf, ref_tif)

    # Evaluasi cakupan per bulan untuk periode awal..akhir
    cand_months = month_range(cfg["periode"]["awal"], cfg["periode"]["akhir"])
    cak_min = float(cfg["periode"]["cakupan_minimum"])
    cak_terbatas = float(cfg["periode"]["cakupan_terbatas"])

    ps_indices = set(desa_gdf[desa_gdf["fokus_pasir_sakti"]]["desa_idx"].tolist())
    ps_mg_mask = np.isin(desa_arr, list(ps_indices)) & (mangrove_mask == 1)
    n_ps_mg = int(np.sum(ps_mg_mask))
    n_aoi_mg = int(np.sum(mangrove_mask == 1))

    cov_check = []
    for ym in cand_months:
        ds = gdal.Open(os.path.join("data", "processed", f"s2_ndvi_{ym}.tif"))
        arr = ds.GetRasterBand(1).ReadAsArray()
        ds = None
        val = arr > -9000.0
        cov_aoi = float(np.sum(val & (mangrove_mask == 1)) / n_aoi_mg * 100.0)
        cov_ps = float(np.sum(val & ps_mg_mask) / n_ps_mg * 100.0) if n_ps_mg > 0 else 0.0
        cov_check.append((ym, cov_aoi, cov_ps))
        logger.info("Cek cakupan %s -> AOI: %.2f%% | Pasir Sakti: %.2f%%", ym, cov_aoi, cov_ps)

    # Cek aturan: jika Maret/April cakupan < cakupan_minimum (30%), majukan periode awal dgn min 5 periode berurutan
    active_months = list(cand_months)
    while len(active_months) > int(cfg["periode"]["minimal_berurutan"]):
        first_ym = active_months[0]
        cov_first = next(c[1] for c in cov_check if c[0] == first_ym)
        cov_ps_first = next(c[2] for c in cov_check if c[0] == first_ym)
        if cov_first < cak_min or cov_ps_first < cak_min:
            logger.warning("Cakupan %s di bawah minimum %.1f%% (AOI=%.1f%%, PS=%.1f%%) -> majukan periode awal!",
                           first_ym, cak_min, cov_first, cov_ps_first)
            active_months.pop(0)
        else:
            break

    if active_months[0] != cfg["periode"]["awal"]:
        logger.warning("PERUBAHAN PERIODE AWAL: %s -> %s (total %d periode berurutan)",
                       cfg["periode"]["awal"], active_months[0], len(active_months))
        cfg["periode"]["awal"] = active_months[0]

    demo_ym = cfg["periode"]["demo"]
    all_months_seq = active_months + [demo_ym]

    df_all = compute_indicators_for_months(all_months_seq, desa_arr, desa_gdf, mangrove_mask, ref_tif, cfg, logger)
    df_aktif = df_all[df_all["periode"].isin(active_months)].copy()
    df_demo = df_all[df_all["periode"] == demo_ym].copy()

    out_aktif = os.path.join("data", "processed", "indikator_waktu.csv")
    out_demo = os.path.join("data", "processed", "indikator_waktu_demo.csv")
    df_aktif.to_csv(out_aktif, index=False)
    df_demo.to_csv(out_demo, index=False)
    logger.info("Tersimpan %s (%d baris, %d periode) dan %s (%d baris)",
                out_aktif, len(df_aktif), len(active_months), out_demo, len(df_demo))

    # Hitung dan bekukan Natural Breaks (5 kelas) dari SEMUA bulan aktif digabung (pct_mangrove_sehat)
    valid_pct = df_aktif["pct_mangrove_sehat"].dropna().values
    breaks = jenks_breaks(valid_pct, n_classes=5)
    # Pastikan batas atas mencakup 100.0 dan batas bawah 0.0 jika perlu
    breaks[0] = 0.0
    breaks[-1] = 100.0
    cfg["simbologi"]["p5_natural_breaks_5kelas"] = breaks
    with open(os.path.join(ROOT_DIR, "config.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, sort_keys=False, allow_unicode=True)
    logger.info("Natural Breaks P5 dibekukan di config.yaml: %s", breaks)

    # Ringkasan peringatan dini
    warns = df_aktif[df_aktif["peringatan_dini"] == "Ya"]
    warn_csv = os.path.join("data", "processed", "peringatan_dini.csv")
    warns.to_csv(warn_csv, index=False)
    logger.info("Peringatan dini (%d kejadian desa-bulan) disimpan ke %s", len(warns), warn_csv)


if __name__ == "__main__":
    main()
