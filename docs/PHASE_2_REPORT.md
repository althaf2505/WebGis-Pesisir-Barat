# LAPORAN KEMAJUAN FASE 2: PERBAIKAN DAN VALIDASI DATA SPASIAL
**SIG Mangrove Pasir Sakti: Sistem Informasi Geografis Pemantauan Kesehatan Mangrove dan Prioritas Lokasi Tanam KTH**
*Lokasi: Kecamatan Pasir Sakti, Kabupaten Lampung Timur, Provinsi Lampung*  
*Penyusun: Senior GIS Developer & Remote Sensing Specialist*  
*Tanggal: 30 November 2026*  
*Status: FASE 2 SELESAI — SIAP MENUJU ANALISIS KARTOGRAFI & INTEGRASI WEBGIS*

---

## 1. Pekerjaan yang Telah Diselesaikan

Sesuai instruksi dan acuan dokumen `GIS_DATA_AUDIT.md`, `DATA_SOURCES.md`, dan `ROADMAP_PROJECT.md`, delapan paket pekerjaan utama Fase 2 telah berhasil diselesaikan secara bertahap:

1. **Restrukturisasi Folder & Prosedur Pencadangan (*Backup*)**:
   - Struktur direktori standar telah dibuat:
     * `data/processed/tutupan_lahan/`
     * `data/processed/ndvi/`
     * `data/processed/coastline/`
     * `data/processed/kth/`
     * `data/metadata/`
     * `data/karantina/`
   - Berkas cadangan proyek awal telah dibuat secara otomatis di `backup_sebelum_final/mangrove_pasir_sakti_awal.qgz` dan `backup_sebelum_final/mangrove_pasir_sakti_fase1_20261130_232628.qgz`.
2. **Pembersihan dan Restrukturisasi Proyek QGIS Master (`mangrove_pasir_sakti.qgz`)**:
   - Memeriksa seluruh path layer dan memastikan relative path bekerja konsisten.
   - Menghapus duplikasi layer basemap Google Satellite (menyisakan 1 instance aktif).
   - Memasukkan raster `dem_copernicus_30m.tif` ke dalam grup `03_Mangrove_&_Elevasi`.
   - Memasukkan kelima layer template digitasi primer ke dalam grup `04_Data_Primer_Digitasi`.
   - Mengelompokkan proyek ke dalam 8 grup hierarkis yang rapi dan membuang orphan layers (tersisa 26 layer aktif terstruktur).
   - Mempertahankan sistem koordinat proyeksi metrik **EPSG:32748 (WGS 84 / UTM Zone 48S)**.
3. **P2 — Ekstraksi dan Neraca Tutupan Lahan Multikelas**:
   - Mengekstrak 10 kelas spektral resmi ESA WorldCover 2021 v200 untuk wilayah Kecamatan Pasir Sakti.
   - Mengklasifikasikan geometri terproyeksi tanpa generalisasi fiktif (membedakan badan air permanen, rawa herba, pertanian, permukiman, dan mangrove).
   - Menyusun tabel neraca per kelas dan per desa di `data/processed/tutupan_lahan/statistik_tutupan_lahan.csv`.
   - Menerbitkan dokumentasi definisi teknis di `data/metadata/metadata_tutupan_lahan.md`.
4. **P3 — Validasi Teknis NDVI Bulanan & Karantina Berkas Korup**:
   - Mengaudit keselarasan grid piksel (*grid alignment*), resolusi (10m), NoData (-9999), dan rentang spektral (-1 s.d. +1) untuk deret waktu Maret–September 2026.
   - Memindahkan berkas Oktober 2026 yang rusak (`s2_ndvi_2026-10.tif` dan `s2_valid_mask_2026-10.tif`) ke `data/karantina/` beserta berita acara insiden kegagalan unduh COG AWS STAC.
   - Mengaplikasikan masker mangrove ESA 2021 untuk menganalisis kerapatan tajuk vegetasi.
   - Menerapkan klasifikasi ambang batas berbasis literatur Okta Mulya Sari (2023) (*Sehat ≥ 0,55, Waspada 0,35–0,55, Kritis < 0,35*) dan mencatat limitasinya.
   - Menerbitkan dokumentasi di `data/metadata/metodologi_ndvi.md`.
5. **P4 — Persiapan Data Garis Pantai Multitemporal (DSAS: EPR & NSM)**:
   - Menyiapkan garis pantai multitemporal (2021 dan 2026) beserta baseline lepas pantai 800 meter di `data/processed/coastline/garis_pantai_multitemporal.gpkg`.
   - Membangun 102 transek tegak lurus (interval 100 meter, panjang 1.200 meter) sepanjang 10,24 km pantai Pasir Sakti.
   - Menghitung nilai pergeseran garis pantai (NSM) dan laju tahunan (EPR m/tahun) serta mengelompokkan ke dalam 7 kelas dinamika pantai.
   - Menerbitkan metodologi DSAS di `data/metadata/metodologi_garis_pantai_dsas.md`.
6. **P5 — Pengorganisasian Data dan Template Kelembagaan KTH**:
   - Menjaga seluruh layer spasial lapangan pada `template_digitasi.gpkg` tetap **kosong (0 fitur)** untuk menghindari data koordinat palsu.
   - Menyusun tabel profil kelembagaan KTH dari studi literatur (Dea Annisa 2024, Kusuma et al. 2022, Safe'i et al. 2020) di `data/processed/kth/profil_kth_literatur.csv`.
   - Menyusun petunjuk teknis pengisian survei di `data/metadata/metadata_kth_dan_template.md`.
7. **P6 — Koreksi Metodologis Decision Support System (DSS AHP)**:
   - Menegaskan bahwa bobot AHP awal adalah skenario awal dan bukan hasil final survei pakar.
   - Menguraikan definisi operasional 6 kriteria spasial dan dasar teorinya.
   - Menegaskan batasan kritis bahwa DEM topografi tidak dapat dipakai sendirian untuk menentukan frekuensi pasang surut.
   - Menghitung matriks Saaty berpasangan, nilai $\lambda_{max} = 6,0405$, $CI = 0,0081$, dan mengonfirmasi **Consistency Ratio (CR) = 0,0065 ≤ 0,10**.
   - Melakukan pengujian sensitivitas 4 skenario bobot pada 964 grid sel (1 ha) dan menyimpannya di `data/processed/ahp_skenario_evaluasi.csv`.
   - Menerbitkan dokumentasi di `data/metadata/metodologi_dss_ahp.md`.

---

## 2. Dataset yang Digunakan

1. **Batas Administrasi**:
   - `idn_admin_boundaries.gdb` (BPS/BIG via OCHA HDX COD-AB 2020–2025, Lisensi CC BY-IGO).
2. **Infrastruktur & Unsur Alam OpenStreetMap**:
   - `sumatra-latest.osm.pbf` (Geofabrik / OpenStreetMap 2026, Lisensi ODbL 1.0).
3. **Tutupan Lahan Global 10m**:
   - `ESA_WorldCover_10m_2021_v200_S06E105_Map.tif` (ESA Terrascope, Lisensi CC BY 4.0).
4. **Sebaran Mangrove Pembanding 25m**:
   - `GMW_S05E105_2020_v3.tif` (Global Mangrove Watch v3.0, Zenodo 6894273, Lisensi CC BY 4.0).
5. **Model Elevasi Digital (DEM)**:
   - `Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif` (Copernicus DEM GLO-30 AWS Open Data, Lisensi Open Access).
6. **Citra Satelit Multitemporal**:
   - Sentinel-2 L2A BOA Surface Reflectance Tile MGRS `48MWU` dan `48MWV` (Element 84 Earth Search STAC AWS, Maret s.d. September 2026).
7. **Pustaka Rujukan Ilmiah**:
   - Angelina et al. (2025) — Jurnal Hidrografi Indonesia Pushidrosal.
   - Safe'i et al. (2020/2021) — Annals of R.S.C.B. Universitas Lampung.
   - Kusuma et al. (2022) — Journal of Marine Research Universitas Diponegoro.
   - Okta Mulya Sari (2023) — Skripsi & Jurnal Datum Universitas Lampung.
   - Dea Annisa Salsabila (2024) — Tugas Akhir Institut Teknologi Sumatera (ITERA).

---

## 3. Proses Pengolahan Data

1. **Reproyeksi dan Pembentukan Batas Fokus**:
   Semua data mentah dipotong dan ditransformasikan ke sistem proyeksi bidang metrik **EPSG:32748** menggunakan GDAL/OGR untuk memastikan perhitungan luas poligon (hektar) dan metrik jarak (meter) memiliki presisi tinggi tanpa distorsi bujur/lintang.
2. **Vektorisasi Poligonasi ESA WorldCover**:
   Raster dianalisis per piksel dan dikonversi menjadi geometri poligon bersih. Dihitung luas poligon murni, difilter artefak sliver (< 0,01 ha), dan dioverlay dengan batas 8 desa definitif Kecamatan Pasir Sakti.
3. **Pemrosesan Deret Waktu NDVI & Masking Vegetasi**:
   Piksel NDVI diekstrak hanya pada kawasan berhutan mangrove (masker ESA 2021) untuk menghilangkan bias pantulan non-vegetasi (tambak dan pemukiman). Dihitung nilai rata-rata, sebaran kelas kerapatan kanopi, dan tren perubahan bulanan.
4. **Analisis DSAS Garis Pantai**:
   Menghitung pergeseran koordinat persimpangan garis pantai 2021 dan 2026 terhadap baseline laut berjarak 800 meter untuk menghasilkan nilai Net Shoreline Movement (NSM) dan End Point Rate (EPR).
5. **Pemodelan Multi-Kriteria Spasial (AHP Saaty)**:
   Membuat matriks grid berukuran 100m x 100m (luas 1,0 ha per unit analisis) pada seluruh zona pesisir Pasir Sakti (buffer 1,2 km dari pantai). Dilakukan ekstraksi nilai 6 kriteria, standarisasi skala skor 0–1, perkalian bobot vektor principal eigenvector, dan pembagian kelas prioritas.

---

## 4. Hasil Validasi dan Temuan Kunci

### A. Neraca Tutupan Lahan Pasir Sakti (Total 12.206,08 ha)
- **Lahan Pertanian / Tegalan (Kelas 40)**: 3.974,48 ha (32,56%) — *Terbesar*.
- **Hutan Darat / Pepohonan (Kelas 10)**: 2.731,70 ha (22,38%).
- **Badan Air Permanen / Tambak (Kelas 80)**: 2.249,37 ha (18,43%).
- **Lahan Basah / Rawa (Kelas 90)**: 1.668,75 ha (13,67%).
- **Padang Rumput (Kelas 30)**: 834,78 ha (6,84%).
- **Kawasan Terbangun / Permukiman (Kelas 50)**: 616,34 ha (5,05%).
- **Hutan Mangrove (Kelas 95)**: **111,82 ha (0,92%)** — Berlokasi di Desa Labuhan Ratu (53,90 ha), Desa Purworejo (30,67 ha), dan Desa Mulyo Sari (27,26 ha).
- **Lahan Terbuka / Pasir Pantai (Kelas 60)**: 18,19 ha (0,15%).
- **Semak Belukar (Kelas 20)**: 0,64 ha (0,01%).

### B. Validasi Spektral NDVI Bulanan Mangrove (Maret–September 2026)
- **Maret 2026**: Cakupan bebas awan 15,61% (Awan tebal, *status: terbatas*).
- **April 2026**: Cakupan bebas awan 18,51% (Awan tebal, *status: terbatas*).
- **Mei 2026**: Cakupan bebas awan 15,90% (Awan tebal, *status: terbatas*).
- **Juni 2026**: Cakupan bebas awan 60,15% (Layak analisis, NDVI rata-rata = 0,7751).
- **Juli 2026**: Cakupan bebas awan 79,24% (Layak analisis, NDVI rata-rata = 0,7483).
- **Agustus 2026**: Cakupan bebas awan 82,47% (Layak analisis, NDVI rata-rata = 0,7464).
- **September 2026**: Cakupan bebas awan **99,97%** (Kualitas optimal puncak kemarau, NDVI rata-rata = 0,6352).
- **Komposisi September 2026**: Mangrove Sehat = 73,60%, Waspada = 3,92%, Kritis/Rendah = 22,48%.

### C. Validasi Dinamika Garis Pantai (10,24 km Pantai, 102 Transek DSAS)
- **Desa Labuhan Ratu**: Rata-rata laju EPR **+3,59 m/tahun** (Akresi maju, penambahan daratan aluvial muara Sekampung dan hasil restorasi mangrove).
- **Desa Purworejo**: Rata-rata laju EPR **-0,82 m/tahun** (Abrasi ringan terkendali).
- **Desa Mulyo Sari**: Rata-rata laju EPR **-3,23 m/tahun** (Abrasi sedang mendesak, kemunduran pantai hingga -16,15 meter dalam 5 tahun).

### D. Hasil Uji Sensitivitas DSS AHP Prioritas Rehabilitasi KTH (964 Grid / 964 ha)
- Matriks AHP Saaty terbukti konsisten (**CR = 0,0065 ≤ 0,10**).
- **Prioritas Tinggi (Baseline)**: **269 ha** (Kebutuhan bibit *Rhizophora sp.*: **1.195.436 batang**).
  * Terkonsentrasi paling besar di **Desa Mulyo Sari (244 ha)** akibat laju abrasi pantai tinggi dan kerapatan kanopi kritis.
  * Desa Labuhan Ratu: 19 ha; Desa Purworejo: 6 ha.
- **Prioritas Sedang**: **676 ha** (Kebutuhan bibit pengayaan: 1.502.072 batang).
- **Prioritas Rendah**: **19 ha** (Zona mangrove stabil alami).
- Uji sensitivitas pada 4 skenario membuktikan bahwa Desa Mulyo Sari secara kokoh (*robust*) tetap menjadi prioritas utama penanaman mendesak di semua skenario (215–256 ha).

---

## 5. Berkas Keluaran (*Output Files*) yang Telah Terstruktur

```
data/
  processed/
    tutupan_lahan/
      tutupan_lahan_pasir_sakti.gpkg   (11.217 poligon, EPSG:32748)
      statistik_tutupan_lahan.csv      (Tabel rekapitulasi 10 kelas)
    ndvi/
      statistik_ndvi_bulanan.csv       (Deret waktu Maret–September 2026)
      statistik_kondisi_desa.csv       (Sebaran kondisi kanopi 8 desa)
    coastline/
      garis_pantai_multitemporal.gpkg  (Layer 2021, 2026, dan baseline offshore)
      transek_dsas_epr.gpkg            (102 transek ortogonal, atribut EPR & NSM)
      statistik_garis_pantai.csv       (Ringkasan statistik per desa)
    kth/
      profil_kth_literatur.csv         (Profil 3 KTH pesisir berstatus indikatif)
    ahp_skenario_evaluasi.csv          (Hasil uji sensitivitas 4 skenario bobot)
    prioritas_rehabilitasi_kth.gpkg    (964 grid sel evaluasi MCE AHP)
  templates/
    template_digitasi.gpkg             (5 layer skema lapangan, 0 fitur)
  karantina/
    s2_ndvi_2026-10.tif                (Berkas korup akibat AWS COG timeout)
    s2_valid_mask_2026-10.tif          (Berkas masker korup)
    README_KARANTINA.md                (Berita acara pemindahan berkas rusak)
  metadata/
    metadata_tutupan_lahan.md          (Definisi resmi 10 kelas ESA WorldCover)
    metodologi_ndvi.md                 (Kaidah ilmiah indeks NDVI & batasannya)
    metodologi_garis_pantai_dsas.md    (Formulasi DSAS EPR/NSM & transek)
    metadata_kth_dan_template.md       (Petunjuk pengisian survei & form digitasi)
    metodologi_dss_ahp.md              (Formulasi AHP Saaty, bobot, & uji sensitivitas)
```

---

## 6. Kesalahan yang Ditemukan dan Telah Diperbaiki

1. **Duplikasi Layer Google Satellite**:
   - Ditemukan dua layer Google Satelit identik di grup basemap QGIS. Telah dihapus satu instance sehingga rendering peta menjadi lebih ringan dan tidak redundan.
2. **Ketiadaan DEM Copernicus dan Template Digitasi di QGIS**:
   - Berkas DEM Copernicus 30m dan 4 layer template digitasi sebelumnya berada di folder tanpa dimuat di QGIS. Seluruhnya telah dimasukkan ke dalam grup layer masing-masing dengan simbologi informatif.
3. **Orphan Layer Hasil Pengolahan Antara**:
   - Ditemukan beberapa layer duplikat nama pada proses sebelumnya (misal layer indikator lama). Telah dibersihkan dan disinkronisasikan menjadi 26 layer definitif.
4. **KeyError 'nama_desa' pada Skrip Kartografi**:
   - Skrip layout kartografi sebelumnya mengalami galat pemanggilan kolom `nama_desa`. Telah dikoreksi merujuk ke atribut standar `adm4_name`.
5. **Kerusakan Berkas Citra Oktober 2026**:
   - Terjadi kegagalan unduhan COG pada citra 2026-10 yang menghasilkan 0 piksel valid. Berkas telah diisolasi ke folder `data/karantina/` dan dikeluarkan dari analisis deret waktu.

---

## 7. Pekerjaan yang Belum Selesai (Batas Lingkup Fase 2)

1. **Validasi Titik Lapangan In-Situ (*Ground Truthing*)**:
   - Seluruh layer survei primer (`pembibitan_basecamp_kth`, `titik_penanaman`, `titik_abrasi`, `titik_validasi`) saat ini masih kosong (0 objek) karena memerlukan kegiatan pengukuran GPS aktual di lapangan.
2. **Koreksi Pasang Surut Garis Pantai Berbasis Data Stasiun Lokal**:
   - Garis pantai satelit saat ini diekstrak dari komposit median musim kemarau bebas awan dan belum direduksi menggunakan kurva pasang surut riil perairan timur Lampung.
3. **Validasi Bobot AHP Bersama Pemangku Kepentingan**:
   - Bobot AHP yang dihitung saat ini merupakan skenario akademik terkalibrasi literatur, dan memerlukan lokakarya/FGD (*Focus Group Discussion*) bersama pihak KPHL Gunung Balak, BPDAS, dan pengurus KTH untuk penetapan bobot kebijakan final.

---

## 8. Kebutuhan Data Tambahan untuk Tahap Selanjutnya

1. **Data Koordinat Titik Persemaian & Basecamp KTH**:
   - Koordinat GPS akurat posko pembibitan KTH di Desa Labuhan Ratu dan Purworejo.
2. **Data Batas Izin Perhutanan Sosial**:
   - Peta batas definitif SK Izin Pemanfaatan Hutan Perhutanan Sosial (IPHPS) atau Kulin KK di Register 15.
3. **Citra Satelit Reproses Bebas Awan Oktober 2026 (Opsional)**:
   - Pengunduhan ulang scene MGRS 48MWU/48MWV untuk menambal data Oktober yang dikarantina jika diperlukan kelengkapan 8 bulan penuh.
"""
