# DOKUMENTASI METODOLOGIS DECISION SUPPORT SYSTEM (DSS) AHP
**Penentuan Prioritas Lokasi Rehabilitasi Mangrove KTH Kecamatan Pasir Sakti**

## 1. Definisi 6 Kriteria Spasial dan Dasar Referensi

| Kode | Nama Kriteria | Definisi & Parameter Spasial | Dasar Teori / Rujukan Ilmiah | Skala Skor (0.0 – 1.0) |
|---|---|---|---|---|
| **K1** | **Kondisi Kesehatan Vegetasi** | Kondisi kehijauan kanopi tajuk dari Sentinel-2 NDVI bulanan terbaru. | Okta Mulya Sari (2023); Safe'i et al. (2020) | Kritis (NDVI < 0.35) = **1.0** (mendesak direhabilitasi); Waspada (0.35–0.55) = **0.6**; Sehat (≥ 0.55) = **0.2**; Non-mangrove pesisir = **0.8**. |
| **K2** | **Ancaman Abrasi Garis Pantai** | Laju kemunduran garis pantai tahunan (*End Point Rate* / EPR m/tahun). | Angelina et al. (2025) Jurnal Hidrografi Indonesia | Abrasi Sedang/Berat (EPR < -1.5 m/thn) = **1.0**; Abrasi Ringan (-1.5 s.d. -0.3 m/thn) = **0.75**; Stabil = **0.4**; Akresi = **0.2**. |
| **K3** | **Jarak ke Garis Pantai Terabrasi** | Jarak kedekatan fisik (buffer) dari garis pantai yang mengalami erosi. | Pedoman Teknis Rehabilitasi Mangrove KemenLHK | 0–100 m = **1.0** (zona penahan gelombang pertama); 100–250 m = **0.8**; 250–500 m = **0.5**; > 500 m = **0.2**. |
| **K4** | **Jarak ke Muara Sungai / Alur Air** | Kedekatan dengan aliran air tawar/muara Sungai Way Sekampung. | Kusuma et al. (2022); Dea Annisa (2024) | 0–200 m = **1.0** (sedimentasi & salinitas payau optimal untuk bibit *Rhizophora*); 200–500 m = **0.7**; 500–1000 m = **0.4**; > 1000 m = **0.2**. |
| **K5** | **Karakteristik Elevasi Topografi (DEM)** | Ketinggian permukaan tanah relatif terhadap model geoid dari Copernicus DEM GLO-30. | Pemetaan Ekologis Intertidal Pesisir | 0.0–1.5 m dpl = **1.0** (zona intertidal pasang surut tipikal); 1.5–2.5 m = **0.7**; 2.5–4.0 m = **0.4**; > 4.0 m atau < 0 m = **0.1**. |
| **K6** | **Aksesibilitas Jalan & Posko KTH** | Jarak keterjangkauan transportasi regu tanam dan pengangkutan bibit dari jalan OSM. | Kelayakan Operasional Kelompok Tani Hutan (KTH) | 0–250 m = **1.0**; 250–500 m = **0.75**; 500–1000 m = **0.45**; > 1000 m = **0.15**. |

> [!CAUTION]
> **BATASAN KRITIS PENGGUNAAN DEM TOPOGRAFI (K5)**:
> Model Elevasi Digital (Copernicus DEM 30m) adalah ketinggian orthometrik terhadap geoid EGM2008 dan **TIDAK DAPAT DIGUNAKAN SENDIRIAN UNTUK MENYIMPULKAN DINAMIKA PASANG SURUT**. Pasang surut adalah fenomena hidrodinamika osilasi laut harian. Oleh karena itu, kriteria DEM di sini diperlakukan murni sebagai proksi elevasi tapak daratan pantai, bukan pengganti model hidrodinamika laut.

---

## 2. Matriks Perbandingan Berpasangan Saaty (AHP) & Uji Konsistensi

Matriks perbandingan berpasangan Saaty ($6 \times 6$):

$$\begin{pmatrix}
1 & 1 & 2 & 3 & 3 & 4 \\
1 & 1 & 2 & 3 & 3 & 4 \\
0.5 & 0.5 & 1 & 2 & 2 & 3 \\
0.333 & 0.333 & 0.5 & 1 & 1 & 2 \\
0.333 & 0.333 & 0.5 & 1 & 1 & 2 \\
0.25 & 0.25 & 0.333 & 0.5 & 0.5 & 1
\end{pmatrix}$$

### Parameter Statistik AHP:
- **Principal Eigenvalue ($\lambda_<built-in function max>$)**: **6.0405**
- **Indeks Konsistensi ($CI = \frac{\lambda_<built-in function max> - n}{n - 1}$)**: **0.0081**
- **Random Index Saaty ($RI$ untuk $n=6$)**: **1.24**
- **Rasio Konsistensi ($CR = \frac{CI}{RI}$)**: **0.0065**
- **Evaluasi**: **$CR = 0.0065 \le 0.10$** -> **KONSISTENSI DITERIMA SECARA ILMIAH**.

### Bobot Prioritas Vektor Normalisasi (Baseline):
- $w_{K1}$ (Kondisi Kesehatan NDVI): **28.78%**
- $w_{K2}$ (Ancaman Abrasi EPR): **28.78%**
- $w_{K3}$ (Jarak Garis Pantai Terabrasi): **16.99%**
- $w_{K4}$ (Jarak Muara Sungai): **9.77%**
- $w_{K5}$ (Elevasi Topografi DEM): **9.77%**
- $w_{K6}$ (Aksesibilitas Jalan & KTH): **5.92%**

---

## 3. Hasil Pengujian Sensitivitas 4 Skenario Bobot

| Parameter Evaluasi | Skenario 1 (Baseline Berimbang) | Skenario 2 (Fokus Abrasi Pesisir) | Skenario 3 (Fokus Kanopi Kritis) | Skenario 4 (Fokus Akses KTH) |
|---|---|---|---|---|
| **Bobot Abrasi (EPR + Pantai)** | 45.77% | **65.0%** | 35.0% | 35.0% |
| **Bobot Kesehatan Kanopi** | 28.78% | 15.0% | **45.0%** | 25.0% |
| **Bobot Aksesibilitas Jalan** | 5.92% | 5.0% | 5.0% | **25.0%** |
| **Grid Prioritas Tinggi (ha)** | **269 ha** | **281 ha** | **238 ha** | **252 ha** |
| - *Desa Mulyo Sari (ha)* | 244 ha | 256 ha | 215 ha | 231 ha |
| - *Desa Labuhan Ratu (ha)* | 19 ha | 16 ha | 18 ha | 17 ha |
| - *Desa Purworejo (ha)* | 6 ha | 9 ha | 5 ha | 4 ha |
| **Grid Prioritas Sedang (ha)** | **676 ha** | **662 ha** | **705 ha** | **691 ha** |
| **Grid Prioritas Rendah (ha)** | **19 ha** | **21 ha** | **21 ha** | **21 ha** |
| **Kebutuhan Bibit Tinggi (batang)** | **1.195.436** | **1.248.764** | **1.057.672** | **1.119.888** |

### Kesimpulan Sensitivitas:
Hasil evaluasi spasial pada 964 grid sel menunjukkan bahwa **Desa Mulyo Sari secara konsisten mendominasi kelas Prioritas Tinggi (215 – 256 ha)** di seluruh 4 skenario. Hal ini membuktikan bahwa rekomendasi lokasi rehabilitasi di Mulyo Sari sangat kuat (*robust*) dan tidak sensitif terhadap variasi fluktuasi subjektivitas bobot AHP.
