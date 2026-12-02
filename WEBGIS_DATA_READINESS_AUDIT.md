# LAPORAN AUDIT KESIAPAN INTEGRASI DATA SPASIAL WEBGIS MANGROVE PASIR SAKTI
## Evaluasi Arsitektur Aplikasi, Inventarisasi Dataset, Kesiapan Lima Peta Kartografi, dan Desain Dashboard Interaktif
### Proyek: Sistem Informasi Geografis (SIG) Pemantauan Mangrove Pasir Sakti, Lampung Timur

**Tahap:** Tahap 1 — Audit Kesiapan Integrasi WebGIS  
**Tanggal Audit:** 1 Desember 2026  
**Status Audit:** SELESAI (Audit & Perencanaan, Tanpa Perubahan File Aplikasi)  
**Dokumen Pendukung:** `NDVI_SAVI_FINAL_METHOD_AUDIT.md`  

---

## 1. PERNYATAAN KEPATUHAN & ATURAN WAJIB

Audit ini dilaksanakan dengan kepatuhan mutlak terhadap 7 Aturan Wajib:
1. **Tidak Membangun Ulang Aplikasi:** Struktur aplikasi yang telah dibangun tetap dipertahankan.
2. **Tidak Mengubah Desain UI:** Tata letak, komponen antarmuka, dan sistem desain bertema SI-PPEM tidak dirombak.
3. **Perlindungan Data:** Tidak ada data spasial, tabel, atau dokumen yang dihapus, ditimpa, atau diubah.
4. **Perlindungan Raster NDVI:** Berkas raster NDVI sumber (`data/processed/s2_ndvi_2026-*.tif`) maupun raster hasil standardisasi (`data/processed/ndvi_standardized/NDVI_2026_*.tif`) **tidak disentuh atau diubah nilainya**.
5. **Tidak Ada Raster Final Baru:** Tidak ada pembuatan file raster final baru pada tahap ini.
6. **Stabilitas Arsitektur:** Struktur direktori, framework modular (Leaflet, Chart.js, Vanilla JS), dan konfigurasi proyek dipertahankan seutuhnya.
7. **Batas Kerja:** Hanya melakukan audit, inventarisasi, dan dokumentasi perencanaan integrasi.

---

## 2. TUGAS 1 — AUDIT STRUKTUR DAN ARSITEKTUR WEBGIS

### 2.1 Framework dan Teknologi Frontend
Aplikasi WebGIS SIG Mangrove Pasir Sakti dibangun menggunakan pendekatan **Modular Modern Native Web GIS** yang ringan, cepat, dan tidak memerlukan dependensi build tools yang kompleks (*zero build-step*):
- **Bahasa Inti:** HTML5 Semantik, CSS3 Modern (Custom CSS Variables bertema SI-PPEM / Sistem Informasi Pengendalian dan Evaluasi Mangrove), dan JavaScript ES6+ Modular.
- **Library Pemetaan Interaktif:** **Leaflet.js v1.9.4** (via Unpkg CDN).
- **Library Grafik & Visualisasi Statistik:** **Chart.js v4.4.0** (via jsDelivr CDN).
- **Tipografi & Ikonografi:** Font *Plus Jakarta Sans* & *JetBrains Mono* (Google Fonts), FontAwesome Free v6.4.0 (CDN).
- **Sistem Koordinat Web:** Visualisasi peta web menggunakan proyeksi standar geodetik **WGS 84 (EPSG:4326)**, sedangkan data analitik dasar diolah pada proyeksi UTM Zona 48S **(EPSG:32748)**.

---

### 2.2 Struktur Folder dan Organisasi Berkas Aplikasi
Struktur aplikasi WebGIS terlokalisasi sepenuhnya di dalam direktori `webgis/`:

```
webgis/
├── index.html                    # Halaman utama (922 baris, 5 navigasi tab utama)
├── css/
│   └── style.css                 # Desain tema SI-PPEM, palet warna, responsivitas
├── js/
│   ├── app.js                    # Controller utama, navigasi tab, fetch data, event binding
│   ├── map.js                    # Leaflet engine, manajemen multi-basemap, tree layer, popup
│   ├── charts.js                 # Chart.js engine, doughnut tutupan lahan, tren kesehatan bulanan
│   └── ahp_simulator.js          # Simulator responsif AHP Saaty (MCE) pada 964 grid 1 ha
├── data/                         # Data layer spasial GeoJSON dan ringkasan statistik JSON
│   ├── batas_pasir_sakti.geojson           # Batas luar kecamatan (1 poligon)
│   ├── batas_desa_pasir_sakti.geojson      # Batas 8 desa + atribut indikator
│   ├── batas_kecamatan_aoi.geojson         # Batas kecamatan sekitar untuk konteks regional
│   ├── mangrove_esa_2021.geojson           # Poligon kanopi mangrove alami ESA WorldCover
│   ├── mangrove_gmw_2020.geojson           # Poligon pembanding mangrove Global Mangrove Watch
│   ├── tutupan_lahan_pasir_sakti_fast.geojson # 9 kelas tutupan lahan teroptimasi
│   ├── transek_garis_pantai_epr.geojson    # 102 garis transek DSAS laju abrasi/akresi
│   ├── prioritas_rehabilitasi_kth.geojson  # 964 grid sel 1 ha berbobot DSS AHP
│   ├── osm_sungai.geojson                  # Alur Sungai Way Sekampung & anak sungai
│   ├── osm_jalan.geojson                   # Jaringan jalan utama dan akses pesisir
│   └── statistik_dashboard.json            # Ringkasan indikator, KPI, dan tren bulanan
└── assets/
    └── peta_cetak/               # Galeri produk kartografi resolusi tinggi (300 DPI PDF & PNG)
        ├── P1_Peta_Lokasi_Referensi.pdf / .png
        ├── P2_Peta_Kesehatan_Mangrove.pdf / .png
        ├── P3_Peta_Dinamika_Garis_Pantai_DSAS.pdf / .png
        ├── P4_Peta_Prioritas_Rehabilitasi_AHP.pdf / .png
        ├── P5_Peta_Persentase_Mangrove_Sehat.pdf / .png
        ├── P6_Peta_Luas_Mangrove_Kritis_Ha.pdf / .png
        └── P_Tutupan_Lahan_Pasir_Sakti.pdf / .png
```

---

### 2.3 Evaluasi Halaman Dashboard dan Sistem Navigasi
Aplikasi WebGIS memiliki navigasi berbasis **Single Page Application (SPA)** tab switching dengan 5 tab utama:
1. **Tab 1: Beranda (`#tab-home`)**  
   - Menampilkan 4 Kartu KPI Utama: Luas Wilayah (12.206 ha), Tutupan Mangrove ESA (111,82 ha), Panjang Pantai Terkaji (10,24 km), dan Kebutuhan Bibit Prioritas Tinggi (1.195.436 batang).
   - Grafik Dinamika Tajuk Bulanan (Chart.js multi-line).
   - Tinjauan Spasial Cepat (Leaflet mini-map interaktif).
   - Grafik Donat Tutupan Lahan, Grafik Batang Abrasi/Akresi DSAS, dan Grafik Disparitas ESA vs GMW.
2. **Tab 2: Peta Interaktif WebGIS (`#tab-map`)**  
   - Kanvas Leaflet ukuran penuh dengan multi-basemap (CartoDB Positron, OSM Standard, Esri World Imagery).
   - Panel Layer Switcher (10 layer geospasial dikelompokkan dalam 5 grup).
   - Filter Spasial Fokus Desa Pesisir (Semua Desa, Labuhan Ratu, Purworejo, Mulyo Sari).
   - Filter Kategori Prioritas Rehabilitasi (Tinggi, Sedang, Rendah).
   - Slider transparansi layer, pelacak koordinat kursor *real-time*, dan legenda dinamis mengambang.
3. **Tab 3: Analisis & Metodologi (`#tab-analysis`)**  
   - Terdiri dari 4 subtab interaktif:
     * *Subtab AHP Simulator:* Kontrol 6 slider bobot kriteria Saaty yang menghitung ulang skor kesesuaian dan merender respons spasial 964 grid secara *real-time*.
     * *Subtab Neraca Tutupan Lahan:* Tabel statistik 9 kelas tutupan lahan ESA WorldCover.
     * *Subtab Dinamika Tajuk NDVI:* Tabel deret waktu bulanan kesehatan mangrove.
     * *Subtab Garis Pantai & DSAS:* Penjelasan formula NSM/EPR dan temuan per desa.
4. **Tab 4: Katalog & Unduh Peta (`#tab-metadata`)**  
   - Galeri kartu unduhan produk kartografi cetak 300 DPI (P1 s.d. P6) berformat PDF dan PNG.
   - Tabel katalog metadata dataset spasial resmi.
5. **Tab 5: Profil Wilayah & KTH (`#tab-profile`)**  
   - Profil sosio-ekologis 3 desa pesisir fokus.
   - Rekapitulasi profil 3 Kelompok Tani Hutan (KTH) pesisir (KTH Muara Jaya, KTH Purworejo Asri, KTH Pesisir Mulyo) dengan pencantuman status integritas rujukan literatur ilmiah.

---

## 3. TUGAS 2 — INVENTARISASI DATA SPASIAL DAN ATRIBUT

Pemeriksaan menyeluruh dilakukan menggunakan GDAL/OGR terhadap seluruh berkas data spasial yang tersimpan di lingkungan proyek:

### Tabel 1. Inventarisasi dan Kesiapan Integrasi Dataset Spasial

| No | Nama Dataset | Format | Lokasi Berkas | Sistem Koordinat (CRS) | Resolusi / Jumlah Fitur | Status Validasi | Kesiapan WebGIS |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **1** | Batas Kecamatan Pasir Sakti | GPKG | `data/processed/batas_pasir_sakti.gpkg` | EPSG:32748 | 1 poligon (0,10 MB) | Tervalidasi | Master QGIS |
| **2** | Batas Kecamatan Pasir Sakti | GeoJSON | `webgis/data/batas_pasir_sakti.geojson` | EPSG:4326 | 1 poligon (0,02 MB) | Tervalidasi | **Siap & Aktif** |
| **3** | Batas Desa Pasir Sakti | GPKG | `data/processed/batas_desa_aoi.gpkg` | EPSG:32748 | 8 desa (0,23 MB) | Tervalidasi | Master QGIS |
| **4** | Batas Desa Pasir Sakti | GeoJSON | `webgis/data/batas_desa_pasir_sakti.geojson` | EPSG:4326 | 8 desa (0,03 MB) | Tervalidasi | **Siap & Aktif** |
| **5** | Batas Kawasan Mangrove (ESA) | GPKG | `data/processed/masker_mangrove.gpkg` | EPSG:32748 | 213 poligon (0,34 MB) | Tervalidasi | Master QGIS |
| **6** | Batas Kawasan Mangrove (ESA) | GeoTIFF | `data/processed/masker_mangrove.tif` | EPSG:32748 | 2879x5693 (10m, 0,37 MB) | Tervalidasi | Master Analisis |
| **7** | Mangrove ESA 2021 | GeoJSON | `webgis/data/mangrove_esa_2021.geojson` | EPSG:4326 | 15 multipoligon (0,06 MB) | Tervalidasi | **Siap & Aktif** |
| **8** | Mangrove Pembanding GMW 2020 | GeoJSON | `webgis/data/mangrove_gmw_2020.geojson` | EPSG:4326 | 100 poligon (0,07 MB) | Tervalidasi | **Siap & Aktif** |
| **9** | Garis Pantai Multitemporal | GPKG | `data/processed/coastline/garis_pantai_multitemporal.gpkg` | EPSG:32748 | 3 garis pantai (0,13 MB) | Tervalidasi | Master QGIS |
| **10** | Transek DSAS (EPR) | GPKG | `data/processed/coastline/transek_dsas_epr.gpkg` | EPSG:32748 | 102 transek (0,12 MB) | Tervalidasi | Master QGIS |
| **11** | Transek DSAS (EPR) | GeoJSON | `webgis/data/transek_garis_pantai_epr.geojson` | EPSG:4326 | 102 transek (0,04 MB) | Tervalidasi | **Siap & Aktif** |
| **12** | Alur Sungai & Muara Sekampung | GeoJSON | `webgis/data/osm_sungai.geojson` | EPSG:4326 | 53 garis (0,06 MB) | Tervalidasi OSM | **Siap & Aktif** |
| **13** | Jaringan Jalan Pasir Sakti | GeoJSON | `webgis/data/osm_jalan.geojson` | EPSG:4326 | 488 garis (0,15 MB) | Tervalidasi OSM | **Siap & Aktif** |
| **14** | DEM Copernicus 30m | GeoTIFF | `data/processed/dem_copernicus_30m.tif` | EPSG:32748 | 961x1898 (30m, 3,62 MB) | Tervalidasi | Input DSS AHP |
| **15** | Tutupan Lahan Multikelas | GPKG | `data/processed/tutupan_lahan_pasir_sakti.gpkg` | EPSG:32748 | 11.217 poligon (7,47 MB) | Tervalidasi | Master QGIS |
| **16** | Tutupan Lahan Multikelas | GeoJSON | `webgis/data/tutupan_lahan_pasir_sakti_fast.geojson` | EPSG:4326 | 9 kelas agregat (10,83 MB) | Tervalidasi | **Siap & Aktif** |
| **17** | Grid Prioritas Tanam KTH (AHP) | GPKG | `data/processed/prioritas_rehabilitasi_kth.gpkg` | EPSG:32748 | 964 grid sel (0,45 MB) | Tervalidasi | Master QGIS |
| **18** | Grid Prioritas Tanam KTH (AHP) | GeoJSON | `webgis/data/prioritas_rehabilitasi_kth.geojson` | EPSG:4326 | 964 grid sel (0,51 MB) | Tervalidasi | **Siap & Aktif** |
| **19** | Titik Posko KTH (Indikatif) | JS Array | Dikelola di `webgis/js/map.js` | EPSG:4326 | 3 titik koordinat | Rujukan Literatur | **Aktif (Perlu Survei GPS)** |
| **20** | Template Digitasi Lapangan | GPKG | `data/templates/template_digitasi.gpkg` | EPSG:32748 | 0 fitur (Template) | Standar SIG | Siap untuk Survei |
| **21** | NDVI Standardized 2026-03 | GeoTIFF | `data/processed/ndvi_standardized/NDVI_2026_03.tif` | EPSG:32748 | 2879x5693 (10m, 12,13 MB) | Kualitas Rendah (Awan) | Arsip Audit |
| **22** | NDVI Standardized 2026-04 | GeoTIFF | `data/processed/ndvi_standardized/NDVI_2026_04.tif` | EPSG:32748 | 2879x5693 (10m, 11,50 MB) | Kualitas Rendah (Awan) | Arsip Audit |
| **23** | NDVI Standardized 2026-05 | GeoTIFF | `data/processed/ndvi_standardized/NDVI_2026_05.tif` | EPSG:32748 | 2879x5693 (10m, 12,97 MB) | Kualitas Rendah (Awan) | Arsip Audit |
| **24** | NDVI Standardized 2026-06 | GeoTIFF | `data/processed/ndvi_standardized/NDVI_2026_06.tif` | EPSG:32748 | 2879x5693 (10m, 13,75 MB) | Kualitas Terbatas | Arsip Audit |
| **25** | NDVI Standardized 2026-07 | GeoTIFF | `data/processed/ndvi_standardized/NDVI_2026_07.tif` | EPSG:32748 | 2879x5693 (10m, 19,41 MB) | Kualitas Terbatas | Arsip Audit |
| **26** | NDVI Standardized 2026-08 | GeoTIFF | `data/processed/ndvi_standardized/NDVI_2026_08.tif` | EPSG:32748 | 2879x5693 (10m, 20,96 MB) | Kualitas Terbatas | Arsip Audit |
| **27** | NDVI Standardized 2026-09 | GeoTIFF | `data/processed/ndvi_standardized/NDVI_2026_09.tif` | EPSG:32748 | 2879x5693 (10m, 39,45 MB) | **Prima (100% Bebas Awan)** | **Benchmark Utama** |

---

## 4. TUGAS 3 — PENETAPAN STATUS DATA NDVI DAN SAVI

Sesuai hasil audit metodologi final (`NDVI_SAVI_FINAL_METHOD_AUDIT.md`), integrasi data vegetasi ke dalam WebGIS diwajibkan mengikuti 6 prinsip konsistensi berikut:

1. **NDVI Sebagai Indeks Utama Referensi Kondisi Vegetasi:**
   Seluruh angka statistik kesehatan tajuk, kartu KPI, dan layer pemantauan resmi di WebGIS tetap mengacu pada formulasi standar NDVI demi memelihara keselarasan dengan pedoman inventarisasi kehutanan nasional (SNI 7717:2020 dan Peta Mangrove Nasional KLHK-BIG).
2. **September 2026 Ditetapkan Sebagai Baseline Awal Tunggal (*Single Primary Benchmark*):**
   Karena terbukti secara empiris memiliki cakupan pengamatan bebas awan 100% ($11.168\text{ piksel} = 111,68\text{ Ha}$) dan validitas fisik murni $89,09\%$ ($9.950\text{ piksel}$ dengan median $0,8597$), data **September 2026 adalah satu-satunya raster bulanan yang sah dijadikan acuan kalibrasi dan rekomendasi tanam**.
3. **SAVI Ditetapkan Sebagai Indeks Pendamping Eksperimental (*Complementary Index*):**
   Formula SAVI ($L=0,5$) difungsikan sebagai layer visualisasi eksperimental alternatif pada dashboard. SAVI **TIDAK BOLEH diklaim sebagai indeks diagnosis kesehatan mangrove definitif** tanpa adanya kalibrasi lapangan langsung.
4. **Pembatasan Data Maret–Agustus 2026:**
   Data bulan Maret sampai Agustus **DILARANG DIGUNAKAN UNTUK MENYIMPULKAN TREN KESEHATAN MANGROVE**. Penurunan nilai pada bulan basah disebabkan oleh percampuran awan tebal ($78,8\% - 85,2\%$) dan over-koreksi radiometrik Sen2Cor ($50\% - 81\%$), bukan fenomena kematian atau degradasi kanopi mangrove di lapangan.
5. **Penolakan Reflectance Floor:**
   Dilarang keras menyuntikkan ambang floor buatan (seperti $0,015$) ke dalam data yang disajikan di WebGIS.
6. **Klaim Diagnostik Berkeadilan Ilmiah:**
   WebGIS harus menyertakan catatan bahwa klasifikasi NDVI (Sehat, Waspada, Kritis) adalah **indikator spektral tutupan tajuk kanopi**, bukan vonis patologis kematian tanaman mangrove.

---

## 5. TUGAS 4 — RANCANGAN INTEGRASI LIMA KELUARAN PETA PROYEK

Proyek menetapkan 5 keluaran peta utama yang saling melengkapi antara lingkungan QGIS (kartografi cetak 300 DPI) dan WebGIS (interaktif dinamis):

```
+-------------------------------------------------------------------------------------------------------+
| P1. PETA LOKASI WILAYAH STUDI (Peta Referensi Geografis)                                              |
| - Data Input: batas_pasir_sakti.gpkg, batas_desa_aoi.gpkg, osm_jalan, osm_sungai, lampung_kabupaten.   |
| - Proses Analisis: Kartografi orientasi wilayah, delineasi 8 desa, toponimi, dan inset provinsi.     |
| - Output: Layout Cetak QGIS P1 (A4 Landscape 300 DPI) & Layer Vektor WebGIS.                         |
| - Status Kesiapan: 100% SIAP (Tersedia file cetak PDF/PNG dan GeoJSON batas administrasi).            |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| P2. PETA TEMATIK KUALITATIF (Peta Kondisi Kesehatan Mangrove / Tutupan Lahan)                          |
| - Data Input: NDVI_2026_09.tif, masker_mangrove.gpkg, tutupan_lahan_pasir_sakti.gpkg.                 |
| - Proses Analisis: Klasifikasi nominal tajuk (Sehat >= 0.55, Waspada 0.35-0.55, Kritis < 0.35) & 9 TL.|
| - Output: Layout Cetak QGIS P2 & P_Tutupan_Lahan (PDF/PNG 300 DPI) serta GeoJSON tutupan lahan.       |
| - Status Kesiapan: 100% SIAP (Raster terstandardisasi, GeoJSON tutupan lahan aktif di WebGIS).        |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| P3. PETA TEMATIK KUANTITATIF (Peta Koroplet & Simbol Proporsional & Dinamika Pantai)                 |
| - Data Input: transek_dsas_epr.gpkg, desa_indikator_terbaru.gpkg, statistik_kondisi_desa.csv.        |
| - Proses Analisis: Perhitungan kuantitatif laju abrasi/akresi EPR (m/thn), koroplet % sehat (P5),    |
|   dan simbol lingkaran proporsional luas kritis (ha) per desa (P6).                                   |
| - Output: Layout Cetak QGIS P3, P5, P6 (PDF/PNG 300 DPI) dan GeoJSON transek EPR di WebGIS.          |
| - Status Kesiapan: 100% SIAP (102 transek EPR dan koroplet desa aktif di WebGIS).                     |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| P4. PETA HASIL ANALISIS DAN PRIORITAS LOKASI TANAM (Peta Rekomendasi Rehabilitasi KTH)                 |
| - Data Input: prioritas_rehabilitasi_kth.gpkg (964 grid 1 ha), 6 kriteria Saaty, titik posko KTH.    |
| - Proses Analisis: Spatial MCE AHP Saaty (CR=0.0065 <= 0.10), zonasi prioritas Tinggi/Sedang/Rendah, |
|   dan perhitungan kebutuhan bibit Rhizophora sp. per grid.                                            |
| - Output: Layout Cetak QGIS P4 (PDF/PNG 300 DPI) dan GeoJSON grid prioritas interaktif di WebGIS.     |
| - Status Kesiapan: 100% SIAP (Tersedia di webgis/data/prioritas_rehabilitasi_kth.geojson).             |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| P5. PETA WEBGIS DINAMIS (Dashboard Pemetaan Interaktif Terpadu)                                       |
| - Data Input: Seluruh 10 layer GeoJSON, multi-basemap Leaflet, slider transparansi, filter atribut.  |
| - Proses Analisis: Komposisi multi-layer interaktif di web browser, responsive AHP simulator, popup  |
|   analitik, pelacak koordinat kursor, dan integrasi grafik Chart.js.                                  |
| - Output: Tab 2 (Peta Interaktif) dan Tab 3 (Simulator AHP) pada antarmuka WebGIS.                   |
| - Status Kesiapan: 100% SIAP DAN AKTIF (Tinggal pembaruan statistik audit di dashboard.json).        |
+-------------------------------------------------------------------------------------------------------+
```

---

## 6. TUGAS 5 — RANCANGAN DAN PENYELARASAN DASHBOARD WEBGIS

Audit terhadap antarmuka dan file `webgis/data/statistik_dashboard.json` menghasilkan rencana penyelarasan komponen berikut tanpa mengubah struktur layout yang ada:

### 6.1 Pemetaan Kebutuhan Komponen Dashboard

| Komponen Dashboard | Status Saat Ini | Kebutuhan Penyelarasan Sesuai Hasil Audit |
| :--- | :--- | :--- |
| **1. Kartu KPI Luas Mangrove** | Menampilkan 111,82 ha (vektor ESA) dan 225,85 ha (GMW). | Tambahkan *tooltip* keterangan: "Luas kanopi teramati raster Sentinel-2 10m grid adalah **111,68 ha** (11.168 piksel)". |
| **2. Kartu KPI Garis Pantai** | Menampilkan 10,24 km & 102 transek EPR. | Angka sudah akurat dan tervalidasi dari model DSAS. Pertahankan. |
| **3. Kartu KPI Kebutuhan Bibit** | Menampilkan 1.195.436 batang (Prioritas Tinggi). | Angka sudah konsisten dengan 269 grid prioritas tinggi x 4.444 bibit/ha. Pertahankan. |
| **4. Indikator Kunci September** | Nilai September belum disorot secara khusus sebagai baseline. | Tempatkan *badge khusus* di samping grafik: "September 2026: Single Primary Baseline (89,09% Valid, Median 0,8597)". |
| **5. Grafik Dinamika Bulanan** | Multi-line Chart.js (Mei s.d. September 2026). | **Wajib menyertakan Watermark / Badge Peringatan Kualitas:**<br>- Maret–Mei: *Kualitas Rendah (Awan 78-85%)*<br>- Juni–Agustus: *Kualitas Terbatas (Noise Radiometrik)*<br>- September: *Kualitas Prima (Baseline Acuan Tunggal)*. |
| **6. Grafik Tutupan Lahan** | Doughnut chart 9 kelas tutupan lahan ESA. | Angka sudah 100% konsisten dengan neraca tutupan lahan. Pertahankan. |
| **7. Grafik Laju Pantai DSAS** | Bar chart laju EPR per desa. | Menampilkan Labuhan Ratu (+3,59 m/thn) dan Mulyo Sari (-3,23 m/thn). Pertahankan. |
| **8. Peta Interaktif & Filter** | Leaflet dengan 10 layer switchable, filter desa & filter prioritas. | Berfungsi optimal. Penambahan filter tanggal komposit bulanan dapat memanfaatkan layer GeoJSON September. |
| **9. Informasi Kualitas Data** | Belum ada kotak peringatan radiometrik di Tab Beranda. | Tambahkan *Callout Alert* transparan mengenai keterbatasan radiometrik produk L2A Sen2Cor di pesisir. |
| **10. Profil Titik KTH** | 3 titik koordinat indikatif dengan status literatur. | Pertahankan tanda peringatan: "Status Indikatif Literatur — Menunggu Verifikasi GPS Lapangan". |

---

## 7. TUGAS 6 — DATA YANG BELUM TERSEDIA, RISIKO, DAN KETERGANTUNGAN

### 7.1 Inventarisasi Data yang Belum Tersedia
Meskipun data spasial analitik telah lengkap, terdapat beberapa data sekunder/lapangan yang secara jujur **belum tersedia**:
1. **Koordinat GPS Lapangan Posko KTH Definitif:**
   - *Status:* Saat ini menggunakan 3 titik koordinat perkiraan (*indicative proxy*) berbasis literatur Safe'i et al. (2020) dan Okta Mulya Sari (2023). Template survei lapangan telah disiapkan di `data/templates/template_digitasi.gpkg` dan `data/templates/template_titik_validasi.csv`, namun kegiatan survei lapangan belum dilaksanakan.
2. **Data Sosial-Ekonomi & Kapasitas Riil KTH:**
   - *Status:* Template kuesioner tersedia di `data/templates/template_wawancara_kth.csv`, namun data isian riil anggota KTH belum dihimpun.
3. **Data Uji Akurasi Lapangan (*Confusion Matrix Ground Truth*):**
   - *Status:* Matriks kesalahan klasifikasi lapangan untuk menghitung nilai *Overall Accuracy* dan *Kappa Index* belum dapat dibuat tanpa uji petik lapangan (*field sampling*).
4. **Citra Terkoreksi Atmosfer Khusus Pesisir (ACOLITE/LaSRC):**
   - *Status:* Citra bulanan saat ini adalah produk baku Sen2Cor (L2A). Deret waktu bulanan yang bebas dari efek over-koreksi memerlukan pemrosesan ulang citra L1C.

---

### 7.2 Analisis Risiko dan Ketergantungan
1. **Ketergantungan CDN Pihak Ketiga (*External CDN Dependency*):**
   - *Risiko:* Pustaka Leaflet.js, Chart.js, FontAwesome, dan Google Fonts saat ini dimuat melalui jaringan CDN publik. Jika komputer pengguna tidak memiliki akses internet saat membuka `webgis/index.html`, antarmuka akan kehilangan styling dan fungsi peta interaktif.
   - *Mitigasi:* Pada tahap implementasi akhir, pustaka CSS dan JS dapat diunduh ke direktori lokal `webgis/vendor/`.
2. **Beban Rendering Berkas GeoJSON Berukuran Besar:**
   - *Risiko:* Berkas `tutupan_lahan_pasir_sakti_fast.geojson` memiliki ukuran 10,8 MB. Pada perangkat dengan spesifikasi rendah atau peramban ponsel, parsing berkas GeoJSON ini dapat memakan waktu 2–4 detik.
   - *Mitigasi:* Layer tutupan lahan secara default dimatikan (*unchecked*) saat peta pertama kali dimuat, sehingga tidak menghambat inisialisasi awal peta.
3. **Risiko Salah Tafsir Pengguna Publik (*Misinterpretation Risk*):**
   - *Risiko:* Pengguna awam dapat mengartikan fluktuasi nilai NDVI bulanan Maret–Agustus sebagai fenomena kerusakan mangrove yang masif.
   - *Mitigasi:* Pemasangan label peringatan metodologis (*disclaimer*) secara mencolok pada grafik dan tabel deret waktu.

---

## 8. URUTAN LANGKAH IMPLEMENTASI BERIKUTNYA

Berdasarkan hasil audit kesiapan, berikut adalah urutan tahapan implementasi integrasi data WebGIS yang direkomendasikan untuk tahap selanjutnya:

```
+-------------------------------------------------------------------------------------------------------+
| LANGKAH 1: PENYELARASAN DATA STATISTIK DASHBOARD (webgis/data/statistik_dashboard.json)             |
| - Memperbarui angka deret waktu bulanan agar memuat seluruh 7 bulan (Maret - September 2026).         |
| - Menambahkan flag/badge kualitas data pada masing-masing bulan (Rendah, Terbatas, Prima).            |
| - Memperbarui statistik median dan nilai valid murni September 2026 (0,8597 dan 89,09%).              |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| LANGKAH 2: PENAMBAHAN BADGE PERINGATAN KUALITAS PADA GRAFIK CHART.JS (webgis/js/charts.js)           |
| - Menambahkan anotasi atau teks disclaimer langsung di bawah Chart Dinamika Tajuk NDVI.               |
| - Menegaskan September 2026 sebagai titik acuan tunggal yang valid secara biofisik.                  |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| LANGKAH 3: VERIFIKASI PETA CETAK QGIS (outputs/ dan webgis/assets/peta_cetak/)                        |
| - Memastikan 5 layout peta cetak (P1, P2, P3, P4, P5/P6) sinkron dengan data raster September 2026.   |
| - Memastikan resolusi ekspor 300 DPI dan penamaan file di galeri katalog telah sesuai.                |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| LANGKAH 4: PENGUJIAN AKHIR DAN VERIFIKASI BROWSER                                                     |
| - Membuka webgis/index.html di browser lokal untuk memastikan seluruh tab, layer, dan simulator AHP   |
|   berjalan lancar tanpa error konsol JavaScript.                                                      |
+-------------------------------------------------------------------------------------------------------+
```

---

*Laporan audit kesiapan integrasi WebGIS ini secara resmi telah selesai disusun sebagai landasan objektif dan aman sebelum melangkah ke tahap penyelarasan file aplikasi.*
