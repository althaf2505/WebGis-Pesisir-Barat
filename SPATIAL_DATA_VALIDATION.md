# LAPORAN VALIDASI DATA SPASIAL WEBGIS MANGROVE PASIR SAKTI (TAHAP 1)

**Proyek:** Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS  
**Tanggal Validasi:** 2 Desember 2026  
**Fokus Validasi:** Aspek 2 — Data Spasial (**Bobot 15 Poin**)  
**Alat Validasi:** `GeoPandas` + `Shapely` + `GDAL/OGR` (`scripts/audit_spatial_sig_tahap1.py`) secara *read-only* pada 12 berkas GeoJSON (`webgis/data/`) dan 6 berkas master GeoPackage (`data/processed/`).

---

## 1. HASIL VALIDASI 12 BERKAS GEOJSON (`webgis/data/`)

Seluruh berkas GeoJSON diperiksa untuk 10 parameter: tipe geometri, validitas geometri (`is_valid` / tanpa `NULL`/`Empty`), CRS & SRID, urutan koordinat, *bounding box*, lokasi geografis, kelengkapan atribut, sumber data, status validasi lapangan, dan metrik luas/panjang pada proyeksi `EPSG:32748`.

| No | Nama Berkas GeoJSON | Fitur | Tipe Geometri | CRS / Urutan | Null / Empty / Invalid | Bounding Box (`lon_min, lat_min, lon_max, lat_max`) | Luas / Panjang (`EPSG:32748`) | Kolom Atribut | Status Lokasi & Catatan |
|:---:|---|---:|---|---|:---:|---|---:|---:|---|
| 1 | `batas_pasir_sakti.geojson` | 1 | `MultiPolygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.7252, -5.6212, 105.8253, -5.4710` | `12.206,42 ha` | 4 | **Valid** — Tepat di Kec. Pasir Sakti, Lampung Timur. |
| 2 | `batas_desa_pasir_sakti.geojson` | 8 | `MultiPolygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.7252, -5.6212, 105.8253, -5.4710` | `12.206,42 ha` | 48 | **Valid** — 8 desa Pasir Sakti + atribut P5/P6 (`pct_mangrove_sehat`, `luas_kritis_ha`). |
| 3 | `batas_kecamatan_aoi.geojson` | 5 | `MultiPolygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.6312, -5.6993, 105.8635, -5.2072` | `60.515,64 ha` | 4 | **Valid** — Konteks regional 5 kecamatan AOI (termasuk Sragi, Ketapang, Labuhan Maringgai). |
| 4 | `kesehatan_mangrove_2026_09.geojson` | 9 | `MultiPolygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.8067, -5.5759, 105.8215, -5.4993` | `111,82 ha` | 9 | **Valid** — Poligonisasi *read-only* raster P2 (angka acuan grid raster: 111,68 ha = 54,69 Sehat / 0,98 Waspada / 56,01 Kritis). Proksi kanopi, belum uji lapangan. |
| 5 | `mangrove_esa_2021.geojson` | 15 | `Polygon`, `MultiPolygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.8067, -5.5759, 105.8215, -5.4993` | `111,82 ha` | 2 | **Valid** — Masker mangrove ESA WorldCover 2021 dalam batas Pasir Sakti. |
| 6 | `mangrove_gmw_2020.geojson` | 100 | `Polygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.8035, -5.5758, 105.8218, -5.4858` | `225,85 ha` | 2 | **Valid** — Pembanding GMW v3.0 (25 m), mencakup pematang tambak pesisir. |
| 7 | `prioritas_rehabilitasi_kth.geojson` | 964 | `Polygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.8050, -5.5821, 105.8257, -5.4979` | `964,00 ha` | 12 | **Valid** — 964 grid `100x100 m` (`269 ha` Tinggi, `676 ha` Sedang, `19 ha` Rendah; estimasi batas atas `2.697.508` bibit). |
| 8 | `transek_garis_pantai_epr.geojson` | 102 | `LineString` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.8117, -5.5823, 105.8283, -5.4933` | `122,40 km` | 11 | **Valid dengan Catatan** — 25 transek Labuhan Ratu (`+3,59 m/thn`), 19 transek Mulyo Sari (`-3,23 m/thn`), **58 transek tengah (`-0,50 m/thn`, label `"Luar Pasir Sakti"`) berstatus Belum Terverifikasi Lapangan (Indikatif)**. |
| 9 | `osm_jalan.geojson` | 488 | `LineString`, `MultiLineString` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.7266, -5.6132, 105.8209, -5.4712` | `281,97 km` | 2 | **Valid** — Jaringan jalan OSM dalam Kec. Pasir Sakti. |
| 10 | `osm_sungai.geojson` | 53 | `MultiLineString` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.6533, -5.7016, 105.8636, -5.2073` | `198,80 km` | 2 | **Valid** — Sungai Way Sekampung & anak sungai dalam konteks DAS AOI. |
| 11 | `tutupan_lahan_pasir_sakti.geojson` | 11.217 | `MultiPolygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.7252, -5.6212, 105.8253, -5.4710` | `12.206,08 ha` | 5 | **Valid** — Detail 11.217 poligon 9 kelas tutupan lahan ESA WorldCover 2021. |
| 12 | `tutupan_lahan_pasir_sakti_fast.geojson` | 9 | `MultiPolygon` | `CRS84 / EPSG:4326` (`lon, lat`) | `0 / 0 / 0` | `105.7252, -5.6212, 105.8253, -5.4710` | `12.205,81 ha` | 5 | **Valid** — Versi dissolve 9 kelas untuk performa rendering WebGIS (selisih pembulatan tepi `0,27 ha`). |

### Verifikasi CRS & Urutan Koordinat
- Seluruh 12 berkas GeoJSON menggunakan `urn:ogc:def:crs:OGC:1.3:CRS84` (`EPSG:4326`) dengan urutan koordinat **[longitude (~105.7–105.8), latitude (~-5.6 s.d. -5.4)]**.
- Tidak ditemukan satu pun berkas dengan pertukaran *latitude-longitude* atau geometri cacat (*self-intersection* / *null* / *empty*).

---

## 2. KONSISTENSI MASTER GEOPACKAGE (`EPSG:32748`) VS GEOJSON (`EPSG:4326`) VS DATABASE

| Layer Master GeoPackage (`data/processed/`) | CRS Master | Fitur Master | Berkas GeoJSON WebGIS | Fitur WebGIS | Status Konsistensi |
|---|---|---:|---|---:|---|
| `batas_pasir_sakti.gpkg` (`pasir_sakti`) | `EPSG:32748` | 1 | `batas_pasir_sakti.geojson` | 1 | **KONSISTEN 100%** |
| `batas_desa_aoi.gpkg` (`desa_aoi`) | `EPSG:32748` | 86 *(8 fokus)* | `batas_desa_pasir_sakti.geojson` | 8 *(fokus=1)* | **KONSISTEN 100%** |
| `masker_mangrove.gpkg` (`masker_mangrove`) | `EPSG:32748` | 213 *(AOI)* | `mangrove_esa_2021.geojson` | 15 *(Pasir Sakti)* | **KONSISTEN** (hasil klip batas Pasir Sakti) |
| `transek_garis_pantai_epr.gpkg` (`transek_epr`) | `EPSG:32748` | 102 | `transek_garis_pantai_epr.geojson` | 102 | **KONSISTEN 100%** |
| `prioritas_rehabilitasi_kth.gpkg` (`prioritas_grid`) | `EPSG:32748` | 964 | `prioritas_rehabilitasi_kth.geojson` | 964 | **KONSISTEN 100%** |
| `tutupan_lahan_pasir_sakti.gpkg` (`tutupan_lahan_pasir_sakti`) | `EPSG:32748` | 11.217 | `tutupan_lahan_pasir_sakti.geojson` | 11.217 | **KONSISTEN 100%** |
| **Database Spasial (PostgreSQL + PostGIS)** | *(Belum Tersedia)* | 0 tabel | *(Belum Tersambung)* | — | **BELUM TERPENUHI** (Diimplementasikan di Tahap 2–3 setelah kesiapan PostGIS) |

---

## 3. AUDIT KHUSUS TITIK INDIKATIF KTH (*POINT-IN-POLYGON*)

Pengujian spasial dilakukan langsung dengan `shapely.geometry.Point(lon, lat)` terhadap poligon batas 8 desa Kecamatan Pasir Sakti (`batas_desa_pasir_sakti.geojson`) serta batas 5 kecamatan AOI (`batas_kecamatan_aoi.geojson`), menggunakan proyeksi `EPSG:32748` untuk perhitungan jarak metrik:

| Nama KTH | Koordinat Asli (`Lat, Lon`) | Desa yang Diklaim | Hasil *Point-in-Polygon* | Status |
|---|---|---|---|---|
| **KTH Muara Jaya (Indikatif)** | `-5.5725, 105.8115` | Labuhan Ratu | **Di dalam poligon `Labuhan Ratu` (`Kec. Pasir Sakti`)** — jarak ke batas desa klaim `0,0 m`. | **SESUAI POLIGON DESA — Indikatif Literatur (Belum Tervalidasi GPS)** |
| **KTH Purworejo Asri (Indikatif)** | `-5.5840, 105.8142` | Purworejo | **TIDAK berada di dalam `Purworejo` maupun di dalam `Kec. Pasir Sakti`**. Jatuh di **`Kecamatan Sragi`** (berjarak **`3.358,5 m`** di selatan poligon `Purworejo`, dan `622,9 m` di selatan poligon `Labuhan Ratu`). | **ANOMALI SPASIAL — Indikatif Literatur (Belum Tervalidasi GPS)** |
| **KTH Pesisir Mulyo (Indikatif)** | `-5.6020, 105.8170` | Mulyo Sari | **TIDAK berada di dalam `Mulyo Sari` maupun di dalam `Kec. Pasir Sakti`**. Jatuh di **`Kecamatan Sragi`** (berjarak **`8.756,8 m`** di selatan poligon `Mulyo Sari`, dan `1.955,9 m` di selatan poligon `Labuhan Ratu`). | **ANOMALI SPASIAL — Indikatif Literatur (Belum Tervalidasi GPS)** |

### Kebijakan Penanganan Titik KTH (Tanpa Fabrikasi Data):
1. **Koordinat asli pada `webgis/js/map.js` TETAP DIPERTAHANKAN** (`-5.5725, 105.8115`; `-5.5840, 105.8142`; `-5.6020, 105.8170`) karena belum tersedia bukti survei GPS lapangan resmi (`data/templates/template_digitasi.gpkg` layer `pembibitan_basecamp_kth` masih `0` fitur). Tidak ada pembuatan koordinat pengganti fiktif.
2. Pada tahap perbaikan WebGIS, popup kedua titik bermasalah wajib diberi peringatan tambahan secara eksplisit mengenai hasil audit *Point-in-Polygon* tersebut (bahwa titik literatur berada di luar poligon desa klaim hingga verifikasi GPS lapangan dilaksanakan).
3. Batas geografis aktual desa pesisir pada poligon `batas_desa_pasir_sakti.geojson` tetap dicatat akurat:
   - **Mulyo Sari (Utara):** `lat -5.5245 s.d. -5.4979`
   - **Purworejo (Tengah):** `lat -5.5596 s.d. -5.5228`
   - **Labuhan Ratu (Selatan):** `lat -5.6041 s.d. -5.5524`

---

## 4. SUMBER DATA & STATUS KEJUJURAN ILMIAH

- **Batas Administrasi:** HDX COD-AB Indonesia (BPS/BIG/Kemendagri 2024–2025).
- **Tutupan Lahan & Masker Mangrove:** ESA WorldCover 10m 2021 v200; pembanding Global Mangrove Watch (GMW) v3.0 2020 (25m).
- **Kesehatan Tajuk (NDVI September 2026):** Sentinel-2 L2A (Earth Search STAC, 10m). Merupakan **proksi spektral kerapatan kanopi (*canopy density proxy*)**, bukan diagnosis patologis kematian pohon (`111,68 ha`: Sehat `54,69 ha`, Waspada `0,98 ha`, Kritis `56,01 ha`).
- **Dinamika Garis Pantai (DSAS):** 102 transek ortogonal (`Labuhan Ratu +3,59 m/thn`, `Mulyo Sari -3,23 m/thn`, `58 transek tengah -0,50 m/thn Belum Terverifikasi`).
- **Prioritas Rehabilitasi (AHP):** 964 grid (`Tinggi 269 ha`, `Sedang 676 ha`, `Rendah 19 ha`, estimasi batas atas `2.697.508` bibit — bukan kebutuhan lapangan yang sudah dikonfirmasi dan wajib menyesuaikan *silvofishery* 20%–30% pada tambak aktif).

---

*Laporan validasi Tahap 1 ini disusun berbasis pengujian geometri aktual menggunakan `GeoPandas` dan `Shapely` terhadap seluruh berkas spasial proyek.*
