"""
Pencarian lengkap scene Sentinel-2 L2A per bulan (2026-03 s.d. 2026-10) via Earth Search STAC,
serta pengecekan asset COG (red/B04, nir/B08, green/B03, swir16/B11, scl).
"""
import calendar
import datetime
import json
import os
import sys
import requests

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger, upsert_daftar_data, upsert_katalog_data
import geopandas as gpd

HEADERS = {"User-Agent": "SIG-Mangrove-PasirSakti/1.0"}
ES_URL = "https://earth-search.aws.element84.com/v1/search"


def search_month(bbox, year, month):
    last_day = calendar.monthrange(year, month)[1]
    dt_range = f"{year:04d}-{month:02d}-01T00:00:00Z/{year:04d}-{month:02d}-{last_day:02d}T23:59:59Z"
    payload = {
        "collections": ["sentinel-2-l2a"],
        "bbox": bbox,
        "datetime": dt_range,
        "limit": 100,
    }
    r = requests.post(ES_URL, json=payload, headers=HEADERS, timeout=45)
    r.raise_for_status()
    return r.json().get("features", [])


def main():
    ensure_dirs()
    load_config()
    logger = setup_logger("06_cari_sentinel2_stac")
    aoi = gpd.read_file(os.path.join("data", "processed", "aoi_analisis.gpkg")).to_crs("EPSG:4326")
    bbox = [round(float(x), 5) for x in aoi.total_bounds]

    all_feats = {}
    total_scenes = 0
    for m in range(3, 11):
        ym = f"2026-{m:02d}"
        feats = search_month(bbox, 2026, m)
        all_feats[ym] = feats
        total_scenes += len(feats)
        by_tile = {}
        for f in feats:
            p = f.get("properties", {})
            tile = p.get("grid:code", "")
            cc = p.get("eo:cloud_cover", 100.0)
            by_tile.setdefault(tile, []).append(cc)
        tile_str = ", ".join(f"{t}: n={len(v)} (min_cc={min(v):.1f}%)" for t, v in sorted(by_tile.items()))
        logger.info("%s -> %d scene | %s", ym, len(feats), tile_str)

    if total_scenes > 0:
        sample = next(iter(all_feats.values()))[0]
        logger.info("Sample asset keys: %s", sorted(sample.get("assets", {}).keys()))
        for k in ["red", "nir", "green", "swir16", "scl"]:
            if k in sample.get("assets", {}):
                logger.info("  asset[%s] = %s", k, sample["assets"][k].get("href"))

    out_json = os.path.join("logs", "stac_s2_2026_by_month.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(all_feats, f)
    logger.info("Total %d scene disimpan per bulan di %s", total_scenes, out_json)

    now = datetime.datetime.now().isoformat(timespec="seconds")
    upsert_daftar_data({
        "id_data": "sentinel2_l2a_stac",
        "nama_data": "Sentinel-2 L2A Surface Reflectance (STAC Earth Search)",
        "url_spesifik": ES_URL,
        "tanggal_akses": now,
        "status_http": "200",
        "sumber_masker_atau_catatan": f"Total {total_scenes} scene ditemukan untuk 2026-03 s.d. 2026-10 (tile 48MWU & 48MWV).",
    })
    upsert_katalog_data({
        "id_data": "sentinel2_l2a_stac",
        "nama_data": "Sentinel-2 L2A Surface Reflectance (Bulanan 2026-03 s.d. 2026-10)",
        "penyedia": "ESA Copernicus / Element 84 Earth Search STAC",
        "url_halaman_dataset": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a",
        "tanggal_akses": now,
        "versi_id_produk": "Sentinel-2 L2A Collection 1 (COG)",
        "lisensi": "Copernicus Open Access",
        "butuh_login": "Tidak",
        "file_lokal": "data/processed/s2_ndvi_*.tif",
        "checksum_sha256": "lihat docs/katalog_citra.csv (per scene)",
        "dipakai_di_skrip": "06_cari_sentinel2_stac.py; 07_proses_bulanan_s2.py; 14_update_bulanan.py",
        "dipakai_di_peta": "P2, P5, P6",
    })


if __name__ == "__main__":
    main()
