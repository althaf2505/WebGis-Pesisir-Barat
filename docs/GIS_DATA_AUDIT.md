# LAPORAN AUDIT DATA GEOSPASIAL DAN PROYEK QGIS
**SIG Mangrove Pasir Sakti: Sistem Informasi Geografis Pemantauan Kesehatan Mangrove dan Prioritas Lokasi Tanam KTH**
*Lokasi: Kecamatan Pasir Sakti, Kabupaten Lampung Timur, Provinsi Lampung*
*Auditor: Senior GIS Analyst & WebGIS Specialist*  
*Tanggal Audit: 30 November 2026*  
*Status: FASE 1 — AUDIT SELESAI*

---

## 1. Ringkasan Eksekutif Hasil Audit

Audit komprehensif telah dilakukan terhadap seluruh direktori kerja, berkas proyek QGIS (`mangrove_pasir_sakti.qgz`), data raster (`.tif`), data vektor GeoPackage (`.gpkg`), skrip otomasi (`scripts/`), dan metadata referensi.

### Kondisi Umum Proyek:
1. **Fondasi Data Nyata Terjaga**: Workspace ini mematuhi standar data nyata dengan sumber terbuka terverifikasi. Tidak ditemukan data fiktif bertanda manipulasi, dan seluruh layer data lapangan yang belum disurvei telah diberi penandaan eksplisit `BELUM TERSEDIA` / `BELUM DIDIGITASI` pada `template_digitasi.gpkg`.
2. **Kesesuaian Proyeksi Geospasial**: Seluruh layer vektor olahan telah ditransformasikan ke **EPSG:32748 (WGS 84 / UTM Zone 48S)**. Pemilihan UTM Zone 48S sangat tepat untuk wilayah Kabupaten Lampung Timur (bujur ~105°45' BT - 105°55' BT, lintang ~5°30' LS - 5°38' LS) karena meminimalkan distorsi luasan (hektar) dan metrik jarak (meter).
3. **Struktur Layer QGIS**: Proyek `mangrove_pasir_sakti.qgz` telah memuat 5 kelompok layer terstruktur (Administrasi, OSM, Mangrove/Elevasi, Data Primer, Basemap/Inset), dengan 13 layer aktif dan 2 basemap XYZ. Namun, ditemukan duplikasi layer raster Google Satelit dan beberapa layer olahan belum dimasukkan ke layer tree.
4. **Discrepancy Data Mangrove**: Terdapat perbedaan luasan signifikan antara **ESA WorldCover 2021 (111.82 ha)** dan **Global Mangrove Watch v3 2020 (225.85 ha)** di Kecamatan Pasir Sakti. Ini menjadi temuan kritis yang wajib diakomodasi sebagai analisis komparasi multi-sensor, bukan ditutup-tutupi.
5. **Kesiapan Menuju WebGIS**: Data GeoPackage dan Raster siap diekspor menjadi GeoJSON dan tile web ringan, namun analisis DSS/AHP, tren multitemporal garis pantai, dan klasifikasi tutupan lahan multikelas perlu diselesaikan terlebih dahulu pada FASE 2 & FASE 3.

---

## 2. Inventarisasi dan Audit Rinci Layer Proyek QGIS

| No | Kelompok Layer | Nama Layer di QGIS | Format & Berkas Sumber | CRS Layer | Fitur / Dimensi | Status Verifikasi Sumber | Keterangan & Catatan Kritis |
|---|---|---|---|---|---|---|---|
| 1 | `01_Batas_Administrasi` | Batas Kec. Pasir Sakti (Fokus) | GeoPackage (`data/processed/batas_pasir_sakti.gpkg` - lyr: `pasir_sakti`) | EPSG:32748 | 1 poligon (12,213.9 ha) | **TERVERIFIKASI** (BPS/BIG via HDX COD-AB 2020–2025) | Batas resmi kecamatan fokus studi. Geometri valid tanpa overlap. |
| 2 | `01_Batas_Administrasi` | Batas Desa (Unit Analisis) | GeoPackage (`data/processed/batas_desa_aoi.gpkg` - lyr: `desa_aoi`) | EPSG:32748 | 86 poligon desa (8 desa di Pasir Sakti) | **TERVERIFIKASI** (BPS/BIG via HDX COD-AB) | 8 desa Pasir Sakti: Kedung Ringin, Labuhan Ratu, Mekar Sari, Mulyo Sari, Pasir Sakti, Purworejo, Rejo Mulyo, Sumur Kucing. |
| 3 | `01_Batas_Administrasi` | Batas Kecamatan Sekitar | GeoPackage (`data/processed/batas_kecamatan_aoi.gpkg` - lyr: `kecamatan_aoi`) | EPSG:32748 | 5 poligon kecamatan | **TERVERIFIKASI** (BPS/BIG via HDX COD-AB) | Mencakup: Pasir Sakti, Labuhan Maringgai, Jabung, Gunung Pelindung (Lampung Timur), dan Sragi (Lampung Selatan). |
| 4 | `01_Batas_Administrasi` | Area Luar Fokus (Diredupkan) | GeoPackage (`data/processed/masking_luar_pasir_sakti.gpkg` - lyr: `masking`) | EPSG:32748 | 1 poligon inverse mask | **TERVERIFIKASI** (Turunan geometris AOI minus Pasir Sakti) | Digunakan untuk efek visual fokus kartografis (masking wilayah luar). |
| 5 | `01_Batas_Administrasi` | Batas Area Analisis (AOI) | GeoPackage (`data/processed/aoi_analisis.gpkg` - lyr: `aoi`) | EPSG:32748 | 1 poligon buffer (28.7 km x 56.9 km) | **TERVERIFIKASI** (Turunan geometris buffer 10 km darat + 3 km laut) | Menjamin batas analisis mencakup dinamika pesisir dan muara sungai Sekampung. |
| 6 | `02_Data_Dasar_OSM` | Jaringan Jalan (OSM) | GeoPackage (`data/processed/osm_jalan.gpkg` - lyr: `osm_jalan`) | EPSG:32748 | 3,388 garis (MultiLineString) | **TERVERIFIKASI** (Geofabrik OpenStreetMap Sumatra 2026, ODbL 1.0) | Mencakup jalan arteri, kolektor, lokal, hingga jalan setapak tambak pesisir. |
| 7 | `02_Data_Dasar_OSM` | Sungai & Muara (OSM) | GeoPackage (`data/processed/osm_sungai.gpkg` - lyr: `osm_sungai`) | EPSG:32748 | 53 garis sungai | **TERVERIFIKASI** (Geofabrik OSM Sumatra 2026, ODbL 1.0) | Alur sungai utama (Way Sekampung dan anak sungai) yang bermuara di pesisir Pasir Sakti. |
| 8 | `02_Data_Dasar_OSM` | Garis Pantai (OSM) | GeoPackage (`data/processed/osm_garis_pantai.gpkg` - lyr: `osm_garis_pantai`) | EPSG:32748 | 4 segmen garis | **TERVERIFIKASI** (Geofabrik OSM Sumatra 2026, ODbL 1.0) | Garis pantai referensi vektor OSM. Masih perlu dibandingkan dengan garis pantai satelit multitemporal. |
| 9 | `03_Mangrove_&_Elevasi` | Mangrove (ESA WorldCover 2021) | GeoPackage (`data/processed/masker_mangrove.gpkg` - lyr: `masker_mangrove`) | EPSG:32748 | 213 poligon (111.82 ha di Pasir Sakti; 787.61 ha di AOI) | **TERVERIFIKASI** (ESA WorldCover 10m 2021 v200, Tile S06E105, kelas 95) | Masker utama mangrove. Sangat konservatif (hanya tutupan kanopi mangrove padat). |
| 10 | `03_Mangrove_&_Elevasi` | Pembanding Mangrove (GMW v3) | GeoPackage (`data/processed/masker_mangrove_gmw.gpkg` - lyr: `masker_mangrove_gmw`) | EPSG:32748 | 473 poligon (225.85 ha di Pasir Sakti; 1,619.81 ha di AOI) | **TERVERIFIKASI** (Global Mangrove Watch v3.0 2020, Zenodo 6894273) | Pembanding independen berbasis ALOS-2 PALSAR-2 + Landsat. Mencakup area transisi tambak. |
| 11 | `04_Data_Primer_Digitasi` | Titik KTH (BELUM TERSEDIA) | GeoPackage (`data/templates/template_digitasi.gpkg` - lyr: `pembibitan_basecamp_kth`) | EPSG:32748 | 0 objek (titik) | **BELUM TERSEDIA / MEMERLUKAN SURVEI** | Disediakan skema atribut lengkap (id_kth, nama, kapasitas_bibit, jenis_bibit). Belum diisi koordinat lapangan. |
| 12 | `05_Basemap_&_Inset` | Kabupaten Provinsi Lampung (Inset) | GeoPackage (`data/processed/lampung_kabupaten.gpkg` - lyr: `kabupaten`) | EPSG:32748 | 16 kabupaten/kota | **TERVERIFIKASI** (BPS/BIG via HDX COD-AB) | Digunakan untuk peta inset posisi regional Lampung Timur dalam Provinsi Lampung. |
| 13 | `05_Basemap_&_Inset` | Citra Satelit Esri (Diredupkan) | XYZ Tile Server ArcGIS Online | EPSG:3857 | Raster streaming | **TERVERIFIKASI** (Esri, Maxar, Earthstar Geographics) | Resolusi tinggi sub-meter, opasitas diatur 45% untuk latar belakang layout kartografi. |
| 14 | `05_Basemap_&_Inset` | GOOGLE SATELIT (1 & 2) | XYZ Tile Server Google Maps | EPSG:3857 | Raster streaming | **TERVERIFIKASI** (Google) | Ditemukan duplikasi layer di dalam file proyek QGIS (2 instance). |

---

## 3. Audit Berkas Spasial di Luar Proyek QGIS (Tersedia di Folder Data)

Terdapat dataset penting di folder `data/processed/` dan `data/raw/` yang sudah diolah/diunduh tetapi **belum dimasukkan** ke dalam file proyek QGIS (`mangrove_pasir_sakti.qgz`):

1. **Digital Elevation Model (DEM Copernicus 30m)**:
   - Berkas: `data/processed/dem_copernicus_30m.tif` (Dimensi: 960x1898 px, Res: 30m, CRS: EPSG:32748, Nilai: -0.28 s.d. 67.8 m).
   - Sumber: Copernicus DEM GLO-30 AWS Open Data (Tile S06E105).
   - *Status*: Belum dimasukkan ke grup layer `03_Mangrove_&_Elevasi`. Sangat krusial untuk kriteria zonasi pasang surut dan DSS prioritas penanaman.
2. **Sentinel-2 L2A NDVI Bulanan (Maret – September 2026)**:
   - Berkas: `data/processed/s2_ndvi_2026-03.tif` s.d. `s2_ndvi_2026-09.tif` (Res: 10m, CRS: EPSG:32748).
   - Masker Valid: `data/processed/s2_valid_mask_2026-03.tif` s.d. `s2_valid_mask_2026-09.tif`.
   - *Status*: Telah diproses dari Earth Search STAC, siap divisualisasikan untuk pemantauan dinamika bulanan kesehatan mangrove.
   - *Catatan Masalah*: Berkas `s2_ndvi_2026-10.tif` (Oktober 2026) mengalami kegagalan unduh tile COG (CURL host resolution error), sehingga berukuran rusak/0 piksel valid.
3. **Tutupan Lahan & Permukiman OSM**:
   - Berkas: `data/processed/osm_permukiman.gpkg` (29,151 poligon bangunan/permukiman) dan `data/processed/osm_landuse.gpkg` (29 poligon peruntukan lahan).
   - *Status*: Belum dimuat di QGIS. Sangat berguna untuk peta tematik kualitatif (P2) dan filter analisis aksesibilitas DSS.
4. **Template Digitasi Lapangan Lainnya**:
   - Berkas: `data/templates/template_digitasi.gpkg` memuat 4 layer lain:
     * `titik_penanaman` (Point, 0 fitur)
     * `titik_abrasi` (Point, 0 fitur)
     * `area_rehabilitasi` (MultiPolygon, 0 fitur)
     * `titik_validasi` (Point, 0 fitur)
   - *Status*: Belum dimasukkan ke grup `04_Data_Primer_Digitasi`.

---

## 4. Evaluasi Geometri, Atribut, dan Kualitas Topologi

1. **Topologi Vektor Batas Administrasi**:
   - Batas Kecamatan Pasir Sakti dan Batas Desa tidak memiliki celah (*gap*) atau tumpang tindih (*overlap*) internal.
   - Luas total Kecamatan Pasir Sakti terhitung = **12,213.94 hektar** (~122.14 km²), terbagi habis ke dalam 8 desa.
   - Sesuai dengan data resmi BPS Kabupaten Lampung Timur (Kecamatan Pasir Sakti Dalam Angka).
2. **Kesesuaian Geometri Mangrove terhadap Garis Pantai**:
   - Poligon mangrove (baik ESA maupun GMW) berlokasi tepat di pesisir timur Pasir Sakti (Desa Labuhan Ratu, Purworejo, dan Mulyo Sari).
   - Pada Desa Kedung Ringin, Mekar Sari, Pasir Sakti, Rejo Mulyo, dan Sumur Kucing, tutupan mangrove alami sangat minim atau berupa jalur hijau tambak kecil.
   - Data GMW v3 mendeteksi 9.86 ha di desa Pasir Sakti (alur tambak pedalaman) yang oleh ESA diabaikan karena ambang kerapatan kanopi.
3. **Atribut Layer**:
   - Setiap layer olahan telah dibekali atribut standar: `sumber`, `tahun_data`, dan kode pcode administratif resmi.
   - Template data primer telah dilengkapi form metadata lengkap (nama surveyor, jenis mangrove, kapasitas bibit, dll.).

---

## 5. Analisis Perbandingan Data Mangrove (ESA vs GMW vs Literatur)

| Parameter | ESA WorldCover (2021) | Global Mangrove Watch (2020) | Safe'i et al. (2020/2021) | Angelina et al. (2025) |
|---|---|---|---|---|
| **Metode & Sensor** | Sentinel-1 & Sentinel-2 (Optical + SAR 10m) | ALOS PALSAR-2 + Landsat (SAR + Optical 25m) | Interpretasi Google Earth 2018 + FHM (6 klaster plot) | Landsat (2003–2022) + DSAS EPR/NSM |
| **Definisi Tutupan** | Tutupan kanopi pohon mangrove padat (kelas 95) | Kanopi mangrove + area rawa pasang surut bervegetasi | Kawasan Hutan Mangrove Pasir Sakti / Register 15 | Kawasan Restorasi Pesisir Pasir Sakti |
| **Luas di Pasir Sakti** | **111.82 ha** | **225.85 ha** | **296.00 ha** | **27.45 ha (2004) -> 1,510.02 ha (2022)\*** |
| **Irisan Data (Overlap)** | 108.42 ha (96.9% ESA berada di dalam GMW) | 108.42 ha | — | — |
| **Karakteristik Deteksi** | Mengabaikan vegetasi jarang & pematang tambak | Menangkap mangrove tepi tambak & semak transisi | Meliputi seluruh delineasi kawasan hutan register | Meliputi zona restorasi pesisir dan pembentukan spit/akresi |

*\*Catatan*: Luas 1,510.02 ha pada Angelina et al. (2025) mencakup area kajian pesisir timur Pasir Sakti hingga perbatasan perairan muara dan pembentukan daratan akresi baru pasca-restorasi 2015–2022.

---

## 6. Daftar Kekurangan dan Masalah Teknis yang Ditemukan

1. **Duplikasi Layer Google Satelit**: Dalam `mangrove_pasir_sakti.qgz` terdapat dua layer identik `GOOGLE SATELIT` pada grup 05.
2. **Layer Dermaga Kosong**: `data/processed/osm_dermaga.gpkg` memiliki 0 objek karena tag OSM `man_made=pier` atau `harbour` tidak terpetakan di wilayah pesisir Pasir Sakti.
3. **Kerusakan Raster NDVI Oktober 2026**: File `data/processed/s2_ndvi_2026-10.tif` rusak akibat pemutusan koneksi saat unduh tile COG AWS (0 piksel valid). Perlu diproses ulang atau ditandai sebagai data gagal unduh.
4. **Data Lapangan KTH Belum Terisi**: Seluruh layer kelompok tani hutan (lokasi bibit, koordinat basecamp, titik abrasi) saat ini 0 objek. Ini memerlukan skenario data berbasis studi literatur (Dea Annisa 2024, Kusuma 2022, Safe'i 2020) atau input survei terverifikasi.
5. **Ketiadaan Layer Multitemporal Tahunan**: Dataset Sentinel-2 yang ada saat ini hanya mencakup dinamika bulanan tahun 2026 (Maret–September). Analisis perubahan luas jangka panjang (misal 2015, 2020, 2024) dan garis pantai DSAS belum dihasilkan dalam bentuk layer spasial.
6. **Portabilitas Script Lingkungan QGIS**: Script pembantu `run_pyqgis.ps1` dan `common.py` awalnya mengacu ke path hardcoded `D:\QGISsig`, sementara pada mesin aktif saat ini QGIS terpasang di `C:\Program Files\QGIS 3.44.13`.

---

## 7. Rekomendasi Perbaikan untuk Tahap Selanjutnya

1. **Pembersihan Project QGIS**:
   - Hapus duplikasi layer Google Satelit.
   - Tambahkan `dem_copernicus_30m.tif` ke dalam grup `03_Mangrove_&_Elevasi`.
   - Tambahkan layer template digitasi lainnya ke dalam grup `04_Data_Primer_Digitasi` dengan status `BELUM DIDIGITASI`.
2. **Penyempurnaan Skrip Ekstraksi Multikelas**:
   - Ekstrak seluruh kelas tutupan lahan dari `ESA_WorldCover_10m_2021_v200_S06E105_Map.tif` (Hutan, Tambak/Perairan, Permukiman, Lahan Terbuka) untuk menghasilkan Peta P2 (Tematik Kualitatif).
3. **Ekstraksi Multitemporal Garis Pantai & Mangrove**:
   - Manfaatkan komposit Sentinel-2 tahunan (2021–2026) atau data Landsat historis untuk menghitung MNDWI garis pantai dan laju abrasi/akresi (EPR) sesuai metode Angelina et al. (2025).
4. **Implementasi DSS / AHP Berbasis Data Terverifikasi**:
   - Hitung Weighted Overlay menggunakan layer nyata: NDVI kesehatan mangrove, jarak dari garis pantai terabrasi, jarak muara sungai (Way Sekampung), kelerengan/elevasi dari Copernicus DEM, dan aksesibilitas jalan.
5. **Persiapan Ekspor WebGIS**:
   - Konversikan seluruh vektor terpilih ke GeoJSON yang dioptimasi (penyederhanaan koordinat dan pemangkasan atribut berlebih) untuk disajikan di Leaflet.js.
