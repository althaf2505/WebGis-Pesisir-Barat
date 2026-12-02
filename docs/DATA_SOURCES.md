# KATALOG DAN VERIFIKASI SUMBER DATA PENELITIAN
**SIG Mangrove Pasir Sakti: Sistem Informasi Geografis Pemantauan Kesehatan Mangrove dan Prioritas Lokasi Tanam KTH**
*Lokasi: Kecamatan Pasir Sakti, Kabupaten Lampung Timur, Provinsi Lampung*  
*Pembaruan Terakhir: 30 November 2026*

---

## 1. Sumber Data Spasial Resmi & Terbuka

Berikut adalah seluruh sumber data geospasial yang telah diunduh, diverifikasi, dan digunakan dalam proyek ini:

### A. Batas Administrasi Resmi Indonesia (COD-AB)
- **Instansi Penyedia**: Badan Informasi Geospasial (BIG) dan Badan Pusat Statistik (BPS) via OCHA HDX (Humanitarian Data Exchange).
- **ID Dataset**: `cod-ab-idn` (Batas Administrasi Indonesia ADM1 – ADM4).
- **URL Unduhan**: https://data.humdata.org/dataset/cod-ab-idn
- **Tahun Produk**: 2020–2025.
- **Lisensi**: Creative Commons Attribution for Intergovernmental Organisations (CC BY-IGO).
- **Sistem Koordinat Asli**: EPSG:4326 (WGS 84), ditransformasikan ke EPSG:32748 (UTM Zone 48S).
- **Akurasi / Resolusi**: Tingkat Desa/Kelurahan (Level 4) dan Kecamatan (Level 3).
- **Penggunaan Proyek**: Batas Kecamatan Pasir Sakti, 8 Desa Unit Analisis, 5 Kecamatan Berbatasan (AOI), dan Inset Kabupaten Lampung Timur dalam Provinsi Lampung.
- **Status Validasi**: **TERVERIFIKASI PENUH** (Checksum SHA-256 tercatat).

### B. Jaringan Infrastruktur dan Hidrologi (OpenStreetMap)
- **Instansi Penyedia**: Komunitas OpenStreetMap via Geofabrik GmbH.
- **ID Dataset**: `sumatra-latest.osm.pbf` (Sumatra Extract).
- **URL Unduhan**: https://download.geofabrik.de/asia/indonesia/sumatra.html
- **Tanggal Ekstraksi**: 26 November 2026.
- **Lisensi**: Open Database License (ODbL 1.0).
- **Sistem Koordinat Asli**: EPSG:4326, ditransformasikan ke EPSG:32748.
- **Resolusi**: Data vektor topologi jalan, alur sungai, dan garis pantai.
- **Penggunaan Proyek**:
  * Jaringan Jalan (`osm_jalan.gpkg`): 3,388 segmen jalan untuk analisis keterjangkauan transportasi.
  * Alur Sungai & Muara (`osm_sungai.gpkg`): 53 alur sungai termasuk muara Way Sekampung.
  * Garis Pantai (`osm_garis_pantai.gpkg`): Garis batas pantai referensi kartografi.
  * Permukiman (`osm_permukiman.gpkg`): 29,151 poligon footprint permukiman penduduk.
- **Status Validasi**: **TERVERIFIKASI PENUH**.

### C. Masker Sebaran Mangrove Global (ESA WorldCover 2021)
- **Instansi Penyedia**: European Space Agency (ESA) & Konsorsium VITO Remote Sensing / Terrascope.
- **ID Produk**: `ESA_WorldCover_10m_2021_v200_S06E105_Map.tif` (Versi 2.0).
- **URL Unduhan**: https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S06E105_Map.tif
- **Tahun Produk**: 2021.
- **Lisensi**: Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Resolusi Spasial**: 10 meter (piksel Sentinel-1 C-SAR dan Sentinel-2 MSI).
- **Kelas Digunakan**: Nilai piksel 95 (*Mangroves*).
- **Luas Terdeteksi di Pasir Sakti**: **111.82 hektar** (Desa Labuhan Ratu 53.90 ha, Purworejo 30.67 ha, Mulyo Sari 27.26 ha).
- **Penggunaan Proyek**: Masker dasar analisis kerapatan dan kesehatan tajuk vegetasi bulanan.
- **Status Validasi**: **TERVERIFIKASI PENUH**.

### D. Pembanding Sebaran Mangrove (Global Mangrove Watch v3.0)
- **Instansi Penyedia**: Global Mangrove Watch Consortium (Aberystwyth University, soloEO, Wetlands International, JAXA).
- **ID Produk**: `GMW_S05E105_2020_v3.tif` (Zenodo Record 6894273).
- **URL Unduhan**: https://zenodo.org/records/6894273
- **Tahun Produk**: 2020.
- **Lisensi**: Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Resolusi Spasial**: 25 meter (ALOS PALSAR & Landsat).
- **Luas Terdeteksi di Pasir Sakti**: **225.85 hektar** (Labuhan Ratu 81.23 ha, Mulyo Sari 71.41 ha, Purworejo 63.35 ha, Pasir Sakti 9.86 ha).
- **Penggunaan Proyek**: Layer pembanding multi-sensor dan validasi silang estimasi luasan mangrove.
- **Status Validasi**: **TERVERIFIKASI PENUH**.

### E. Digital Elevation Model (Copernicus DEM GLO-30)
- **Instansi Penyedia**: European Space Agency (ESA) / Airbus via AWS Open Data Registry.
- **ID Produk**: `Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif`.
- **URL Unduhan**: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S06_00_E105_00_DEM/Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif
- **Resolusi Spasial**: 30 meter (1 arc-second).
- **Lisensi**: Copernicus Open Access Policy.
- **Karakteristik Elevasi**: Ketinggian pesisir Pasir Sakti berkisar -0.28 m hingga +5.5 m di zona pasang surut.
- **Penggunaan Proyek**: Kriteria zona pasang surut dan elevasi tanah untuk pembobotan DSS/AHP lokasi tanam.
- **Status Validasi**: **TERVERIFIKASI PENUH**.

### F. Citra Satelit Multitemporal Sentinel-2 L2A (STAC)
- **Penyedia**: ESA Copernicus via Element 84 Earth Search STAC API (AWS).
- **Koleksi**: `sentinel-2-l2a` (Surface Reflectance, Bottom-Of-Atmosphere / BOA).
- **Tile MGRS**: `48MWU` dan `48MWV`.
- **Periode Tersedia**: Maret 2026 s.d. September 2026 (7 komposit bulanan bebas awan via SCL mask).
- **Resolusi**: 10 meter (Band 4 Red dan Band 8 NIR untuk indeks NDVI; Band 3 Green dan Band 11 SWIR untuk MNDWI).
- **Penggunaan Proyek**: Analisis NDVI bulanan, pemantauan tren kerapatan kanopi, dan delineasi garis pantai.
- **Status Validasi**: **TERVERIFIKASI PENUH** (Maret–September); Oktober 2026 **GAGAL UNDUH / BELUM TERSEDIA**.

---

## 2. Rujukan Penelitian Ilmiah dan Studi Lapangan

Berikut adalah publikasi ilmiah yang menjadi dasar teori, parameter pembanding, dan acuan metodologi penelitian di Kecamatan Pasir Sakti:

### A. Angelina et al. (2025)
- **Judul**: *Analisis Perubahan Garis Pantai Pasca Restorasi Mangrove di Kawasan Pesisir Pasir Sakti, Lampung Timur (Analysis of Coastline Changes after Mangrove Restoration in The Pasir Sakti Coastal Area, East Lampung)*.
- **Jurnal**: Jurnal Hidrografi Indonesia, Pushidrosal TNI AL.
- **URL**: https://jurnalhidrografiindonesia.pushidrosal.id/index.php/jhi/article/view/140
- **Fokus & Temuan Kunci**:
  * Menggunakan citra Landsat 2003–2022 dan metode *Digital Shoreline Analysis System* (DSAS) dengan parameter *Net Shoreline Movement* (NSM) dan *End Point Rate* (EPR).
  * Menemukan bahwa sebelum restorasi (2003–2004), garis pantai Pasir Sakti mengalami abrasi berat dengan rata-rata kemunduran pantai NSM −65.13 m dan luas mangrove hanya tersisa 27.45 ha pada 2004.
  * Pasca program restorasi (2015–2022), proses akresi (penambahan daratan) mendominasi dengan rata-rata NSM +496.68 m, dan luasan mangrove pesisir meningkat drastis menjadi 1,510.02 ha pada 2022.
  * Memberikan bukti korelasi Spearman yang positif signifikan antara keberadaan mangrove dan perlindungan pantai dari abrasi.

### B. Safe'i et al. (2020 / 2021)
- **Judul**: *Biodiversity and Site Quality as Indicators of Mangrove Forest Health Pasir Sakti, Indonesia*.
- **Jurnal**: Annals of the Romanian Society for Cell Biology (R.S.C.B.), Vol. 25, Issue 2, pp. 4400–4410.
- **URL / Dokumen**: https://repository.lppm.unila.ac.id/29842/ (Tersimpan lokal: `docs/safei_2020.pdf`).
- **Fokus & Temuan Kunci**:
  * Menggunakan metode standar *Forest Health Monitoring* (FHM) dari USDA Forest Service / Kementerian Kehutanan pada 6 klaster plot di kawasan Hutan Mangrove Pasir Sakti (KPHL Gunung Balak Resort Muara Sekampung / Register 15) seluas 296 ha.
  * Parameter: Keanekaragaman fauna avifauna (9 spesies burung pesisir) & epifauna (5 spesies makrobentos seperti *Sesarma spp.* dan *Telescopium telescopium*) dengan bobot 0.10, serta Kualitas Tapak berdasarkan Kapasitas Tukar Kation (KTK/CEC) tanah sedimen pantai dengan bobot 0.90.
  * Menghasilkan Nilai Kondisi Kesehatan Mangrove (NKHm): **50% Sehat (Good)**, **17% Waspada (Moderate)**, dan **33% Kritis/Buruk (Bad/Ugly)**.

### C. Kusuma et al. (2022)
- **Judul**: *Estimasi Serapan Karbon Pada Vegetasi Mangrove Register 15, Kecamatan Pasir Sakti, Kabupaten Lampung Timur, Provinsi Lampung*.
- **Jurnal**: Journal of Marine Research (JMR), Universitas Diponegoro, Vol. 11, No. 4, pp. 35605.
- **DOI**: https://doi.org/10.14710/jmr.v11i4.35605
- **Fokus & Temuan Kunci**:
  * Mengkaji potensi biomassa dan serapan karbon tegakan mangrove (*Rhizophora apiculata*, *Rhizophora mucronata*, dan *Avicennia marina*) pada kawasan lindung Register 15 Pasir Sakti.
  * Menjadi rujukan perhitungan potensi cadangan karbon (*blue carbon*) untuk melengkapi profil ekologis WebGIS.

### D. Okta Mulya Sari (2023)
- **Judul**: *Kerapatan Tajuk dan Kesehatan Mangrove di Kecamatan Pasir Sakti Kabupaten Lampung Timur*.
- **Institusi**: Jurusan Kehutanan, Fakultas Pertanian, Universitas Lampung.
- **Rujukan**: https://digilib.unila.ac.id/80423/ & https://doi.org/10.23960/datum.v5i1.6818 (Jurnal Datum).
- **Fokus & Temuan Kunci**:
  * Mengkaji hubungan antara indeks vegetasi NDVI dari citra satelit dan kerapatan tajuk riil di lapangan (*canopy density*) menggunakan *hemispherical photography* / densiometer.
  * Memberikan justifikasi rentang batas ambang NDVI: Sehat (>0.55), Sedang/Waspada (0.35–0.55), dan Kritis/Rusak (<0.35).

### E. Dea Annisa Salsabila (2024)
- **Judul**: *Kondisi Ekosistem Mangrove di Kawasan Pesisir Desa Labuhan Ratu dan Desa Purworejo, Kecamatan Pasir Sakti*.
- **Institusi**: Program Studi Rekayasa / Perencanaan Wilayah, Institut Teknologi Sumatera (ITERA).
- **Rujukan**: https://repo.itera.ac.id/depan/submission/SB2409260008.
- **Fokus & Temuan Kunci**:
  * Menyoroti peran aktif Kelompok Tani Hutan (KTH) lokal di Desa Labuhan Ratu dan Desa Purworejo dalam kegiatan pembibitan dan penanaman kembali kawasan pesisir yang terdegradasi.
  * Mengidentifikasi ancaman abrasi pesisir dan alih fungsi lahan menjadi tambak udang intensif.

---

## 3. Status Keterisian Data Primer & Lapangan

| Layer / Komponen Data | Status Keterisian | Sumber Target | Rencana Tindak Lanjut |
|---|---|---|---|
| **Titik Basecamp / Pembibitan KTH** | **BELUM TERSEDIA** (0 titik) | Data Dinas Kehutanan / KPHL Gunung Balak / Wawancara Pengurus KTH | Menyiapkan template koordinat di `template_digitasi.gpkg` dengan skenario hipotetis berbasis lokasi desa pelaksana (Labuhan Ratu & Purworejo) yang diberi tanda jelas `[SKENARIO LITERATUR - MEMERLUKAN VERIFIKASI LAPANGAN]`. |
| **Titik Penanaman Bibit Mangrove** | **BELUM TERSEDIA** (0 titik) | Laporan Kegiatan Rehabilitasi KTH | Menyiapkan form digitasi historis penanaman. |
| **Titik Abrasi Pantai Riil** | **BELUM TERSEDIA** (0 titik) | Titik survei lapangan / Foto dokumentasi | Diestimasi dari laju kemunduran garis pantai satelit multitemporal (EPR negatif). |
| **Poligon Kawasan Rehabilitasi** | **BELUM TERSEDIA** (0 poligon) | Peta Rencana Rehabilitasi BPDAS / KTH | Diturunkan dari hasil analisis DSS AHP prioritas tinggi. |
| **Titik Validasi Akurasi (Ground Truth)** | **BELUM TERSEDIA** (0 titik) | Survei lapang kanopi densiometer | Disediakan form standar uji akurasi matriks konfusi (Confusion Matrix). |
