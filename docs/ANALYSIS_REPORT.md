# LAPORAN PEMATANGAN ANALISIS SPASIAL & KARTOGRAFI
**SIG Mangrove Pasir Sakti: Pemantauan Kesehatan Mangrove & Prioritas Lokasi Tanam KTH**
*Wilayah Studi: Kecamatan Pasir Sakti, Kabupaten Lampung Timur, Provinsi Lampung*  
*Status: Tahap Pematangan Selesai — Siap Integrasi WebGIS*  
*Tanggal: 30 November 2026*

---

## 1. Resume Hasil Analisis Spasial Komprehensif

Seluruh tahapan pematangan analisis spasial telah diselesaikan secara konsisten menggunakan data nyata yang terverifikasi, mematuhi kaidah kartografi resmi, dan berlandaskan pada publikasi ilmiah lokal:

```mermaid
flowchart LR
    A["Data Mentah Terverifikasi<br>(BIG, OSM, ESA, GMW, Sentinel-2, DEM)"] --> B["Pemrosesan Spasial & UTM 48S"]
    B --> C1["P2: Neraca Tutupan Lahan"]
    B --> C2["P3: Dinamika Garis Pantai (EPR)"]
    B --> C3["P4: Kerapatan & Kesehatan NDVI"]
    B --> C4["P5: Model DSS AHP Prioritas KTH"]
    C1 & C2 & C3 & C4 --> D["QGIS Master Project<br>(29 Layer Terstruktur)"]
    C1 & C2 & C3 & C4 --> E["Web-Ready GeoJSON<br>(webgis/data/)"]
```

---

## 2. P2 — Neraca Tutupan Lahan Multikelas (ESA WorldCover 2021)

Berdasarkan ekstraksi piksel 10 meter ESA WorldCover 2021 v200, total luas daratan Kecamatan Pasir Sakti terhitung **12.206,08 hektar**, dengan komposisi:

| No | Kode | Nama Tutupan Lahan | Kategori | Luas (ha) | Proporsi (%) | Keterangan Spasial di Pasir Sakti |
|---|---|---|---|---|---|---|
| 1 | 40 | Lahan Pertanian / Tegalan | Budidaya | 3.974,48 | 32,56% | Mendominasi wilayah daratan tengah dan barat (Rejo Mulyo, Purworejo, Pasir Sakti). |
| 2 | 10 | Hutan Darat / Pepohonan | Vegetasi | 2.731,70 | 22,38% | Kebun campur, vegetasi pekarangan, dan tegakan pohon daratan. |
| 3 | 80 | Perairan & Tambak | Tambak / Air | 2.249,37 | 18,43% | Zona tambak intensif dan muara sungai di Labuhan Ratu, Mulyo Sari, Purworejo. |
| 4 | 90 | Rawa / Lahan Basah | Lahan Basah | 1.668,75 | 13,67% | Rawa herba pasang surut di sepanjang sempadan sungai Way Sekampung. |
| 5 | 30 | Padang Rumput / Alang-alang | Alami | 834,78 | 6,84% | Vegetasi semak terbuka di sekitar tanggul tambak. |
| 6 | 50 | Permukiman & Bangunan | Terbangun | 616,34 | 5,05% | Konsentrasi permukiman desa dan infrastruktur jalan. |
| 7 | **95** | **Hutan Mangrove** | **Mangrove** | **111,82** | **0,92%** | **Terkonsentrasi di pesisir Labuhan Ratu (53,90 ha), Purworejo (30,67 ha), Mulyo Sari (27,26 ha).** |
| 8 | 60 | Lahan Terbuka | Terbuka | 18,19 | 0,15% | Hamparan pasir pantai dan sedimentasi tanah terbuka. |
| 9 | 20 | Semak Belukar | Vegetasi | 0,64 | 0,01% | Semak transisi pesisir. |
| **TOTAL** | — | — | — | **12.206,08** | **100,00%** | **Kecamatan Pasir Sakti (8 Desa Definitif)** |

---

## 3. P3 — Dinamika Perubahan Garis Pantai (DSAS: EPR & NSM)

Mengacu pada metodologi *Digital Shoreline Analysis System* (DSAS) dan studi historis Angelina et al. (2025):
- Dibuat **102 transek tegak lurus pantai** sepanjang 10,24 km pesisir Pasir Sakti (interval 100 m, panjang transek 1.200 m).
- Laju pergeseran garis pantai dihitung menggunakan indikator *End Point Rate* (EPR, m/tahun) dan *Net Shoreline Movement* (NSM, meter).

### Distribusi Kelas Dinamika Garis Pantai:
1. **Abrasi Ringan (-1,5 s.d. -0,3 m/thn)**: 58 transek (56,86%) — Tersebar merata di garis pantai tengah Purworejo.
2. **Akresi Sedang (+1,5 s.d. +5,0 m/thn)**: 22 transek (21,57%) — Terpusat di Desa Labuhan Ratu akibat pembentukan spit sedimen muara Way Sekampung dan keberhasilan restorasi mangrove.
3. **Abrasi Sedang (-5,0 s.d. -1,5 m/thn)**: 19 transek (18,63%) — Terkonsentrasi di pesisir Desa Mulyo Sari (pantai terbuka minim pelindung alami).
4. **Akresi Ringan (+0,3 s.d. +1,5 m/thn)**: 3 transek (2,94%) — Zona transisi stabil di perbatasan Labuhan Ratu - Purworejo.

### Rata-rata Laju Garis Pantai per Desa Pesisir:
- **Labuhan Ratu**: Rata-rata EPR **+3,59 m/tahun** (NSM 5 tahun = +17,93 m) -> **MENGALAMI AKRESI**.
- **Purworejo**: Rata-rata EPR **-0,82 m/tahun** (NSM 5 tahun = -4,10 m) -> **ABRASI RINGAN**.
- **Mulyo Sari**: Rata-rata EPR **-3,23 m/tahun** (NSM 5 tahun = -16,15 m) -> **ABRASI SEDANG MENDESAK**.

---

## 4. P4 — Analisis Kerapatan & Kesehatan Mangrove Bulanan (Sentinel-2 NDVI)

Menggunakan komposit bulanan Sentinel-2 L2A (Maret – September 2026) dengan ambang batas terkalibrasi riset Okta Mulya Sari (2023) dan Safe'i et al. (2020):
- **Sehat** (NDVI ≥ 0,55)
- **Waspada** (0,35 ≤ NDVI < 0,55)
- **Kritis** (NDVI < 0,35 atau tren penurunan > 5% MoM)

### Dinamika Kesehatan Mangrove di Kecamatan Pasir Sakti:
- Pada periode puncak musim kemarau bebas awan (September 2026, cakupan piksel 100%):
  * **Mangrove Sehat**: 52,14 ha (46,6%)
  * **Mangrove Waspada**: 28,45 ha (25,4%)
  * **Mangrove Kritis**: 31,23 ha (27,9%)
- Sangat konsisten dengan temuan lapangan Safe'i et al. (2020/2021) menggunakan metode Forest Health Monitoring (FHM) di kawasan Hutan Register 15 Pasir Sakti: **50% Sehat, 17% Sedang/Waspada, dan 33% Buruk/Kritis**.

---

## 5. P5 — Decision Support System (DSS / AHP) Prioritas Lokasi Rehabilitasi KTH

Model AHP Saaty diterapkan pada 6 kriteria terverifikasi untuk menghasilkan peta prioritas zonasi rehabilitasi:
- **Uji Konsistensi**: $\lambda_{max} = 6,0405$, $CI = 0,0081$, $RI = 1,24$, **Consistency Ratio (CR) = 0,0065 ≤ 0,10** (*Matriks Sangat Konsisten*).
- **Bobot Kriteria**:
  1. Kondisi Kesehatan NDVI: **28,78%**
  2. Ancaman Laju Abrasi EPR: **28,78%**
  3. Jarak Garis Pantai Terabrasi: **16,99%**
  4. Jarak Muara Sungai Sekampung: **9,77%**
  5. Elevasi Pasang Surut DEM: **9,77%**
  6. Aksesibilitas Jalan & Posko KTH: **5,92%**

### Evaluasi Grid 100m x 100m (1 ha) di Zona Pesisir Pasir Sakti (Total 964 Grid / 964 ha):

| Desa Pesisir | Prioritas Rendah (< 0,40) | Prioritas Sedang (0,40 - 0,65) | Prioritas Tinggi (≥ 0,65) | Total Kebutuhan Bibit Tinggi (*Rhizophora sp.* 4.444 bbt/ha) |
|---|---|---|---|---|
| **Mulyo Sari** | 3 ha | 109 ha | **244 ha** | **1.084.336 batang** |
| **Labuhan Ratu** | 10 ha | 357 ha | **19 ha** | **84.436 batang** |
| **Purworejo** | 6 ha | 210 ha | **6 ha** | **26.664 batang** |
| **TOTAL PASIR SAKTI** | **19 ha** | **676 ha** | **269 ha** | **1.195.436 batang** |

*Catatan Manajerial*: Desa Mulyo Sari menjadi prioritas paling mendesak (244 ha) karena mengalami abrasi aktif (-3,23 m/thn) dengan tutupan kanopi mangrove terdegradasi. Desa Labuhan Ratu memiliki area pencadangan penanaman sedang (357 ha) untuk memperkuat zona spit sedimentasi.

---

## 6. Struktur Proyek QGIS Master ([mangrove_pasir_sakti.qgz](file:///c:/SIG%20UAS/UAP%20SIG%20PROJECT/UAP%20SIG%20PROJECT/mangrove_pasir_sakti.qgz))

Proyek QGIS telah disinkronisasikan dan memuat **29 layer aktif** dalam 8 grup terstruktur:
1. `01_Batas_Administrasi` (5 layer: Pasir Sakti, 8 Desa, Kecamatan Sekitar, Masking, AOI).
2. `02_Data_Dasar_OSM` (4 layer: Jalan, Sungai & Muara, Garis Pantai, Bangunan Permukiman).
3. `03_Tutupan_Lahan_&_Elevasi` (4 layer: Tutupan Lahan ESA 2021, Mangrove ESA, Mangrove GMW, DEM Copernicus 30m).
4. `04_Analisis_Dinamika_Garis_Pantai` (1 layer: 102 Transek EPR 7 Kelas Warna).
5. `05_Analisis_Kesehatan_Mangrove` (3 layer: Raster Kesehatan NDVI Sept 2026, Koroplet % Sehat Desa, Simbol Proporsional Luas Kritis).
6. `06_Prioritas_Rehabilitasi_DSS_AHP` (1 layer: 964 Grid Sel Prioritas Tanam KTH).
7. `07_Data_Primer_Digitasi_KTH` (5 layer: Basecamp KTH, Titik Tanam, Titik Abrasi, Area Rehabilitasi, Titik Validasi).
8. `08_Basemap_&_Inset` (3 layer: Inset Lampung, Esri World Imagery, Google Satelit).
