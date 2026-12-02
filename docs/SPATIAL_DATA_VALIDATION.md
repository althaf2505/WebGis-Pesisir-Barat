# LAPORAN VALIDASI DATA SPASIAL WEBGIS MANGROVE PASIR SAKTI

**Proyek:** Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS  
**Tanggal Validasi:** 2 Desember 2026  
**Aspek Rubrik:** Data Spasial (**15 Poin**)  
**Skrip Validasi:** `scripts/audit_spatial_sig_tahap1.py` (`GeoPandas`, `Shapely`, `GDAL/OGR`)

---

## 1. HASIL VALIDASI 12 GEOJSON (`public/data/` & `webgis/data/`)

Seluruh 12 berkas GeoJSON tervalidasi memiliki:
- **CRS / SRID:** `urn:ogc:def:crs:OGC:1.3:CRS84` (`EPSG:4326`), urutan koordinat `(longitude, latitude)` konsisten (tidak ada pertukaran lat/lon).
- **Validitas Geometri:** `0` geometri `NULL`, `0` geometri `EMPTY`, `0` geometri invalid (`100% ST_IsValid`).
- **Konsistensi dengan Master GeoPackage (`EPSG:32748`):** Jumlah fitur dan metrik luas/panjang selaras 100%:
  - `batas_pasir_sakti.geojson` (`1` MultiPolygon, `12.206,42 ha`, `lon 105.7252..105.8253`, `lat -5.6212..-5.4710`)
  - `batas_desa_pasir_sakti.geojson` (`8` MultiPolygon desa, `12.206,42 ha`)
  - `batas_kecamatan_aoi.geojson` (`5` MultiPolygon kecamatan AOI, `60.515,64 ha`)
  - `kesehatan_mangrove_2026_09.geojson` (`9` MultiPolygon, `111,82 ha` kliping batas / `111,68 ha` grid raster P2: Sehat `54,69 ha`, Waspada `0,98 ha`, Kritis `56,01 ha`)
  - `mangrove_esa_2021.geojson` (`15` Polygon/MultiPolygon, `111,82 ha`)
  - `mangrove_gmw_2020.geojson` (`100` Polygon, `225,85 ha`)
  - `prioritas_rehabilitasi_kth.geojson` (`964` Polygon grid `100x100m`, `964,00 ha`: Tinggi `269 ha`, Sedang `676 ha`, Rendah `19 ha`; estimasi batas atas `2.697.508` bibit)
  - `transek_garis_pantai_epr.geojson` (`102` LineString, `122,40 km`: Labuhan Ratu `+3,59 m/thn`, Mulyo Sari `-3,23 m/thn`, 58 transek tengah `-0,50 m/thn` status indikatif belum terverifikasi)
  - `osm_jalan.geojson` (`488` LineString/MultiLineString, `281,97 km`)
  - `osm_sungai.geojson` (`53` MultiLineString DAS AOI, `198,80 km`)
  - `tutupan_lahan_pasir_sakti.geojson` (`11.217` MultiPolygon, `12.206,08 ha`)
  - `tutupan_lahan_pasir_sakti_fast.geojson` (`9` MultiPolygon kelas agregat, `12.205,81 ha`)

---

## 2. AUDIT KHUSUS TITIK INDIKATIF KTH (*POINT-IN-POLYGON*)

| Nama KTH | Koordinat Asli (`Lat, Lon`) | Desa yang Diklaim | Hasil Uji *Point-in-Polygon* (`EPSG:4326` & `32748`) | Penanganan di Aplikasi & Database |
|---|---|---|---|---|
| **KTH Muara Jaya (Indikatif)** | `-5.5725, 105.8115` | Labuhan Ratu | Berada di dalam poligon `Labuhan Ratu` (`0,0 m`). | Dipertahankan apa adanya; status `indikatif_belum_verifikasi`. |
| **KTH Purworejo Asri (Indikatif)** | `-5.5840, 105.8142` | Purworejo | **Di luar `Purworejo` & Kec. Pasir Sakti** — jatuh di **Kec. Sragi** (`3.358,5 m` di selatan poligon Purworejo). | Koordinat asli **dipertahankan** tanpa fabrikasi; popup diberi ikon peringatan anomali + keterangan hasil uji PiP; masuk ke `titik_kth_indikatif` dengan status `indikatif_belum_verifikasi`. |
| **KTH Pesisir Mulyo (Indikatif)** | `-5.6020, 105.8170` | Mulyo Sari | **Di luar `Mulyo Sari` & Kec. Pasir Sakti** — jatuh di **Kec. Sragi** (`8.756,8 m` di selatan poligon Mulyo Sari). | Koordinat asli **dipertahankan** tanpa fabrikasi; popup diberi ikon peringatan anomali + keterangan hasil uji PiP; masuk ke `titik_kth_indikatif` dengan status `indikatif_belum_verifikasi`. |

---

## 3. VALIDASI INPUT SPASIAL SISI BACKEND (`backend/validators/spatialValidator.js`)

- Memeriksa rentang `lat/lon` finite, menolak pertukaran `lat` dan `lon` (`lat > 90`), serta menolak titik di luar bounding box Kecamatan Pasir Sakti (`lon 105.71..105.85`, `lat -5.64..-5.45`).
- Pada tabel PostGIS (`database/schema.sql`), seluruh geometri divalidasi dengan `CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)` dan diindeks dengan `GiST`.
