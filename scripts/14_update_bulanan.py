"""
Skrip operasional pembaruan bulanan:
Menerima citra bulan baru (NDVI GeoTIFF, pasangan band Red/NIR/SCL, atau ambil via STAC Earth Search),
memproses masking awan SCL + masker mangrove, menghitung kelas kesehatan + indikator per desa,
memperbarui indikator_waktu.csv (tanpa mengubah breaks P5 yang sudah dibekukan), dan mengecek peringatan dini.

Contoh penggunaan:
  python scripts/14_update_bulanan.py --periode 2026-10 --ndvi-tif data/processed/s2_ndvi_2026-10.tif
  python scripts/14_update_bulanan.py --periode 2026-10 --red-tif ... --nir-tif ... --scl-tif ...
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger
from importlib import import_module

import geopandas as gpd
import numpy as np
import pandas as pd
from osgeo import gdal

gdal.UseExceptions()


def prev_month_str(ym):
    y, m = map(int, ym.split("-"))
    m -= 1
    if m < 1:
        m = 12
        y -= 1
    return f"{y:04d}-{m:02d}"


def warp_to_ref(src_tif, ref_tif, resampling=gdal.GRA_Bilinear, nodata=-9999.0):
    ds_ref = gdal.Open(ref_tif)
    gt = ds_ref.GetGeoTransform()
    w, h = ds_ref.RasterXSize, ds_ref.RasterYSize
    xmin, ymax = gt[0], gt[3]
    xmax, ymin = xmin + w * gt[1], ymax + h * gt[5]
    ds_ref = None

    opts = gdal.WarpOptions(
        format="MEM",
        outputBounds=[xmin, ymin, xmax, ymax],
        width=w,
        height=h,
        dstSRS="EPSG:32748",
        resampleAlg=resampling,
        dstNodata=nodata,
    )
    ds = gdal.Warp("", src_tif, options=opts)
    arr = ds.GetRasterBand(1).ReadAsArray()
    ds = None
    return arr


def main():
    parser = argparse.ArgumentParser(description="Update bulanan indikator kesehatan mangrove per desa.")
    parser.add_argument("--periode", required=True, help="Bulan baru format YYYY-MM, mis. 2026-10")
    parser.add_argument("--ndvi-tif", help="Path GeoTIFF NDVI bulan baru")
    parser.add_argument("--red-tif", help="Path band Red (B04) bulan baru")
    parser.add_argument("--nir-tif", help="Path band NIR (B08) bulan baru")
    parser.add_argument("--scl-tif", help="Opsional: Path band SCL untuk masking awan")
    parser.add_argument("--out-csv", default=os.path.join("data", "processed", "indikator_waktu.csv"),
                        help="Path CSV indikator_waktu target")
    parser.add_argument("--dry-run", action="store_true", help="Hitung tanpa menimpa CSV utama")
    args = parser.parse_args()

    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("14_update_bulanan")

    mod_k = import_module("08_kesehatan_dan_indikator")
    ref_tif = os.path.join("data", "processed", "masker_mangrove.tif")
    ds_m = gdal.Open(ref_tif)
    mangrove_mask = ds_m.GetRasterBand(1).ReadAsArray()
    ds_m = None

    # Siapkan array NDVI bulan baru
    if args.ndvi_tif:
        ndvi = warp_to_ref(args.ndvi_tif, ref_tif, gdal.GRA_Bilinear, -9999.0).astype(np.float32)
        ndvi[ndvi <= -9000.0] = np.nan
    elif args.red_tif and args.nir_tif:
        red = warp_to_ref(args.red_tif, ref_tif, gdal.GRA_Bilinear, 0.0).astype(np.float32)
        nir = warp_to_ref(args.nir_tif, ref_tif, gdal.GRA_Bilinear, 0.0).astype(np.float32)
        valid = (red > 0) & (nir > 0) & ((nir + red) > 0.01)
        if args.scl_tif:
            scl = warp_to_ref(args.scl_tif, ref_tif, gdal.GRA_NearestNeighbour, 0)
            valid &= ~np.isin(scl, cfg["periode"]["scl_awan_ditolak"])
        ndvi = np.where(valid, (nir - red) / np.where(valid, nir + red, 1.0), np.nan).astype(np.float32)
    else:
        raise ValueError("Berikan --ndvi-tif ATAU pasangan --red-tif dan --nir-tif.")

    out_ndvi = os.path.join("data", "processed", f"s2_ndvi_{args.periode}.tif")
    if not args.dry_run and not os.path.exists(out_ndvi):
        mod_07 = import_module("07_proses_bulanan_s2")
        grid = mod_07.get_grid_spec(ref_tif)
        arr_save = np.where(~np.isnan(ndvi), ndvi, -9999.0).astype(np.float32)
        mod_07.write_geotiff(out_ndvi, arr_save, grid, gdal.GDT_Float32, -9999.0)

    # Cari bulan sebelumnya untuk tren
    prev_ym = prev_month_str(args.periode)
    prev_ndvi_path = os.path.join("data", "processed", f"s2_ndvi_{prev_ym}.tif")
    prev_ndvi = None
    if os.path.exists(prev_ndvi_path):
        ds_p = gdal.Open(prev_ndvi_path)
        prev_ndvi = ds_p.GetRasterBand(1).ReadAsArray().astype(np.float32)
        ds_p = None
        prev_ndvi[prev_ndvi <= -9000.0] = np.nan

    cls = mod_k.classify_month(ndvi, prev_ndvi, mangrove_mask, cfg)
    if not args.dry_run:
        mod_k.save_class_tif(os.path.join("data", "processed", f"s2_kesehatan_{args.periode}.tif"), cls, ref_tif)

    desa_gdf = gpd.read_file(os.path.join("data", "processed", "batas_desa_aoi.gpkg"), layer="desa_aoi")
    desa_arr, desa_gdf = mod_k.rasterize_desa(desa_gdf, ref_tif)

    # Ambil nilai bulan sebelumnya dari CSV eksisting untuk peringatan dini
    prev_pct_map = {}
    existing_df = pd.DataFrame()
    if os.path.exists(args.out_csv):
        existing_df = pd.read_csv(args.out_csv)
        prev_rows = existing_df[existing_df["periode"] == prev_ym]
        for _, pr in prev_rows.iterrows():
            if pd.notna(pr.get("pct_mangrove_sehat")):
                prev_pct_map[pr["adm4_pcode"]] = float(pr["pct_mangrove_sehat"])

    cak_terbatas = float(cfg["periode"]["cakupan_terbatas"])
    drop_thr = float(cfg["kesehatan"]["peringatan_dini_turun_pct"])
    pixel_ha = 0.01
    new_rows = []

    for _, r in desa_gdf.iterrows():
        idx = int(r["desa_idx"])
        pcode = r["adm4_pcode"]
        m_mask = (desa_arr == idx) & (mangrove_mask == 1)
        n_tot = int(np.sum(m_mask))
        if n_tot == 0:
            new_rows.append({
                "periode": args.periode, "adm4_pcode": pcode, "nama_desa": r["adm4_name"],
                "nama_kecamatan": r["adm3_name"], "fokus_pasir_sakti": bool(r["fokus_pasir_sakti"]),
                "luas_masker_mangrove_ha": 0.0, "cakupan_data_pct": np.nan,
                "status_cakupan": "Tidak Ada Mangrove", "ndvi_rata2": np.nan,
                "luas_sehat_ha": 0.0, "luas_waspada_ha": 0.0, "luas_kritis_ha": 0.0,
                "pct_mangrove_sehat": np.nan, "delta_pct_sehat": np.nan, "peringatan_dini": "Tidak",
                "status_validasi": cfg["kesehatan"]["status_validasi"],
                "status_kalibrasi": cfg["kesehatan"]["status_kalibrasi"],
                "sumber": "Update Bulanan (14_update_bulanan.py)",
            })
            continue

        ndvi_d = ndvi[m_mask]
        cls_d = cls[m_mask]
        n_val = int(np.sum(~np.isnan(ndvi_d)))
        cov_pct = n_val / n_tot * 100.0
        status_cov = "Data Kosong (Tertutup Awan)" if cov_pct == 0 else ("Data Terbatas" if cov_pct < cak_terbatas else "Memadai")
        n_sehat = int(np.sum(cls_d == 3))
        n_waspada = int(np.sum(cls_d == 2))
        n_kritis = int(np.sum(cls_d == 1))
        ndvi_mean = float(np.nanmean(ndvi_d)) if n_val > 0 else np.nan
        pct_sehat = (n_sehat / n_val * 100.0) if n_val > 0 else np.nan
        prev_pct = prev_pct_map.get(pcode, np.nan)
        delta = (pct_sehat - prev_pct) if (not np.isnan(pct_sehat) and not np.isnan(prev_pct)) else np.nan
        warn = "Ya" if (not np.isnan(delta) and delta <= -drop_thr) else "Tidak"

        new_rows.append({
            "periode": args.periode, "adm4_pcode": pcode, "nama_desa": r["adm4_name"],
            "nama_kecamatan": r["adm3_name"], "fokus_pasir_sakti": bool(r["fokus_pasir_sakti"]),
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
            "sumber": "Update Bulanan (14_update_bulanan.py)",
        })

    new_df = pd.DataFrame(new_rows)
    if args.dry_run:
        logger.info("Dry run %s selesai: %d desa diproses (%d peringatan dini).",
                    args.periode, len(new_df), int((new_df["peringatan_dini"] == "Ya").sum()))
        return

    if len(existing_df) > 0:
        existing_df = existing_df[existing_df["periode"] != args.periode]
        combined = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        combined = new_df
    combined = combined.sort_values(["periode", "adm4_pcode"]).reset_index(drop=True)
    combined.to_csv(args.out_csv, index=False)
    logger.info("Berhasil memperbarui %s dengan periode %s (%d total baris).", args.out_csv, args.periode, len(combined))


if __name__ == "__main__":
    main()
