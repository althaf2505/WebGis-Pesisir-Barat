# RANCANGAN TEKNIS KOREKSI RADIOMETRIK DATA NDVI SENTINEL-2 L2A (MARET–SEPTEMBER 2026)
## Perbaikan Metodologi Reflektansi Permukaan, Penanganan Nilai Anomali, dan Pipeline Pemrosesan Non-Destruktif
### Proyek: Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam KTH di Kecamatan Pasir Sakti, Lampung Timur Berbasis WebGIS

---

## 1. PENJELASAN MASALAH PADA PENGOLAHAN SEBELUMNYA

Berdasarkan audit teknis terhadap skrip pemrosesan awal (`scripts/07_proses_bulanan_s2.py`) dan metadata 56 scene Sentinel-2 L2A Processing Baseline 05.12/05.13:

### 1.1 Kelemahan Kritis pada Skrip Asli (`scripts/07_proses_bulanan_s2.py`)
Pada baris 87–95 skrip asli, diterapkan formula berikut:
```python
red_sr = red_dn.astype(np.float32) * sr_scale_r + sr_off_r
nir_sr = nir_dn.astype(np.float32) * sr_scale_n + sr_off_n

valid = (red_dn > 0) & (nir_dn > 0) & (~np.isin(scl, scl_reject))
denom = nir_sr + red_sr
valid &= (denom > 0.01) & (red_sr > -0.05) & (nir_sr > -0.05)

ndvi_tile = np.where(valid, (nir_sr - red_sr) / np.where(valid, denom, 1.0), np.nan)
ndvi_tile = np.clip(ndvi_tile, -1.0, 1.0).astype(np.float32)
```

Tiga kelemahan mendasar yang teridentifikasi:
1. **Toleransi Reflektansi Negatif:** Kondisi `(red_sr > -0.05)` secara sengaja meloloskan nilai reflektansi permukaan Band 4 (Red) yang bernilai negatif antara $-0,05$ hingga $0,00$.
2. **Kerusakan Formula Rasio NDVI:**
   Dalam formula $\text{NDVI} = \frac{\rho_{NIR} - \rho_{Red}}{\rho_{NIR} + \rho_{Red}}$, jika $\rho_{Red} < 0$, pembilang menjadi lebih besar dari penyebut:
   $$\rho_{Red} < 0 \implies (\rho_{NIR} - \rho_{Red}) > (\rho_{NIR} + \rho_{Red}) \implies \text{NDVI} > 1.0$$
   Misalnya pada kanopi mangrove lebat dengan $\rho_{NIR} = 0,20$ dan $\rho_{Red} = -0,02$, nilai rasio menjadi:
   $$\text{NDVI} = \frac{0,20 - (-0,02)}{0,20 + (-0,02)} = \frac{0,22}{0,18} = 1,2222$$
3. **Penyembunyian Kesalahan dengan `np.clip`:**
   Fungsi `np.clip(ndvi_tile, -1.0, 1.0)` memotong paksa semua nilai rasio $> 1.0$ menjadi tepat **`1.0000`**. Hal ini menyembunyikan kenyataan bahwa nilai tersebut tidak valid secara matematis dan spektral.
4. **Terkuncinya Nilai Median pada 1,0000:**
   Karena kanopi mangrove lebat (*Rhizophora mucronata* dan *Avicennia marina*) menyerap spektrum merah sangat pekat, sebanyak **50,39% hingga 81,56%** piksel pada bulan Maret sampai Agustus terpotong ke $1,0000$. Akibatnya, median komposit bulanan terkunci di angka **$1,0000$**.

---

## 2. METODE KOREKSI YANG DIPILIH & ALASAN PEMILIHAN

Sesuai arahan evaluasi, **TIDAK DIGUNAKAN:**
- Pemaksaan sepihak $\text{Red}_{SR} = 0,001$ tanpa justifikasi.
- Pemotongan semu `np.clip()` untuk menyembunyikan kesalahan perhitungan.
- Perhitungan DN mentah tanpa memperhitungkan offset radiometrik ESA.

### 2.1 Metode yang Dipilih: *Strict Physical Validity & Radiometric Masking* (Eksklusi Piksel Tidak Valid Secara Spektral)
Metode yang dipilih adalah **Pemeriksaan Validitas Biofisik Ketat**, di mana setiap piksel yang tidak memenuhi syarat fisik reflektansi permukaan ($\rho \le 0$) atau penyebut indeks ($\text{denom} \le 0.01$) **dinyatakan TIDAK VALID dan dikeluarkan dari perhitungan NDVI (ditetapkan sebagai NoData)**.

### 2.2 Alasan Pemilihan Metode:
1. **Integritas Ilmiah Penuh:** Tidak memanipulasi atau mengarang nilai reflektansi buatan pada piksel yang mengalami anomali atmosfer.
2. **Kesesuaian dengan Teori Spektral:** Reflektansi permukaan ($\text{Surface Reflectance} / \text{BOA}$) secara fisik tidak pernah bernilai negatif ($\rho \ge 0$). Nilai negatif adalah artefak over-subtraction aerosol dari prosesor Sen2Cor ESA. Mengecualikan nilai negatif adalah kaidah baku pengolahan citra ilmiah.
3. **Kejujuran Data:** Tidak menggunakan `np.clip` untuk memaksakan nilai. Semua piksel yang lolos seleksi dijamin berada secara murni di dalam rentang matematis valid $[-1.0, +1.0]$.
4. **Ketertelusuran (*Traceability*):** Setiap piksel yang menjadi NoData dapat ditelusuri penyebab spesifiknya: apakah karena awan/bayangan (SCL), reflektansi merah negatif ($\text{Red}_{SR} \le 0$), penyerapan air ($\text{NIR}_{SR} \le 0$), atau penyebut mendekati nol.

---

## 3. FORMULA PENGOLAHAN & ATURAN PIKSEL VALID

### 3.1 Formula Kalibrasi Radiometrik
Untuk setiap scene Sentinel-2 L2A, nilai reflektansi permukaan dihitung berdasarkan metadata resmi produk:
$$\rho_{Red} = \text{Band4}_{DN} \times \text{BOA\_QUANTIFICATION\_VALUE}^{-1} + \text{BOA\_ADD\_OFFSET}$$
$$\rho_{NIR} = \text{Band8}_{DN} \times \text{BOA\_QUANTIFICATION\_VALUE}^{-1} + \text{BOA\_ADD\_OFFSET}$$

Untuk seluruh 56 scene periode 2026:
$$\rho_{Red} = \text{Band4}_{DN} \times 0.0001 - 0.1000$$
$$\rho_{NIR} = \text{Band8}_{DN} \times 0.0001 - 0.1000$$

### 3.2 Aturan Validasi Spektral & Filter Masking

Piksel dinyatakan **VALID** jika dan hanya jika memenuhi seluruh kondisi berikut secara simultan:

$$\text{Piksel Valid} = \begin{cases} 
\text{True}, & \text{jika } \text{SCL} \in \{4, 5\} \text{ (Vegetasi / Tanah Terbuka)} \\
& \land \; \text{Band4}_{DN} > 0 \land \text{Band8}_{DN} > 0 \\
& \land \; \rho_{Red} > 0.0000 \text{ (Reflektansi Merah Positif)} \\
& \land \; \rho_{NIR} > 0.0000 \text{ (Reflektansi NIR Positif)} \\
& \land \; (\rho_{NIR} + \rho_{Red}) > 0.0100 \text{ (Penyebut Memadai)} \\
\text{False}, & \text{lainnya (Dikeluarkan / Set NoData)}
\end{cases}$$

### 3.3 Perhitungan NDVI Murni (Tanpa `np.clip`)
Pada piksel yang berstatus **VALID**:
$$\text{NDVI} = \frac{\rho_{NIR} - \rho_{Red}}{\rho_{NIR} + \rho_{Red}}$$

- Karena $\rho_{Red} > 0$ dan $\rho_{NIR} > 0$, maka secara matematis:
  $$-1.0 < \frac{\rho_{NIR} - \rho_{Red}}{\rho_{NIR} + \rho_{Red}} < +1.0$$
- **Tidak diperlukan dan dilarang menggunakan `np.clip()`**.
- Nilai NDVI yang dihasilkan murni mencerminkan rasio spektral tanpa distorsi batas artifisial.

---

## 4. RANCANGAN PIPELINE PENGOLAHAN 7 BULAN (MARET–SEPTEMBER 2026)

Pipeline pengolahan akan dijalankan secara konsisten pada ketujuh bulan pemantauan:

```mermaid
flowchart TD
    A["Mulai Pipeline Bulanan: YYYY-MM"] --> B["Ambil Seluruh Scene Bebas Awan Bulan Tersebut"]
    B --> C["Loop Setiap Scene (Tanggal & Tile)"]
    C --> D["Warp Band 4, Band 8, dan SCL ke Grid UTM 48S (10m)"]
    D --> E["Terapkan Skala (0.0001) dan Offset (-0.1000)"]
    E --> F["Terapkan Filter Masking SCL (Reject 0,1,3,8,9,10,11)"]
    F --> G{"Cek Fisik: Red_SR > 0 dan NIR_SR > 0 dan Denom > 0.01?"}
    G -->|"Ya"| H["Hitung NDVI = (NIR - Red) / (NIR + Red)"]
    G -->|"Tidak"| I["Tandai sebagai NoData (Exclude Pixel)"]
    H --> J["Simpan Layer NDVI Scene & Masker Valid Scene"]
    I --> J
    J --> K{"Masih ada scene dalam bulan?"}
    K -->|"Ya"| C
    K -->|"Tidak"| L["Bentuk Komposit Bulanan: np.nanmedian() per piksel"]
    L --> M["Clip dengan Batas Administrasi Pasir Sakti & Masker Mangrove"]
    M --> N["Simpan ke data/processed/ndvi_radiometric_corrected/NDVI_YYYY_MM.tif"]
    N --> O["Hitung Statistik Tervalidasi & Perbarui Log Pelaporan"]
```

---

## 5. EVALUASI DAMPAK KOREKSI TERHADAP CAKUPAN DATA

Perubahan metode dari pemotongan semu (`np.clip`) ke eksklusi ketat piksel tidak valid ($\rho_{Red} \le 0$) telah dihitung secara langsung dari data raster aktual (`scripts/simulate_exclusion_impact.py`):

### Tabel 1. Dampak Kuantitatif Terhadap Jumlah Piksel, Luas Teramati, dan Statistik NDVI di Kawasan Mangrove Pasir Sakti ($11.168\text{ Piksel} / 111,68\text{ Ha}$)

| Bulan Periode | Piksel Valid Lama | Cakupan Lama (%) | Median Lama | Piksel Valid Baru | Cakupan Baru (%) | Penurunan Piksel (%) | Luas Teramati Baru (Ha) | Mean Baru | Median Baru |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2026-03** | 2.189 | 19,60% | 1,0000 | **435** | **3,90%** | -80,13% | 4,35 Ha | 0,5063 | **0,4905** |
| **2026-04** | 2.364 | 21,17% | 1,0000 | **572** | **5,12%** | -75,80% | 5,72 Ha | 0,2656 | **0,3538** |
| **2026-05** | 1.655 | 14,82% | 1,0000 | **804** | **7,20%** | -51,42% | 8,04 Ha | -0,1080 | **-0,2884** |
| **2026-06** | 6.396 | 57,27% | 1,0000 | **2.677** | **23,97%** | -58,15% | 26,77 Ha | 0,5916 | **0,7790** |
| **2026-07** | 7.816 | 69,99% | 1,0000 | **1.441** | **12,90%** | -81,56% | 14,41 Ha | 0,1301 | **-0,0881** |
| **2026-08** | 9.343 | 83,66% | 1,0000 | **2.251** | **20,16%** | -75,91% | 22,51 Ha | 0,3313 | **0,5180** |
| **2026-09** | 11.168 | 100,0% | 0,8833 | **9.950** | **89,09%** | -10,91% | 99,50 Ha | 0,6551 | **0,8597** |

### Tabel 2. Dampak Terhadap Common Valid Pixels (CVP) 7 Bulan Penuh

| Parameter CVP (Maret–September) | Metode Lama (dengan Clipping 1.0) | Metode Baru (Eksklusi Ketat Red $\le$ 0) | Perubahan / Selisih |
| :--- | :---: | :---: | :---: |
| **Jumlah Piksel Bersama (CVP)** | 408 piksel | **71 piksel** | **-337 piksel (-82,60%)** |
| **Luas Area Bersama (Ha)** | 4,08 Ha | **0,71 Ha** | **-3,37 Ha** |
| **Persentase Terhadap Kawasan Mangrove** | 3,65% | **0,64%** | Penurunan signifikan area analisis temporal |

### Catatan Penting Mengenai Interpretasi Ilmiah Dampak:
1. **Penurunan Nilai Median pada Bulan Basah/Lembab (Mei & Juli):**
   Pada bulan Mei dan Juli, median baru menjadi negatif ($-0,2884$ dan $-0,0881$). Hal ini terjadi karena **semua kanopi mangrove lebat memiliki $\rho_{Red} \le 0$ sehingga tereksklusi**, meninggalkan HANYA piksel saluran air pasut, tambak, dan lumpur basah yang memiliki reflektansi merah positif. Peneliti harus menjelaskan fenomena ini secara transparan dalam laporan penelitian bahwa penurunan median bukan berarti mangrove musnah, melainkan artefak dari eksklusi tegakan lebat.
2. **Keunggulan Bulan September:**
   Bulan September 2026 mempertahankan **89,09% cakupan (9.950 piksel / 99,50 Ha)** dengan median alami **$0,8597$**, membuktikan bahwa pada kondisi kering, metode eksklusi ketat bekerja optimal dan menghasilkan data berkualitas tinggi.

---

## 6. STRUKTUR PENYIMPANAN & PROTOKOL NON-DESTRUKTIF

Seluruh hasil komputasi baru akan disimpan pada struktur folder baru:
- Direktori Output Baru: `data/processed/ndvi_radiometric_corrected/`
  - `NDVI_2026_03_corrected.tif`
  - `NDVI_2026_04_corrected.tif`
  - `NDVI_2026_05_corrected.tif`
  - `NDVI_2026_06_corrected.tif`
  - `NDVI_2026_07_corrected.tif`
  - `NDVI_2026_08_corrected.tif`
  - `NDVI_2026_09_corrected.tif`
- **Jaminan Integritas Data Lama:**
  - Raster asli `data/processed/s2_ndvi_2026-*.tif` tidak disentuh sama sekali.
  - Raster standardisasi `data/processed/ndvi_standardized/NDVI_2026_*.tif` tetap utuh sebagai baseline pembanding.

---

## 7. STRATEGI VALIDASI & KRITERIA KEBERHASILAN

Eksekusi pemrosesan ulang baru dapat dinyatakan berhasil dan diterima jika memenuhi kriteria berikut:

1. **Eliminasi Total Nilai 1,0000:** Jumlah piksel bernilai tepat $1,0000$ adalah **0 piksel** pada seluruh tujuh bulan pemantauan.
2. **Nol Penggunaan Clipping:** Tidak ada operasi `np.clip` dalam skrip pengolahan.
3. **Ketunggalan Metodologi:** Ketujuh bulan (termasuk September) diproses menggunakan algoritma, parameter kalibrasi, dan filter yang identik.
4. **Validasi Rentang Matematis:** Seluruh piksel valid berada strictly dalam rentang $[-1.0000, +1.0000]$.
5. **Pembaruan Tabel Statistik:** Menghasilkan tabel statistik resmi baru `NDVI_CORRECTED_STATISTICS.csv` yang mencatat jumlah piksel valid, persentase NoData, mean, median, min, max, dan standar deviasi baru.

---

*Rancangan teknis ini selesai dibuat dan menunggu persetujuan Anda sebelum tahap pembuatan script eksekusi dan pemrosesan ulang raster dijalankan.*
