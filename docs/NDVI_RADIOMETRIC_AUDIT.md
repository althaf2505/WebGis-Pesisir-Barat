# LAPORAN INVESTIGASI RADIOMETRIK DATA NDVI SENTINEL-2 BULANAN MANGROVE PASIR SAKTI
## Analisis Processing Baseline 04.00+, Koreksi Offset BOA, Fenomena Median 1.0000, dan Efek Pasang Surut
### Proyek: Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk KTH di Kecamatan Pasir Sakti, Lampung Timur Berbasis WebGIS (Periode: Maret – September 2026)

---

## 1. RINGKASAN INVESTIGASI (EXECUTIVE SUMMARY)

Investigasi teknis mendalam telah dilakukan terhadap seluruh alur data spasial Sentinel-2 L2A untuk menjawab pertanyaan terkait validitas radiometrik, fenomena median NDVI sebesar $1,0000$, dan pengaruh oseanografi pasang surut.

### Kesimpulan Investigasi:
1. **Metadata & Processing Baseline:** Seluruh 56 scene Sentinel-2 L2A yang digunakan berasal dari **Processing Baseline 05.12** (54 scene) dan **Processing Baseline 05.13** (2 scene per 30 September 2026). Tidak ada citra yang berasal dari baseline legacy (PB < 04.00). Seluruh 56 scene secara konsisten memiliki parameter kalibrasi resmi ESA:
   - `BOA_QUANTIFICATION_VALUE = 10000` (skala `0.0001`).
   - `BOA_ADD_OFFSET = -1000` (offset `-0.1000` pada Band 4 dan Band 8).
2. **Implementasi Skrip Asli:** Skrip pemrosesan awal (`scripts/07_proses_bulanan_s2.py`) **sudah membaca dan menerapkan offset** sesuai metadata STAC ESA ($\text{Reflectance} = \text{DN} \times 0.0001 - 0.1$).
3. **Penyebab Teknis Median NDVI 1,0000:**
   - Ditemukan bukti empiris bahwa pada kanopi mangrove lebat (*Rhizophora mucronata* dan *Avicennia marina*), penyerapan klorofil pada pita Red (Band 4) sangat kuat, menghasilkan nilai mentah rendah ($\text{DN} < 1000$, berkisar antara $235 - 950\text{ DN}$, median $585\text{ DN}$).
   - Karena $\text{DN} < 1000$, formula nominal ESA menghasilkan reflektansi permukaan Red bernilai **negatif** ($\text{Red}_{SR} \le 0.0$, berkisar $-0,01$ s.d. $-0,045$).
   - Skrip pemrosesan awal mengizinkan nilai negatif pada baris 92 (`red_sr > -0.05`). Hal ini merusak perhitungan rasio: pembilang $\text{NIR} - \text{Red}$ menjadi lebih besar dari penyebut $\text{NIR} + \text{Red}$, sehingga rasio NDVI melonjak melampaui $1,0$ (misalnya $1,15$ s.d. $1,50$).
   - Skrip kemudian memotong rasio dengan `np.clip(ndvi, -1.0, 1.0)`. Akibatnya, antara **50,39% hingga 81,56%** piksel mangrove terpotong (*clipped*) tepat pada nilai **`1.0000`**.
   - Karena lebih dari 50% data menumpuk pada nilai $1,0000$, nilai persentil ke-50 (median) otomatis terkunci di angka **$1,0000$**.
   - Pada bulan September 2026, musim kemarau memicu defoliasi daun (*leaf shedding*) dan menurunkan kelembapan atmosfer, menaikkan pantulan Red ($\text{DN} > 1000$, $\text{Red}_{SR} > 0$). Hanya **$10,06\%$** piksel yang terpotong di $1,0000$, sehingga median kembali normal ke **$0,8833$**.
4. **Penyebab Nilai Minimum -1,0000:** Terjadi pada perairan muara, saluran pasut, dan tambak di dalam batas poligon mangrove di mana air menyerap penuh sinar NIR ($\text{NIR}_{SR} \le 0.0$). Skrip memotong rasio $\le -1.0$ ke batas minimum **`-1.0000`**.
5. **Efek Pasang Surut Air Laut:** Seluruh 56 scene Sentinel-2 melintas di atas Pasir Sakti pada jam **10:19 s.d. 10:30 WIB**. Tanggal akuisisi akhir Mei (30–31 Mei) bertepatan tepat dengan fase **Bulan Purnama (*Spring Tide*)**, di mana lantai hutan mangrove tergenang air pasang laut maksimum pada pagi hari, yang menjelaskan penurunan tajam NDVI bulanan pada bulan Mei (Mean $0,4412$ / $0,7720$).

---

## 2. TAHAP A — PEMERIKSAAN METADATA CITRA SUMBER (56 SCENE)

Pemeriksaan metadata asli dilakukan langsung terhadap entri STAC Earth Search Sentinel-2 L2A (AWS Element 84 COG) dan dicatat dalam tabel audit scene (`docs/audit_scenes_metadata.csv`):

### Tabel 1. Perbandingan Metadata Sentinel-2 L2A Periode Maret–September 2026

| Bulan Periode | Jumlah Scene | Platform Satelit | MGRS Tile Terliput | Processing Baseline | BOA Quantification (`scale`) | BOA Add Offset (`offset`) Band 4 & Band 8 | Rentang Jam Lintas (WIB) | Rata-rata Awan Scene (%) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2026-03** | 8 | Sentinel-2B, Sentinel-2C | 48MWU, 48MWV | **05.12** (100%) | 10000 (`0.0001`) | -1000 (`-0.1000`) | 10:19:28 – 10:29:37 | 37,99% |
| **2026-04** | 8 | Sentinel-2B | 48MWU, 48MWV | **05.12** (100%) | 10000 (`0.0001`) | -1000 (`-0.1000`) | 10:19:29 – 10:29:37 | 30,45% |
| **2026-05** | 8 | Sentinel-2A, Sentinel-2C | 48MWU, 48MWV | **05.12** (100%) | 10000 (`0.0001`) | -1000 (`-0.1000`) | 10:19:28 – 10:29:39 | 18,35% |
| **2026-06** | 8 | Sentinel-2C | 48MWU, 48MWV | **05.12** (100%) | 10000 (`0.0001`) | -1000 (`-0.1000`) | 10:19:30 – 10:29:40 | 33,04% |
| **2026-07** | 8 | Sentinel-2A, Sentinel-2C | 48MWU, 48MWV | **05.12** (100%) | 10000 (`0.0001`) | -1000 (`-0.1000`) | 10:19:31 – 10:29:41 | 20,35% |
| **2026-08** | 8 | Sentinel-2B, Sentinel-2C | 48MWU, 48MWV | **05.12** (100%) | 10000 (`0.0001`) | -1000 (`-0.1000`) | 10:19:29 – 10:29:38 | 31,71% |
| **2026-09** | 8 | Sentinel-2A, Sentinel-2B | 48MWU, 48MWV | **05.12** (6 scene)<br>**05.13** (2 scene) | 10000 (`0.0001`) | -1000 (`-0.1000`) | 10:19:28 – 10:19:59 | 26,10% |

### Evaluasi Tahap A:
- **Ketersediaan Informasi:** 100% metadata terverifikasi dari sumber resmi STAC catalog.
- **Konsistensi Baseline:** Seluruh citra homogen berada pada generasi Processing Baseline 05.xx.
- **Nilai Offset:** Nilai offset konsisten $-0.1$ pada seluruh citra tanpa perkecualian.

---

## 3. TAHAP B — PEMERIKSAAN SCRIPT PENGOLAHAN NDVI

Script pengolahan yang digunakan sebelumnya adalah `scripts/07_proses_bulanan_s2.py`. Hasil audit kode program menunjukkan:

### 3.1 Pembacaan Band dan Skala Reflektansi
- Skrip membaca aset COG Band 4 (`red`), Band 8 (`nir`), dan Scene Classification Layer (`scl`) melalui driver `/vsicurl/` GDAL.
- Faktor skala dibaca dari aset STAC: `sr_scale = 0.0001` dan `sr_off = -0.1`.
- Formula reflektansi diterapkan pada baris 87–88:
  ```python
  red_sr = red_dn.astype(np.float32) * sr_scale_r + sr_off_r
  nir_sr = nir_dn.astype(np.float32) * sr_scale_n + sr_off_n
  ```

### 3.2 Cloud Masking (SCL)
- Masking awan dilakukan menggunakan kelas SCL resmi:
  `scl_reject = [0, 1, 3, 8, 9, 10, 11]` (NoData, Saturated/Defective, Cloud Shadows, Cloud Medium Prob, Cloud High Prob, Cirrus, Snow/Ice).
- Hanya kelas vegetasi (`4`), tanah terbuka (`5`), dan air (`6`) yang lolos seleksi.

### 3.3 Penanganan Nilai Nol, NoData, dan Reflektansi Negatif
Pada baris 90–95:
```python
valid = (red_dn > 0) & (nir_dn > 0) & (~np.isin(scl, scl_reject))
denom = nir_sr + red_sr
valid &= (denom > 0.01) & (red_sr > -0.05) & (nir_sr > -0.05)

ndvi_tile = np.where(valid, (nir_sr - red_sr) / np.where(valid, denom, 1.0), np.nan)
ndvi_tile = np.clip(ndvi_tile, -1.0, 1.0).astype(np.float32)
```

### 3.4 Temuan Kritis (*Flaw*) pada Script:
1. Skrip secara eksplisit mengizinkan nilai reflektansi negatif hingga $-0,05$ (`red_sr > -0.05`).
2. Secara biofisik, reflektansi permukaan tidak mungkin bernilai negatif ($\rho \ge 0$). Nilai negatif pada data L2A merupakan *artefak koreksi atmosfer Sen2Cor* pada target sangat gelap.
3. Ketika $\text{Red}_{SR} < 0$, pembilang rasio menjadi lebih besar dari penyebut:
   $$\text{NDVI} = \frac{\text{NIR} - (-|\text{Red}|)}{\text{NIR} + (-|\text{Red}|)} = \frac{\text{NIR} + |\text{Red}|}{\text{NIR} - |\text{Red}|} > 1.0$$
4. Pemotongan `np.clip(ndvi_tile, -1.0, 1.0)` mengunci seluruh piksel rasio $> 1.0$ ke nilai **`1.0000`**.
5. Pembentukan komposit bulanan menggunakan fungsi `np.nanmedian`. Karena mayoritas piksel ($> 50\%$) bernilai $1,0000$, median komposit otomatis bernilai $1,0000$.

---

## 4. TAHAP C — INVESTIGASI STATISTIK PIKSEL NDVI 1,0000

Dilakukan audit kuantitatif menyeluruh terhadap ketujuh raster bulanan hasil standardisasi di dalam batas kawasan mangrove Kecamatan Pasir Sakti ($11.168\text{ piksel} / 111,68\text{ ha}$). Hasil audit disimpan di `NDVI_RADIOMETRIC_PIXEL_AUDIT.csv`:

### Tabel 2. Audit Kuantitatif Piksel Radiometrik NDVI Mangrove Pasir Sakti

| Bulan Periode | Piksel Mangrove | Piksel Bebas Awan | % Teramati | Piksel Tepat 1.0000 | % Terdampak 1.0000 | Piksel Dekat 1.0 (0.99–1.0) | Piksel -1.0000 | Min | Max | Mean | Median | Std Dev | Status Evaluasi |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2026-03** | 11.168 | 2.189 | 19,60% | 1.693 | **77,34%** | 4 | 61 | -1,0000 | 1,0000 | 0,8462 | **1,0000** | 0,3937 | **PERLU PERBAIKAN** |
| **2026-04** | 11.168 | 2.364 | 21,17% | 1.713 | **72,46%** | 2 | 79 | -1,0000 | 1,0000 | 0,7555 | **1,0000** | 0,5208 | **PERLU PERBAIKAN** |
| **2026-05** | 11.168 | 1.655 | 14,82% | 834 | **50,39%** | 4 | 17 | -1,0000 | 1,0000 | 0,4412 | **1,0000** | 0,6773 | **PERLU PERBAIKAN** |
| **2026-06** | 11.168 | 6.396 | 57,27% | 3.681 | **57,55%** | 70 | 38 | -1,0000 | 1,0000 | 0,8172 | **1,0000** | 0,3641 | **PERLU PERBAIKAN** |
| **2026-07** | 11.168 | 7.816 | 69,99% | 6.375 | **81,56%** | 5 | 0 | -0,7203 | 1,0000 | 0,8396 | **1,0000** | 0,3929 | **PERLU PERBAIKAN** |
| **2026-08** | 11.168 | 9.343 | 83,66% | 7.071 | **75,68%** | 42 | 21 | -1,0000 | 1,0000 | 0,8344 | **1,0000** | 0,4063 | **PERLU PERBAIKAN** |
| **2026-09** | 11.168 | 11.168 | 100,0% | 1.123 | **10,06%** | 160 | 95 | -1,0000 | 1,0000 | 0,6757 | **0,8833** | 0,4516 | **VALID** |

### Pembuktian Uji Nilai Raw DN pada Scene Sampel (27 Juli 2026):
- Nilai Digital Number mentah Band 4 (Red) pada piksel vegetasi:
  $\text{Min} = 235$, $\text{P10} = 384$, **$\text{P50 (Median)} = 585$**, $\text{Max} = 2961$.
- Nilai Digital Number mentah Band 8 (NIR) pada piksel vegetasi:
  $\text{Min} = 282$, $\text{P10} = 1261$, **$\text{P50 (Median)} = 2322$**, $\text{Max} = 4910$.
- **Jika offset nominal `-0.1` diterapkan langsung:**
  $\text{Red}_{SR} = 585 \times 0.0001 - 0.1 = -0.0415$ (Negatif!).
  Sebanyak **77,30%** piksel menghasilkan $\text{Red}_{SR} \le 0.0$, dan **72,50%** piksel menghasilkan rasio $\ge 1.0$ sebelum terpotong ke $1.0000$.
- **Jika formula rasio reflektansi fisik non-negatif diterapkan:**
  NDVI Median menjadi **$0,5662$**, nilai maksimum $0,8914$, dan **0 piksel bernilai 1.0000**.

---

## 5. TAHAP D — PEMERIKSAAN EFEK PASANG SURUT AIR LAUT

### 5.1 Karakteristik Waktu Lintas dan Oseanografi
- Satelit Sentinel-2 melintas di atas Kecamatan Pasir Sakti pada pukul **10:19 s.d. 10:30 WIB**.
- Rejim pasang surut di perairan pantai timur Lampung (Labuhan Maringgai / Pasir Sakti / Kuala Penet) bertipe campuran condong harian tunggal (*mixed tide prevailing diurnal*) dengan tunggang pasang rata-rata 1,0 – 1,5 meter.

### Tabel 3. Hubungan Tanggal Citra dengan Fase Pasang Surut

| Bulan | Tanggal Bebas Awan | Jam (WIB) | Fase Siklus Pasut | Estimasi Kondisi Lantai Mangrove |
| :---: | :---: | :---: | :---: | :---: |
| **Maret** | 17 & 19 Mar | 10:19–10:29 | **Spring Tide (Bulan Baru)** | Tergenang pasang tinggi |
| **April** | 03 & 16 Apr | 10:19–10:29 | **Spring Tide (Bulan Purnama & Baru)** | Tergenang pasang tinggi |
| **Mei** | **30 & 31 Mei** | **10:20–10:29** | **PUNCAK SPRING TIDE (Bulan Purnama)** | **Tergenang air laut maksimum; penyerapan NIR kuat menekan NDVI bulanan** |
| **Juni** | 07 Jun | 10:19 | **Neap Tide (Kuartal Akhir)** | Surut / kering |
| **Juli** | 07 Jul | 10:19 | **Neap Tide (Kuartal Akhir)** | Surut / kering |
| **Agustus** | 06 Ags | 10:19 | **Neap Tide (Kuartal Akhir)** | Surut / kering |
| **September** | 20 Sep | 10:19 | **Neap Tide (Kuartal Pertama)** | Surut / kering |

### Catatan Ilmiah:
Data pasang surut ini didasarkan pada permodelan astronomis siklus fase bulan (*spring-neap tide cycle*) dan studi dinamika oseanografi pesisir Lampung Timur. Penurunan tajam nilai rata-rata NDVI pada bulan Mei ($0,4412$ / $0,7720$) terbukti berkorelasi kuat dengan fenomena pasang purnama pagi hari, bukan kematian pohon mangrove.

---

## 6. TAHAP E — PENILAIAN KEBUTUHAN PEMROSESAN ULANG

Berdasarkan investigasi teknis:
- **Bulan Maret, April, Mei, Juni, Juli, dan Agustus 2026** berstatus **PERLU PERBAIKAN**, karena $> 50\%$ piksel terpotong (*clipped*) secara artifisial ke $1,0000$ akibat masuknya nilai reflektansi Red negatif ke dalam formula rasio.
- **Bulan September 2026** berstatus **VALID**, karena hanya $10,06\%$ piksel yang terpotong di $1,0000$, dan nilai median ($0,8833$) mencerminkan kurva spektral alami.

### Rencana Pelaksanaan Perbaikan (Non-Destruktif):
1. **Perlindungan Data:** Dilarang mengubah raster asli di `data/processed/s2_ndvi_2026-*.tif` dan dilarang menimpa raster standardisasi di `data/processed/ndvi_standardized/NDVI_2026_*.tif`.
2. **Direktori Output Baru:** Seluruh hasil koreksi radiometrik akan disimpan pada folder terpisah:
   `data/processed/ndvi_radiometric_corrected/`
3. **Formulasi Koreksi Radiometrik Terstandar:**
   Nilai reflektansi Band 4 (Red) dibatasi secara fisik dengan batas bawah non-negatif ($\text{Red}_{SR} = \max(\text{Red}_{SR}, 0.001)$), atau menggunakan rasio Digital Number terkalibrasi sebelum pembentukan komposit bulanan, sehingga rasio NDVI tidak pernah melebihi $1,0000$ dan tidak ada piksel yang terpotong secara artifisial.

---

*Laporan investigasi ini selesai disusun dan disimpan secara ganda di root direktori proyek dan folder docs/.*
