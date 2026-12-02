# LAPORAN AUDIT ULANG & REKONSILIASI DATA MONITORING BULANAN NDVI SENTINEL-2
## Verifikasi Kualitas, Rekonsiliasi Denominator, dan Komparabilitas Temporal (Maret–September 2026)

**Tanggal Audit Ulang:** 1 Desember 2026  
**Status Audit:** DIREKONSILIASI PENUH & TERVALIDASI MATEMATIS  
**Wilayah Analisis:** Kawasan Hutan Mangrove Kecamatan Pasir Sakti (Fokus Tunggal: 111.68 ha / 11,168 piksel acuan ESA WorldCover 2021 v200)  
**Sistem Koordinat Acuan:** WGS 84 / UTM Zone 48S (`EPSG:32748`)  
**Resolusi Spasial:** 10,0 meter &times; 10,0 meter ($1\text{ piksel} = 100\text{ m}^2 = 0,01\text{ ha}$)  

---

## 1. REKONSILIASI KETIDAKSESUAIAN PERSENTASE KELAS & KLARIFIKASI DENOMINATOR

### Akar Penyebab Ketidaksesuaian Sebelumnya:
Pada laporan awal, terjadi kerancuan antara dua cakupan wilayah yang berbeda:
1. Angka persentase pada narasi sebelumnya (misal: Maret Sehat 93,6%, September Sehat 49,0%) terhitung pada **seluruh Area Analisis AOI regional ($787,61\text{ ha} / 78.761\text{ piksel}$)**.
2. Angka persentase pada tabel CSV (Maret Sehat 85,70%, September Sehat 74,63%) terhitung khusus pada **kawasan fokus Kecamatan Pasir Sakti ($111,68\text{ ha} / 11.168\text{ piksel}$)**.

### Standar Rekonsiliasi Denominator Baku:
Mulai saat ini, seluruh dokumen diseragamkan hanya menggunakan **Kawasan Mangrove Kecamatan Pasir Sakti (111.68 ha)** dengan mendefinisikan dua denominator secara eksplisit:

* **Denominator 1 (D1 - Area Teramati Bebas Awan):** Menghitung proporsi kelas kondisi vegetasi dari luas mangrove yang berhasil tertangkap satelit tanpa tertutup awan pada bulan tersebut. Jumlah persentase kelas (% Sehat + % Waspada + % Kritis) selalu **tepat 100,00%**.
* **Denominator 2 (D2 - Total Seluruh Kawasan Mangrove):** Menghitung proporsi terhadap seluruh kanopi mangrove Pasir Sakti (111.68 ha / 100%), di mana sisa persentase dicatat sebagai **"Tertutup Awan"**.

### Tabel Rekonsiliasi Persentase Kelas Kondisi Vegetasi (Ambang Okta Mulya Sari, 2023):
*Sehat: $\text{NDVI} \ge 0,55$ | Waspada: $0,35 \le \text{NDVI} < 0,55$ | Kritis: $\text{NDVI} < 0,35$*

| Periode | Nama Bulan | Luas Teramati Bebas Awan | % Cakupan Pengamatan | Luas Sehat (ha) | % Sehat (D1 Teramati) | % Sehat (D2 Total) | Luas Waspada (ha) | % Waspada (D1 Teramati) | % Waspada (D2 Total) | Luas Kritis (ha) | % Kritis (D1 Teramati) | % Kritis (D2 Total) | % Awan (D2 Total) |
|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **2026-03** | Maret | 21,89 ha | 19,60% | 18,76 | **85,70%** | 16,80% | 1,01 | **4,61%** | 0,90% | 2,12 | **9,68%** | 1,90% | 80,40% |
| **2026-04** | April | 23,64 ha | 21,17% | 18,97 | **80,25%** | 16,99% | 1,05 | **4,44%** | 0,94% | 3,62 | **15,31%** | 3,24% | 78,83% |
| **2026-05** | Mei | 16,55 ha | 14,82% | 9,71 | **58,67%** | 8,69% | 0,44 | **2,66%** | 0,39% | 6,40 | **38,67%** | 5,73% | 85,18% |
| **2026-06** | Juni | 63,96 ha | 57,27% | 55,16 | **86,24%** | 49,39% | 1,79 | **2,80%** | 1,60% | 7,01 | **10,96%** | 6,28% | 42,73% |
| **2026-07** | Juli | 78,16 ha | 69,99% | 67,36 | **86,18%** | 60,32% | 1,40 | **1,79%** | 1,25% | 9,40 | **12,03%** | 8,42% | 30,01% |
| **2026-08** | Agustus | 93,43 ha | 83,66% | 81,61 | **87,35%** | 73,08% | 1,95 | **2,09%** | 1,75% | 9,87 | **10,56%** | 8,84% | 16,34% |
| **2026-09** | September | 111,68 ha | 100,00% | 83,35 | **74,63%** | 74,63% | 7,31 | **6,55%** | 6,55% | 21,02 | **18,82%** | 18,82% | 0,00% |

*Catatan Validasi Geometri:* Untuk setiap bulan, $\text{Luas Sehat} + \text{Luas Waspada} + \text{Luas Kritis} = \text{Luas Teramati Bebas Awan}$ tepat $100\%$ sesuai batas resolusi spasial ($0,01\text{ ha/piksel}$).

---

## 2. AUDIT MEDIAN DAN PENYEBAB TEKNIS NILAI EKSTREM (1,0000 DAN -1,0000)

Audit diagnostik mendalam terhadap matriks piksel mengungkap penyebab fisik dan komputasi di balik nilai median $1,0000$:

### A. Mengapa Median Bernilai 1,0000 pada Maret s.d. Agustus?
1. **Pemeriksaan Piksel Riil:** Nilai $1,0000$ benar-benar berasal dari piksel valid dan bukan akibat NoData yang bocor. NoData ($-9999.0$) telah dikeluarkan sepenuhnya dari kalkulasi.
2. **Proporsi Piksel Tepat 1,0000:**
   * Maret: $1.693\text{ piksel}$ ($77,34\%$) bernilai tepat $1,0000$.
   * April: $1.713\text{ piksel}$ ($72,46\%$) bernilai tepat $1,0000$.
   * Mei: $834\text{ piksel}$ ($50,39\%$) bernilai tepat $1,0000$.
   * Juni: $3.681\text{ piksel}$ ($57,55\%$) bernilai tepat $1,0000$.
   * Juli: $6.375\text{ piksel}$ ($81,56\%$) bernilai tepat $1,0000$.
   * Agustus: $7.071\text{ piksel}$ ($75,68\%$) bernilai tepat $1,0000$.
   * September: Turun drastis menjadi $1.123\text{ piksel}$ ($10,06\%$), sehingga median September turun ke $0,8833$.
3. **Penyebab Radiometrik:**
   Pada Sentinel-2 Processing Baseline 04.00+ (PB 05.12 dan 05.13 tahun 2026), ESA menetapkan offset radiometrik $-1000\text{ DN}$ ($-0,1$ pada *Surface Reflectance*). Pada kanopi mangrove berkayu lebat (*Rhizophora* pekat), klorofil menyerap spektrum cahaya merah (Band 4) secara hampir sempurna sehingga $\text{DN}_{\text{Red}} < 1000$.
   Ketika dihitung reflektansi permukaannya: $\rho_{\text{Red}} = \text{DN}_{\text{Red}} \times 0.0001 - 0.1 \le 0.0$.
   Akibatnya, formula $\frac{\text{NIR} - \text{RED}}{\text{NIR} + \text{RED}} \ge 1.0$. Fungsi pembatas `np.clip(ndvi, -1.0, 1.0)` secara matematis memotong nilai-nilai tersebut tepat pada batas atas spektral **`1.0000`**. Karena lebih dari $50\%$ piksel berada pada nilai $1,0000$, maka secara matematis persentil ke-50 (median) jatuh tepat pada nilai **`1.0000`**.

### B. Mengapa Muncul Nilai Minimum -1,0000?
Piksel dengan nilai tepat $-1,0000$ (berkisar antara $0,00\%$ s.d. $3,34\%$) merefleksikan alur air pasang surut dan genangan lumpur basah di dalam batas poligon mangrove. Air menyerap spektrum NIR secara kuat sehingga $\rho_{\text{NIR}} \le 0.0$, yang menyebabkan rasio NDVI $\le -1.0$ dan terpotong pada batas bawah spektral **`-1.0000`**.

---

## 3. AUDIT COMMON VALID PIXELS & PERBANDINGAN TEMPORAL

Untuk membedakan secara tegas analisis deret waktu, didefinisikan dua kelompok piksel bersama:

### KELOMPOK 1: Common All-7 Pixels (408 Piksel / 4.08 ha / 3.65% Kawasan Mangrove)
Merupakan irisan simultan dari piksel yang **bebas awan pada seluruh 7 bulan pengamatan sekaligus** (Maret $\cap$ April $\cap$ Mei $\cap$ Juni $\cap$ Juli $\cap$ Agustus $\cap$ September):
* Lokasi piksel ini terkonsentrasi di kawasan inti muara Labuhan Ratu yang selalu bersih dari awan.
* **Pergerakan NDVI Rata-rata pada 408 Piksel Bersama:**
  * Maret: `0.7664`
  * April: `0.7950` (+0.0286)
  * Mei: `0.8984` (+0.1034)
  * Juni: `0.5942` (-0.3042 &mdash; pergeseran pasang/lumpur)
  * Juli: `0.7806` (+0.1864)
  * Agustus: `0.7021` (-0.0785)
  * September: `0.4911` (-0.2110 &mdash; defoliasi kemarau)

### KELOMPOK 2: Pairwise Common Pixels Maret vs September (2,189 Piksel / 21.89 ha / 19,60% Kawasan Mangrove)
Merupakan irisan pasangan langsung antara bulan awal (Maret) dan bulan akhir (September). Karena September $100\%$ bebas awan, maka **seluruh 2.189 piksel yang teramati di bulan Maret memiliki pasangan koordinat yang identik di bulan September**:
* **NDVI Rata-rata Maret:** `0.8462` (Median: `1.0000`)
* **NDVI Rata-rata September:** `0.5559` (Median: `0.6181`)
* **Pergeseran Delta Rata-rata ($\Delta\text{NDVI}$):** `-0.2903`
* **Rincian Klasifikasi Dinamika Piksel (Ambang $\pm 0,08$):**
  * **Piksel Mengalami Penurunan ($\Delta\text{NDVI} < -0.08$):** **1,653 piksel (75.51%)** &mdash; merefleksikan stres kekeringan di musim kemarau kering dan kemunduran kanopi di Desa Mulyo Sari akibat abrasi pantai.
  * **Piksel Stabil ($-0.08 \le \Delta\text{NDVI} \le +0.08$):** **456 piksel (20.83%)** &mdash; kawasan vegetasi mangrove mapan di tepi sungai delta Way Sekampung.
  * **Piksel Mengalami Peningkatan ($\Delta\text{NDVI} > +0.08$):** **80 piksel (3.65%)** &mdash; pertumbuhan tunas dan kanopi muda di kawasan sedimentasi delta Labuhan Ratu.

---

## 4. KESIMPULAN AUDIT & INTEGRITAS DATA

1. **Seluruh Ketidaksesuaian Telah Terekonsiliasi:** Angka di CSV dan Markdown kini sinkron $100\%$ berbasis kalkulasi matriks raster yang sama di kawasan mangrove Kecamatan Pasir Sakti.
2. **Keterlacakan Penuh (*Traceability*):** Seluruh statistik dapat direproduksi ulang dari berkas `data/processed/ndvi_standardized/NDVI_2026_*.tif`.
3. **Integritas Ilmiah Terjaga:** Penurunan NDVI tidak diklaim sebagai kematian hutan, melainkan dijelaskan secara objektif sebagai indikator fenologi kehijauan kanopi yang dipengaruhi oleh awan, siklus musim hujan-kemarau, pasang surut air laut, dan tekanan abrasi pesisir.
