"""
Unduh data nyata terbuka untuk Tahap A:
1. Batas administrasi: HDX COD-AB Indonesia (official subnational boundaries) & GADM 4.1 IDN L3/L4
2. OSM: Geofabrik Sumatra (.osm.pbf) untuk jalan, sungai, bangunan, landuse, garis pantai, dermaga
3. Masker Mangrove: ESA WorldCover 2021 v200 (S06E105) & Global Mangrove Watch v3 (2020)
4. DEM: Copernicus DEM GLO-30 (S06E105)
5. Cek statistik mangrove BPS Kab. Lampung Timur / Prov. Lampung

Setiap sumber dicatat URL, tanggal akses, status HTTP, dan SHA-256 ke docs/daftar_data.csv dan docs/katalog_data.csv.
"""
import datetime
import os
import sys
import zipfile
import requests

sys.path.insert(0, os.path.dirname(__file__))
from common import (
    ensure_dirs,
    setup_logger,
    sha256_file,
    upsert_daftar_data,
    upsert_katalog_data,
)

HEADERS = {"User-Agent": "SIG-Mangrove-PasirSakti/1.0 (academic-project)"}


def download_file(url, dest_path, logger):
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
        logger.info("Sudah ada (skip download): %s (%d bytes)", dest_path, os.path.getsize(dest_path))
        return 200
    logger.info("Mengunduh %s -> %s", url, dest_path)
    with requests.get(url, headers=HEADERS, stream=True, timeout=120, allow_redirects=True) as r:
        status = r.status_code
        if status != 200:
            logger.error("Gagal HTTP %d untuk %s", status, url)
            return status
        tmp = dest_path + ".part"
        total = 0
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 256):
                if chunk:
                    f.write(chunk)
                    total += len(chunk)
        os.replace(tmp, dest_path)
        logger.info("Selesai: %s (%.2f MB)", dest_path, total / (1024 * 1024))
        return status


def check_bps_mangrove(logger):
    """Cek ketersediaan tabel statistik mangrove terbuka di BPS Lampung / Lampung Timur."""
    now = datetime.datetime.now().isoformat(timespec="seconds")
    urls = [
        ("bps_lamtim", "BPS Kab. Lampung Timur", "https://lampungtimurkab.bps.go.id/id/statistics-table?subject=523"),
        ("bps_lampung", "BPS Provinsi Lampung", "https://lampung.bps.go.id/id/statistics-table?subject=523"),
        ("bps_webapi_search", "BPS WebPage Mangrove Search", "https://lampung.bps.go.id/id/publication?keyword=mangrove"),
    ]
    for id_d, nama, url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=25)
            logger.info("BPS cek [%d] %s -> len=%d", r.status_code, url, len(r.text))
            upsert_daftar_data({
                "id_data": id_d,
                "nama_data": nama,
                "url_spesifik": url,
                "tanggal_akses": now,
                "status_http": str(r.status_code),
                "sumber_masker_atau_catatan": "Halaman web publik BPS (cek tabel kehutanan/lingkungan); perlu verifikasi isi tabel.",
            })
        except Exception as e:
            logger.warning("BPS cek gagal %s: %s", url, e)


def main():
    ensure_dirs()
    logger = setup_logger("03_unduh_data_tahap_a")
    now = datetime.datetime.now().isoformat(timespec="seconds")

    targets = [
        {
            "id_data": "hdx_codab_idn",
            "nama_data": "Batas Administrasi Indonesia COD-AB (ADM1-ADM4)",
            "penyedia": "HDX / OCHA / BPS-BIG Indonesia",
            "url_halaman": "https://data.humdata.org/dataset/cod-ab-idn",
            "url_download": "https://data.humdata.org/dataset/84a1d98a-790b-4d66-9d14-bbfa48500802/resource/c740a308-0a63-46d6-ab15-b041e62eff58/download/idn_admin_boundaries.gdb.zip",
            "dest": os.path.join("data", "raw", "idn_admin_boundaries.gdb.zip"),
            "versi": "COD-AB 2020-2025",
            "lisensi": "CC BY-IGO",
            "skrip": "03_unduh_data_tahap_a.py; 04_proses_aoi_dan_layer.py",
            "peta": "P1, P2, P3, P4, P5, P6",
        },
        {
            "id_data": "gadm_idn_l3",
            "nama_data": "Batas Administrasi GADM 4.1 Level 3 (Kecamatan)",
            "penyedia": "GADM (UC Davis)",
            "url_halaman": "https://gadm.org/download_country.html",
            "url_download": "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IDN_3.json.zip",
            "dest": os.path.join("data", "raw", "gadm41_IDN_3.json.zip"),
            "versi": "4.1",
            "lisensi": "GADM Free for academic/non-commercial use",
            "skrip": "03_unduh_data_tahap_a.py; 04_proses_aoi_dan_layer.py",
            "peta": "P1 (verifikasi silang)",
        },
        {
            "id_data": "gadm_idn_l4",
            "nama_data": "Batas Administrasi GADM 4.1 Level 4 (Desa/Kelurahan)",
            "penyedia": "GADM (UC Davis)",
            "url_halaman": "https://gadm.org/download_country.html",
            "url_download": "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IDN_4.json.zip",
            "dest": os.path.join("data", "raw", "gadm41_IDN_4.json.zip"),
            "versi": "4.1",
            "lisensi": "GADM Free for academic/non-commercial use",
            "skrip": "03_unduh_data_tahap_a.py; 04_proses_aoi_dan_layer.py",
            "peta": "P1 (verifikasi silang)",
        },
        {
            "id_data": "esa_worldcover_2021",
            "nama_data": "ESA WorldCover 10m 2021 v200 (Tile S06E105)",
            "penyedia": "ESA / Terrascope",
            "url_halaman": "https://esa-worldcover.org/en",
            "url_download": "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S06E105_Map.tif",
            "dest": os.path.join("data", "raw", "ESA_WorldCover_10m_2021_v200_S06E105_Map.tif"),
            "versi": "v200 (2021)",
            "lisensi": "CC BY 4.0",
            "skrip": "03_unduh_data_tahap_a.py; 04_proses_aoi_dan_layer.py",
            "peta": "P1, P2, P4, P5, P6",
        },
        {
            "id_data": "gmw_v3_2020",
            "nama_data": "Global Mangrove Watch v3.0 (Tahun 2020 GeoTIFF)",
            "penyedia": "Global Mangrove Watch (Zenodo)",
            "url_halaman": "https://zenodo.org/records/6894273",
            "url_download": "https://zenodo.org/api/records/6894273/files/gmw_v3_2020_gtiff.zip/content",
            "dest": os.path.join("data", "raw", "gmw_v3_2020_gtiff.zip"),
            "versi": "v3.0 (2020)",
            "lisensi": "CC BY 4.0",
            "skrip": "03_unduh_data_tahap_a.py; 04_proses_aoi_dan_layer.py",
            "peta": "P1 (perbandingan masker mangrove)",
        },
        {
            "id_data": "copernicus_dem_glo30",
            "nama_data": "Copernicus DEM GLO-30 (Tile S06E105)",
            "penyedia": "ESA / Copernicus (AWS Open Data)",
            "url_halaman": "https://spacedata.copernicus.eu/collections/copernicus-digital-elevation-model",
            "url_download": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S06_00_E105_00_DEM/Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif",
            "dest": os.path.join("data", "raw", "Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif"),
            "versi": "GLO-30 COG",
            "lisensi": "Copernicus Open Access",
            "skrip": "03_unduh_data_tahap_a.py; 04_proses_aoi_dan_layer.py",
            "peta": "P4 (AHP elevasi/pasang surut)",
        },
        {
            "id_data": "osm_geofabrik_sumatra",
            "nama_data": "OpenStreetMap Extract Sumatra (Jalan, Sungai, Bangunan, Garis Pantai, Landuse)",
            "penyedia": "OpenStreetMap / Geofabrik",
            "url_halaman": "https://download.geofabrik.de/asia/indonesia/sumatra.html",
            "url_download": "https://download.geofabrik.de/asia/indonesia/sumatra-latest.osm.pbf",
            "dest": os.path.join("data", "raw", "sumatra-latest.osm.pbf"),
            "versi": f"latest ({datetime.date.today().isoformat()})",
            "lisensi": "ODbL 1.0",
            "skrip": "03_unduh_data_tahap_a.py; 04_proses_aoi_dan_layer.py",
            "peta": "P1, P2, P3, P4, P5, P6",
        },
    ]

    for t in targets:
        status = download_file(t["url_download"], t["dest"], logger)
        digest = sha256_file(t["dest"]) if status == 200 and os.path.exists(t["dest"]) else ""
        upsert_daftar_data({
            "id_data": t["id_data"],
            "nama_data": t["nama_data"],
            "url_spesifik": t["url_download"],
            "tanggal_akses": now,
            "status_http": str(status),
            "sumber_masker_atau_catatan": f"Lisensi: {t['lisensi']}; lokal: {t['dest']}",
        })
        upsert_katalog_data({
            "id_data": t["id_data"],
            "nama_data": t["nama_data"],
            "penyedia": t["penyedia"],
            "url_halaman_dataset": t["url_halaman"],
            "tanggal_akses": now,
            "versi_id_produk": t["versi"],
            "lisensi": t["lisensi"],
            "butuh_login": "Tidak",
            "file_lokal": t["dest"],
            "checksum_sha256": digest,
            "dipakai_di_skrip": t["skrip"],
            "dipakai_di_peta": t["peta"],
        })

    check_bps_mangrove(logger)
    logger.info("Tahap unduh selesai.")


if __name__ == "__main__":
    main()
