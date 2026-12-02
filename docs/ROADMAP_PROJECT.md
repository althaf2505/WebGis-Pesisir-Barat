# ROADMAP PENGEMBANGAN SIG & WEBGIS MANGROVE PASIR SAKTI
**SIG Mangrove Pasir Sakti: Sistem Informasi Geografis Pemantauan Kesehatan Mangrove dan Prioritas Lokasi Tanam KTH**
*Target Output: Sistem Informasi Geografis Berstandar Ilmiah & Platform WebGIS Interaktif (Gaya SI-PPEM)*  
*Tanggal Penyusunan: 30 November 2026*  
*Versi Dokumen: 1.0 — Pasca-Audit Fase 1*

---

## Gambaran Umum Arsitektur dan Tahapan Kerja

```mermaid
flowchart TD
    subgraph FASE_1["FASE 1: Audit Data & QGIS (SELESAI)"]
        F1_1[Audit Layer & CRS 32748]
        F1_2[Verifikasi Sumber & Cheksum]
        F1_3[Dokumentasi Audit & Data Source]
    end

    subgraph FASE_2["FASE 2: Validasi & Persiapan Data (BERIKUTNYA)"]
        F2_1[Perbaikan Layer QGIS & Bersihkan Duplikat]
        F2_2[Ekstraksi Tutupan Lahan Multikelas ESA]
        F2_3[Pengadaan Skenario KTH Terverifikasi Literatur]
        F2_4[Ekstraksi Garis Pantai Multitemporal]
    end

    subgraph FASE_3["FASE 3: Pematangan Analisis Spasial"]
        F3_1[P1: Peta Lokasi & Referensi Wilayah]
        F3_2[P2: Peta Tematik Tutupan Lahan]
        F3_3[P3: Analisis NDVI & Kesehatan Bulanan]
        F3_4[P4: Analisis Perubahan Garis Pantai DSAS]
        F3_5[P5: Analisis DSS AHP Prioritas Rehabilitasi]
        F3_6[P6: Statistik Agregasi per Desa]
    end

    subgraph FASE_4["FASE 4: Pengembangan WebGIS Interaktif"]
        F4_1[Frontend Modern Style SI-PPEM]
        F4_2[Engine Peta Leaflet.js & Layer Control]
        F4_3[Dashboard Analisis & Chart.js Visuals]
        F4_4[Modul DSS Interaktif Skenario Bobot]
    end

    subgraph FASE_5["FASE 5 & 6: Pengujian, Validasi, & Finalisasi"]
        F5_1[Uji Topologi, Performa, & Responsif]
        F5_2[Kompilasi Buku Panduan & Presentasi Akademik]
    end

    FASE_1 --> FASE_2
    FASE_2 --> FASE_3
    FASE_3 --> FASE_4
    FASE_4 --> FASE_5
```

---

## Rincian Milestone Tahapan Pengembangan

### FASE 1 — AUDIT & INVENTARISASI WORKSPACE (STATUS: SELESAI / PENDING APPROVAL)
- [x] Pemeriksaan struktur direktori, file `.qgz`, GeoPackage, dan raster GeoTIFF.
- [x] Verifikasi asal usul data (BIG, OSM, ESA WorldCover, GMW, Copernicus DEM, Sentinel-2).
- [x] Verifikasi dan telaah pustaka ilmiah lokal (Angelina et al. 2025, Safe'i et al. 2020, Kusuma et al. 2022, Okta Mulya Sari 2023, Dea Annisa 2024).
- [x] Penyusunan laporan `GIS_DATA_AUDIT.md`.
- [x] Penyusunan katalog `DATA_SOURCES.md`.
- [x] Penyusunan rencana induk `ROADMAP_PROJECT.md`.
- [ ] **Persetujuan Pengguna (User Approval Gate)** untuk melanjutkan ke Fase 2.

---

### FASE 2 — PERBAIKAN DAN VALIDASI DATA SPASIAL (TAHAP BERIKUTNYA)
**Tujuan**: Menyempurnakan dataset mentah dan menghasilkan layer antara yang bersih, valid, dan lengkap sebelum analisis spasial lanjutan.

1. **Perbaikan & Sinkronisasi Project QGIS**:
   - Menghapus duplikasi layer `GOOGLE SATELIT` di `mangrove_pasir_sakti.qgz`.
   - Memasukkan layer `dem_copernicus_30m.tif` ke grup `03_Mangrove_&_Elevasi` dengan simbologi kontur/elevasi elevasi pesisir yang informatif.
   - Memasukkan seluruh layer template digitasi (`titik_penanaman`, `titik_abrasi`, `area_rehabilitasi`, `titik_validasi`) ke grup `04_Data_Primer_Digitasi` dengan status eksplisit `BELUM DIDIGITASI`.
2. **Ekstraksi Tutupan Lahan Multikelas**:
   - Memproses file master `ESA_WorldCover_10m_2021_v200_S06E105_Map.tif` untuk memotong seluruh kelas tutupan di AOI (Mangrove kelas 95, Air/Tambak kelas 80, Lahan Terbuka kelas 60, Bangunan kelas 50, Lahan Pertanian kelas 40, Vegetasi Alami kelas 10/20/30/90).
   - Menghasilkan layer vektor `tutupan_lahan_aoi.gpkg` untuk peta P2.
3. **Penyusunan Profil Data KTH (Konteks Lapangan)**:
   - Berdasarkan studi Dea Annisa (2024), Kusuma (2022), dan Safe'i (2020), KTH aktif berlokasi di **Desa Labuhan Ratu** dan **Desa Purworejo** mengelola kawasan Register 15.
   - Menyiapkan titik representatif posko pembibitan KTH di Desa Labuhan Ratu dan Purworejo dengan atribut lengkap dan penanda transparan `[SUMBER LITERATUR - PERLU VERIFIKASI LAPANGAN]`.
4. **Ekstraksi Garis Pantai Multitemporal & Garis Pantai Satelit**:
   - Menghitung garis pantai berbasis indeks air MNDWI dari citra satelit musim kering (koreksi ambang Otsu/0.0) untuk mengevaluasi dinamika abrasi dan akresi.

---

### FASE 3 — PEMATANGAN ANALISIS SPASIAL & PRODUKSI PETA TEMATIK
**Tujuan**: Mengeksekusi kalkulasi geospasial yang dapat dipertanggungjawabkan secara akademik dan menghasilkan luaran kartografi standar (P1–P6).

1. **P1: Peta Lokasi dan Referensi Wilayah Kajian**:
   - Memperbarui layout peta P1 resolusi 300 dpi (A4 Landscape) dengan inset Lampung, batas desa, jaringan jalan, sungai muara, dan lokasi pesisir fokus.
2. **P2: Peta Tematik Tutupan Lahan (Kualitatif)**:
   - Klasifikasi visual poligon tutupan lahan multikelas (Mangrove, Tambak, Permukiman, Lahan Pertanian, Perairan Laut).
   - Menghitung neraca luas tutupan lahan di Kecamatan Pasir Sakti.
3. **P3: Analisis Dinamika Garis Pantai (EPR / NSM)**:
   - Membuat transek tegak lurus pantai (interval 100 m, panjang 1,200 m).
   - Menghitung laju perubahan garis pantai (End Point Rate / EPR m/tahun) sesuai rujukan metode DSAS Angelina et al. (2025).
   - Mengelompokkan zona abrasi (EPR < -1 m/thn), stabil (-1 s.d. +1 m/thn), dan akresi (> +1 m/thn).
4. **P4: Analisis Kerapatan Tajuk & Kesehatan Mangrove Bulanan**:
   - Menganalisis raster NDVI Sentinel-2 komposit bulanan (Maret s.d. September 2026).
   - Menerapkan ambang batas berbasis literatur Okta Mulya Sari (2023) dan Safe'i et al. (2020):
     * **Sehat**: NDVI ≥ 0.55
     * **Waspada**: 0.35 ≤ NDVI < 0.55
     * **Kritis**: NDVI < 0.35 atau tren penurunan > 5%
   - Menghitung indikator kesehatan bulanan per desa (`pct_mangrove_sehat`, `luas_kritis_ha`).
5. **P5: Analisis Decision Support System (DSS / AHP) Prioritas Lokasi Rehabilitasi**:
   - Menghitung skor kesesuaian lahan untuk rehabilitasi menggunakan metode *Multi-Criteria Evaluation* (MCE) / *Analytical Hierarchy Process* (AHP) Saaty:
     * **Kriteria 1**: Tingkat Kerentanan / Kondisi Kesehatan Mangrove (bobot 25%)
     * **Kriteria 2**: Ancaman Laju Abrasi Garis Pantai EPR (bobot 25%)
     * **Kriteria 3**: Kedekatan dengan Garis Pantai Terabrasi (bobot 15%)
     * **Kriteria 4**: Kedekatan dengan Muara Sungai Way Sekampung (bobot 15%)
     * **Kriteria 5**: Zonasi Elevasi Pasang Surut / DEM Copernicus (bobot 10%)
     * **Kriteria 6**: Aksesibilitas Jaringan Jalan & Jarak Posko KTH (bobot 10%)
   - Uji Rasio Konsistensi (Consistency Ratio / CR < 0.10).
   - Zonasi grid 100m menjadi: Prioritas Tinggi, Sedang, dan Rendah.
   - Estimasi kebutuhan bibit (*Rhizophora sp.* jarak tanam 1.5 m x 1.5 m = ~4,444 bibit/ha).
6. **P6: Peta Agregasi & Statistik Tingkat Desa**:
   - Peta koroplet persentase kesehatan mangrove per desa.
   - Peta simbol proporsional luas mangrove kritis per desa.

---

### FASE 4 — PENGEMBANGAN WEBSITE WEBGIS INTERAKTIF
**Tujuan**: Membangun antarmuka web modern, interaktif, responsif, dan berbasis data ilmiah nyata, mengadopsi standar visual SI-PPEM.

1. **Desain Visual & Layout (Style SI-PPEM)**:
   - Nuansa warna: Putih bersih, hijau toska pesisir (`#00a884`, `#0d5c46`), dan abu-abu netral tipis.
   - Latar belakang berpola geometris heksagonal transparan halus.
   - Navbar horizontal modern dengan navigasi multi-halaman/multi-tab.
   - Kartu metrik ringkasan (KPI Cards) dengan progress bar dan tipografi tajam.
2. **Struktur Halaman WebGIS**:
   - **A. Dashboard Beranda**:
     * Ringkasan angka riil (Luas Pasir Sakti 12,213.9 ha, Luas Mangrove ESA 111.82 ha vs GMW 225.85 ha, 8 Desa, 3 Desa Pesisir).
     * Grafik komposisi tutupan lahan & perbandingan multi-sensor.
     * Grafik dinamika bulanan kesehatan mangrove (Chart.js).
     * Peta interaktif ringkas (mini-map) dengan toggle layer cepat.
     * Highlight temuan penting & status validasi data.
   - **B. Halaman Peta Interaktif (Full WebGIS)**:
     * Engine Leaflet.js dengan kontrol layer komprehensif (Tree Layer Control).
     * Basemap switcher: OpenStreetMap, Esri World Imagery, Positron Light.
     * Fitur identifikasi poligon/titik dengan popup atribut informatif.
     * Pencarian lokasi desa, pengukuran jarak & luas (*measuring tool*), serta *fullscreen control*.
     * Filter interaktif berdasarkan nama desa dan kategori prioritas.
     * Kontrol slider transparansi (*opacity*) untuk membandingkan citra satelit dan poligon mangrove.
   - **C. Halaman Analisis & Metodologi**:
     * Tab 1: Analisis Tutupan Lahan & Neraca Spasial.
     * Tab 2: Analisis Dinamika Bulanan NDVI & Kesehatan Tajuk.
     * Tab 3: Analisis Perubahan Garis Pantai & Abrasi/Akresi (DSAS).
     * Tab 4: Modul Interaktif Decision Support System (DSS / AHP) — pengguna dapat mengatur skenario bobot kriteria secara dinamis dan melihat respon skor pada peta.
   - **D. Halaman Basis Data & Metadata**:
     * Tabel katalog seluruh dataset dengan ID, penyedia, tahun, resolusi, lisensi, dan status verifikasi.
     * Fitur unduh berkas GeoJSON dan tabel statistik CSV.
   - **E. Halaman Publikasi & Rujukan Ilmiah**:
     * Rangkuman 5 penelitian rujukan (Angelina et al., Safe'i et al., Kusuma et al., Okta Mulya Sari, Dea Annisa Salsabila).
     * Integrasi dokumentasi metodologi FHM dan DSAS.
3. **Arsitektur Teknis WebGIS**:
   - Format data spasial: GeoJSON terkompresi dan dioptimalkan di folder `webgis/data/`.
   - Tanpa dependensi server berat (dapat dijalankan langsung melalui web server statis / GitHub Pages / local HTTP server).
   - Framework frontend: HTML5, CSS3 kustom (desain sistem SI-PPEM), Vanilla JavaScript (ES6+), Leaflet 1.9+, Chart.js 4+.

---

### FASE 5 — TESTING DAN VERIFIKASI KUALITAS
1. **Pengujian Integritas Spasial**:
   - Memastikan tidak ada kesalahan pembacaan GeoJSON, koordinat terbalik (Lat/Lng swap), atau proyeksi meleset.
2. **Pengujian Responsif & Kompatibilitas**:
   - Uji tampilan pada resolusi Desktop (1920x1080), Laptop (1366x768), Tablet (768px), dan Smartphone (375px–414px).
3. **Pengujian Konsistensi Numerik**:
   - Memverifikasi seluruh angka pada kartu metrik, tabel, dan grafik identik 100% dengan hasil kalkulasi geospasial di QGIS/Python.

---

### FASE 6 — FINALISASI DAN DOKUMENTASI AKADEMIK
1. **Dokumentasi Lengkap**:
   - Penyusunan `docs/METHODOLOGY.md` dan `docs/USER_MANUAL.md`.
2. **Paket Demonstrasi**:
   - Skrip runner otomatis untuk menyajikan WebGIS secara lokal.
   - Ringkasan eksekutif untuk keperluan presentasi akademik / ujian proyek SIG.
