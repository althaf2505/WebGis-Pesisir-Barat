# Bukti Ketertelusuran Sumber Data (Peta -> Layer -> Sumber -> ID/Tanggal)

Dokumen ini mencatat asal setiap layer pada proyek QGIS (`mangrove_pasir_sakti.qgz`), peta layout (`P1`–`P6`), dan WebGIS. Seluruh sumber diverifikasi dapat diakses (HTTP 200) tanpa login dan dicatat checksum SHA-256-nya pada `docs/katalog_data.csv`.

## Ringkasan Sumber per Peta

### P1. Peta Lokasi dan Referensi Wilayah Kajian
- **Fokus Kec. Pasir Sakti, Batas Desa (86 desa AOI), Kecamatan Sekitar (5 kec.), Inset Kabupaten Lampung**: `HDX COD-AB Indonesia` (BPS/BIG Indonesia via OCHA HDX, `cod-ab-idn`, lisensi CC BY-IGO, diakses `2026-11-26`, dataset `2020–2025`).
- **Jaringan Jalan, Sungai/Muara, Garis Pantai, Permukiman, Landuse, Dermaga**: `OpenStreetMap` via Geofabrik Sumatra Extract (`sumatra-latest.osm.pbf`, lisensi ODbL 1.0, diakses `2026-11-26`).
- **Sebaran Mangrove (Masker Utama)**: `ESA WorldCover 10m 2021 v200` (tile `S06E105`, kelas `95 Mangroves`, lisensi CC BY 4.0, diakses `2026-11-26`).
- **Pembanding Masker Mangrove**: `Global Mangrove Watch v3.0 (2020)` (Zenodo record `6894273`, tile `GMW_S05E105_2020_v3.tif`, lisensi CC BY 4.0, diakses `2026-11-26`).
- **Basemap Satelit (diredupkan)**: `Esri World Imagery` XYZ tile (atribusi Esri, Maxar, Earthstar Geographics).
- **Pembibitan/Basecamp KTH & Layer Digitasi Mandiri**: `data/templates/template_digitasi.gpkg` — saat ini **0 objek (`BELUM TERSEDIA` / `BELUM DIDIGITASI`)**.

### P2, P3, P4, P5, P6 (Diperbarui pada Tahap B dan Tahap C)
- **Citra Dinamis Bulanan (Tahap B)** & **Garis Pantai Tahunan Musim Kering (Tahap C)**: `Sentinel-2 L2A` via Earth Search / Planetary Computer STAC terbuka (daftar lengkap scene ID, tile, tanggal akuisisi, dan persen awan akan tercatat di `docs/katalog_citra.csv`).
- **Elevasi / Zona Pasang Surut (Tahap C - P4)**: `Copernicus DEM GLO-30` (`Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif`, diakses `2026-11-26`).
- **Titik Validasi & Data Primer KTH**: `BELUM TERSEDIA` hingga pengguna mengisi template di `data/templates/`.
