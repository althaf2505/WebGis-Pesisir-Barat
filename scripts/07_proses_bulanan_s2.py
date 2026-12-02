"""
Tahap B bagian 1 (versi paralel cepat):
Membentuk komposit median bulanan Sentinel-2 L2A (2026-03 s.d. 2026-10) menggunakan /vsicurl/ COG
secara paralel (ThreadPoolExecutor), masking awan/bayangan menggunakan band SCL, menghitung NDVI,
dan mencatat seluruh scene yang dipakai ke docs/katalog_citra.csv.
"""
import concurrent.futures
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger

import numpy as np
from osgeo import gdal

gdal.UseExceptions()
gdal.SetConfigOption("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
gdal.SetConfigOption("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif,.TIF")
gdal.SetConfigOption("VSI_CACHE", "TRUE")
gdal.SetConfigOption("VSI_CACHE_SIZE", "32000000")
gdal.SetConfigOption("GDAL_HTTP_TIMEOUT", "30")
gdal.SetConfigOption("GDAL_HTTP_MAX_RETRY", "2")
gdal.SetConfigOption("GDAL_HTTP_RETRY_DELAY", "1")
gdal.SetConfigOption("GDAL_HTTP_MULTIPLEX", "NO")


def get_grid_spec(ref_tif):
    ds = gdal.Open(ref_tif)
    gt = ds.GetGeoTransform()
    w, h = ds.RasterXSize, ds.RasterYSize
    proj = ds.GetProjection()
    xmin, ymax = gt[0], gt[3]
    xmax, ymin = xmin + w * gt[1], ymax + h * gt[5]
    ds = None
    return {"w": w, "h": h, "gt": gt, "proj": proj, "bounds": [xmin, ymin, xmax, ymax]}


def warp_vsicurl_to_mem(href, grid, resampling=gdal.GRA_NearestNeighbour, nodata=0):
    vsi_path = f"/vsicurl/{href}"
    opts = gdal.WarpOptions(
        format="MEM",
        outputBounds=grid["bounds"],
        width=grid["w"],
        height=grid["h"],
        dstSRS="EPSG:32748",
        resampleAlg=resampling,
        dstNodata=nodata,
    )
    ds = gdal.Warp("", vsi_path, options=opts)
    arr = ds.GetRasterBand(1).ReadAsArray()
    ds = None
    return arr


def get_scale_offset(asset_dict):
    rb = asset_dict.get("raster:bands", [{}])
    scale = float(rb[0].get("scale", 0.0001))
    offset = float(rb[0].get("offset", 0.0))
    return scale, offset


def write_geotiff(path, arr, grid, dtype=gdal.GDT_Float32, nodata=-9999.0):
    drv = gdal.GetDriverByName("GTiff")
    ds = drv.Create(path, grid["w"], grid["h"], 1, dtype, ["COMPRESS=LZW", "TILED=YES"])
    ds.SetGeoTransform(grid["gt"])
    ds.SetProjection(grid["proj"])
    b = ds.GetRasterBand(1)
    b.SetNoDataValue(nodata)
    b.WriteArray(arr)
    ds.FlushCache()
    ds = None


def fetch_scene_ndvi(tile, cc, feat, grid, scl_reject):
    assets = feat.get("assets", {})
    if not all(k in assets for k in ("red", "nir", "scl")):
        return None
    red_dn = warp_vsicurl_to_mem(assets["red"]["href"], grid, gdal.GRA_Bilinear, 0)
    nir_dn = warp_vsicurl_to_mem(assets["nir"]["href"], grid, gdal.GRA_Bilinear, 0)
    scl = warp_vsicurl_to_mem(assets["scl"]["href"], grid, gdal.GRA_NearestNeighbour, 0)

    sr_scale_r, sr_off_r = get_scale_offset(assets["red"])
    sr_scale_n, sr_off_n = get_scale_offset(assets["nir"])
    red_sr = red_dn.astype(np.float32) * sr_scale_r + sr_off_r
    nir_sr = nir_dn.astype(np.float32) * sr_scale_n + sr_off_n

    valid = (red_dn > 0) & (nir_dn > 0) & (~np.isin(scl, scl_reject))
    denom = nir_sr + red_sr
    valid &= (denom > 0.01) & (red_sr > -0.05) & (nir_sr > -0.05)

    ndvi_tile = np.where(valid, (nir_sr - red_sr) / np.where(valid, denom, 1.0), np.nan)
    ndvi_tile = np.clip(ndvi_tile, -1.0, 1.0).astype(np.float32)
    meta = {
        "scene_id": feat.get("id"),
        "product_id": feat.get("properties", {}).get("s2:product_uri", feat.get("id")),
        "tanggal_akuisisi": feat.get("properties", {}).get("datetime", "")[:10],
        "tile": tile,
        "persen_awan": round(cc, 2),
        "sumber_stac": "Earth Search Sentinel-2 L2A (COG)",
    }
    return ndvi_tile, valid, meta


def process_month(ym, feats, grid, mangrove_mask, scl_reject, logger, max_dates=4):
    out_ndvi = os.path.join("data", "processed", f"s2_ndvi_{ym}.tif")
    out_cov = os.path.join("data", "processed", f"s2_valid_mask_{ym}.tif")

    by_date = {}
    for f in feats:
        p = f.get("properties", {})
        dt = p.get("datetime", "")[:10]
        tile = p.get("grid:code", "")
        cc = float(p.get("eo:cloud_cover", 100.0))
        by_date.setdefault(dt, {})[tile] = (cc, f)

    date_scores = []
    for dt, tile_map in by_date.items():
        avg_cc = sum(v[0] for v in tile_map.values()) / len(tile_map)
        date_scores.append((avg_cc, -len(tile_map), dt, tile_map))
    date_scores.sort()

    selected = [d for d in date_scores if d[0] <= 85.0][:max_dates]
    if not selected:
        selected = date_scores[:min(4, len(date_scores))]

    # Unduh paralel semua scene terpilih bulan ini
    jobs = []
    for _, _, dt, tile_map in selected:
        for tile, (cc, feat) in sorted(tile_map.items()):
            jobs.append((dt, tile, cc, feat))

    results_by_date = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        fut_map = {ex.submit(fetch_scene_ndvi, tile, cc, feat, grid, scl_reject): (dt, tile) for dt, tile, cc, feat in jobs}
        for fut in concurrent.futures.as_completed(fut_map):
            dt, tile = fut_map[fut]
            try:
                res = fut.result()
                if res is not None:
                    results_by_date.setdefault(dt, []).append(res)
                    logger.info("  [%s] ok %s %s (cc=%.1f%%)", ym, dt, tile, res[2]["persen_awan"])
            except Exception as e:
                logger.warning("Gagal COG %s %s %s: %s", ym, dt, tile, e)

    ndvi_stack = []
    used_scenes = []
    for dt in sorted(results_by_date.keys()):
        date_ndvi = np.full((grid["h"], grid["w"]), np.nan, dtype=np.float32)
        for ndvi_tile, valid, meta in results_by_date[dt]:
            fill_mask = valid & np.isnan(date_ndvi)
            date_ndvi[fill_mask] = ndvi_tile[fill_mask]
            meta["bulan_periode"] = ym
            used_scenes.append(meta)
        if np.any(~np.isnan(date_ndvi)):
            ndvi_stack.append(date_ndvi)

    if ndvi_stack:
        stack_arr = np.stack(ndvi_stack, axis=0)
        with np.errstate(all="ignore"):
            med_ndvi = np.nanmedian(stack_arr, axis=0).astype(np.float32)
    else:
        med_ndvi = np.full((grid["h"], grid["w"]), np.nan, dtype=np.float32)

    valid_mask = (~np.isnan(med_ndvi)).astype(np.uint8)
    out_arr = np.where(valid_mask == 1, med_ndvi, -9999.0).astype(np.float32)
    write_geotiff(out_ndvi, out_arr, grid, gdal.GDT_Float32, -9999.0)
    write_geotiff(out_cov, valid_mask, grid, gdal.GDT_Byte, 255)

    mg_tot = int(np.sum(mangrove_mask == 1))
    mg_val = int(np.sum((mangrove_mask == 1) & (valid_mask == 1)))
    cov_pct = (mg_val / mg_tot * 100.0) if mg_tot > 0 else 0.0
    logger.info("%s selesai: %d tanggal, %d scene, cakupan piksel mangrove bebas awan = %.2f%% (%d/%d)",
                ym, len(ndvi_stack), len(used_scenes), cov_pct, mg_val, mg_tot)
    return used_scenes, cov_pct


def main():
    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("07_proses_bulanan_s2")

    ref_tif = os.path.join("data", "processed", "masker_mangrove.tif")
    grid = get_grid_spec(ref_tif)
    ds_m = gdal.Open(ref_tif)
    mangrove_mask = ds_m.GetRasterBand(1).ReadAsArray()
    ds_m = None

    with open(os.path.join("logs", "stac_s2_2026_by_month.json"), "r", encoding="utf-8") as f:
        stac_by_month = json.load(f)

    scl_reject = cfg["periode"]["scl_awan_ditolak"]
    all_used_scenes = []
    cov_summary = []

    for ym in sorted(stac_by_month.keys()):
        logger.info("Memproses bulan %s (paralel 3 thread, maks 4 tanggal terbaik) ...", ym)
        scenes, cov_pct = process_month(ym, stac_by_month[ym], grid, mangrove_mask, scl_reject, logger)
        all_used_scenes.extend(scenes)
        cov_summary.append({"bulan": ym, "cakupan_mangrove_aoi_pct": round(cov_pct, 2), "jumlah_scene": len(scenes)})

    kat_path = os.path.join("docs", "katalog_citra.csv")
    fields = ["bulan_periode", "scene_id", "product_id", "tanggal_akuisisi", "tile", "persen_awan", "sumber_stac"]
    with open(kat_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(all_used_scenes)

    logger.info("Katalog citra tersimpan: %s (%d baris)", kat_path, len(all_used_scenes))
    for r in cov_summary:
        logger.info("RINGKASAN CAKUPAN %s: %.2f%% (%d scene)", r["bulan"], r["cakupan_mangrove_aoi_pct"], r["jumlah_scene"])


if __name__ == "__main__":
    main()
