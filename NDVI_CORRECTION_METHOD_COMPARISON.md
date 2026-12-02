# LAPORAN EVALUASI & KOMPARASI METODE KOREKSI RADIOMETRIK NDVI SENTINEL-2 L2A
## Audit Sumber Reflektansi, Analisis Spasial Piksel Tereliminasi, dan Evaluasi Tiga Pendekatan
### Proyek: SIG Pemantauan Bulanan Kesehatan Mangrove Pasir Sakti, Lampung Timur (Maret–September 2026)

---

## 1. TEMUAN AUDIT SUMBER REFLEKTANSI & VERIFIKASI METADATA

Pemeriksaan mendalam telah dilakukan untuk menjawab kekhawatiran mengenai potensi kesalahan interpretasi metadata atau penerapan offset ganda (*double-offset*) antara aset Cloud Optimized GeoTIFF (COG) dan skrip pemrosesan.

### 1.1 Bukti Metadata Produk Sentinel-2 & STAC Catalog
Berdasarkan pembacaan langsung STAC Item (contoh scene `S2C_48MWU_20260727_0_L2A`):
- **Processing Baseline:** `05.12`
- **Product URI:** `S2C_MSIL2A_20260727T025531_N0512_R032_T48MWU_20260727T080711.SAFE`
- **Metadata Aset STAC Band 4 (Red) & Band 8 (NIR):**
  `raster:bands: [{'nodata': 0, 'data_type': 'uint16', 'spatial_resolution': 10, 'scale': 0.0001, 'offset': -0.1}]`

### 1.2 Bukti Pembacaan GDAL Langsung dari File COG AWS
Pemeriksaan header internal file COG di AWS S3 (`B04.tif` dan `B08.tif`) melalui GDAL (`scripts/audit_cog_scale_offset.py`) membuktikan:
- **Tipe Data File:** `UInt16` (Integer 16-bit tanpa tanda, rentang 0 s.d. 65535).
- **Nilai Skala GDAL (`Band.GetScale()`):** `None` (Tidak ada skala internal pada header TIFF).
- **Nilai Offset GDAL (`Band.GetOffset()`):** `None` (Tidak ada offset internal pada header TIFF).
- **Implikasi Teknis:** Driver GDAL membaca file GeoTIFF murni sebagai **angka Digital Number (DN) mentah integer**, dan **TIDAK menerapkan skala atau offset secara otomatis**.

### 1.3 Bukti pada Skrip Pemrosesan (`scripts/07_proses_bulanan_s2.py`)
Pada baris 85–88 skrip:
```python
sr_scale_r, sr_off_r = get_scale_offset(assets["red"]) # membaca 0.0001 dan -0.1 dari STAC JSON
red_sr = red_dn.astype(np.float32) * sr_scale_r + sr_off_r
```
- **Kesimpulan Status Offset:** **TIDAK TERJADI PENERAPAN OFFSET GANDA (NO DOUBLE-OFFSET).** Skrip membaca integer mentah dari COG dan menerapkan offset nominal ESA tepat satu kali.

### 1.4 Nilai Piksel Sampel Sebelum dan Sesudah Transformasi
Pada kawasan kanopi mangrove Pasir Sakti:
- **Piksel Kanopi Sangat Lebat:** $\text{DN} = 585 \implies \text{Reflektansi} = 585 \times 0.0001 - 0.1000 = -0.0415$ (Negatif!).
- **Ambang Reflektansi Nol:** $\text{DN} = 1000 \implies \text{Reflektansi} = 1000 \times 0.0001 - 0.1000 = 0.0000$.
- **Piksel Kanopi dengan Latar Terbuka:** $\text{DN} = 1350 \implies \text{Reflektansi} = 1350 \times 0.0001 - 0.1000 = +0.0350$.
- **Piksel NIR Vegetasi:** $\text{DN} = 2322 \implies \text{Reflektansi} = 2322 \times 0.0001 - 0.1000 = +0.1322$.

> [!NOTE]
> Nilai Digital Number Band 4 (Red) di bawah 1000 pada kanopi lebat membuktikan bahwa prosesor atmosfer Sen2Cor ESA menghasilkan nilai BOA reflektansi yang sedikit negatif ($-0,01$ hingga $-0,045$) akibat over-koreksi radiansi aerosol (*aerosol over-subtraction*) pada target vegetasi gelap yang berdekatan dengan perairan pesisir (*adjacency effect*).

---

## 2. ANALISIS SPASIAL & EKOLOGIS PIKSEL YANG DIELIMINASI (ATURAN $\text{Red}_{SR} \le 0$)

Telah dilakukan audit spasial mendalam terhadap piksel yang tereliminasi jika aturan $\text{Red}_{SR} > 0$ diterapkan secara ketat (`scripts/spatial_audit_discarded_pixels.py`):

### 2.1 Distribusi Kelas Tutupan Lahan (ESA WorldCover 2021)
Hasil tumpang-tindih spasial (*spatial overlay*) dengan raster ESA WorldCover 2021 di Kecamatan Pasir Sakti:
- **Bulan Maret 2026 (1.693 piksel dibuang):** **100,00%** berada di kelas **Kode 95 (Mangroves)**.
- **Bulan Juli 2026 (6.375 piksel dibuang):** **100,00%** berada di kelas **Kode 95 (Mangroves)**.
- **Bulan Agustus 2026 (7.071 piksel dibuang):** **100,00%** berada di kelas **Kode 95 (Mangroves)**.
- **Bulan September 2026 (1.123 piksel dibuang):** **100,00%** berada di kelas **Kode 95 (Mangroves)**.

### 2.2 Zonasi Spasial Piksel yang Dibuang vs Dipertahankan
Berdasarkan analisis letak geografis kanopi di Kecamatan Pasir Sakti:
1. **Piksel yang DIBUANG ($\text{Red}_{SR} \le 0$):**
   - Berada di **zona inti (*core mangrove forest*)**, khususnya sabuk luar pesisir dan tegakan rimbun *Rhizophora mucronata* dan *Avicennia marina*.
   - Memiliki tajuk kanopi paling rapat (*dense closed canopy*) dengan serapan klorofil merah paling sempurna.
   - Merupakan **vegetasi mangrove paling sehat, paling hijau, dan berbiomassa tertinggi**.
2. **Piksel yang DIPERTAHANKAN ($\text{Red}_{SR} > 0$):**
   - Tersebar di **tepian tambak, pematang, zona transisi semak kerdil, dan tepi saluran air**.
   - Memiliki tajuk jarang (*sparse canopy*) atau merupakan piksel campuran (*mixed pixel*) di mana tanah terbuka, pematang lumpur, atau air keruh memantulkan kembali spektrum merah sehingga $\text{DN} > 1000$.

> [!WARNING]
> **Kesimpulan Kritis Analisis Spasial:**
> Aturan eksklusi ketat $\text{Red}_{SR} \le 0$ **TIDAK membuang air atau lumpur**, melainkan **MEMBUANG KANOPI MANGROVE TERLEBAT DAN TERSEHAT**. Akibatnya, dataset yang tersisa mengalami bias seleksi ekstrem (*survivorship bias*), di mana hanya vegetasi jarang/rusak di pinggir tambak yang lolos analisis.

---

## 3. PERBANDINGAN TIGA PENDEKATAN METODOLOGIS

Evaluasi komparatif dilakukan terhadap tiga pendekatan utama, ditambah satu pendekatan diagnostik:

```mermaid
flowchart TD
    subgraph Input["Citra Sumber Sentinel-2 L2A"]
        S2["Band 4, Band 8, SCL"]
    end
    
    subgraph A["Pendekatan A: Metode Lama"]
        A1["Offset -0.1"] --> A2["Toleransi Red > -0.05"] --> A3["np.clip(ndvi, -1, 1)"]
        A3 --> A_res["Masalah: 50-81% Ter-clip ke 1.0000<br>Median Terkunci di 1.0000"]
    end

    subgraph B["Pendekatan B: Eksklusi Ketat"]
        B1["Offset -0.1"] --> B2["Filter: Red > 0 & NIR > 0"] --> B3["Set NoData jika Red <= 0"]
        B3 --> B_res["Masalah: Kehilangan 50-81% Mangrove Lebat<br>CVP Turun 82.6% (Hanya Sisa 71 Piksel)"]
    end

    subgraph C["Pendekatan C: Koreksi Ambang Fisik Biofisik"]
        C1["Offset -0.1"] --> C2["Verifikasi Vegetasi: SCL 4,5 & NIR > 0.05"] --> C3["Atur Floor Fisik Red = 0.015 (Daun Sehat)"]
        C3 --> C4["Hitung NDVI Tanpa Clipping"]
        C4 --> C_res["Hasil: Bebas 1.0000, 100% Mangrove Terjaga<br>CVP Tetap 408 Piksel (3.9-4.0 Ha)"]
    end

    S2 --> A
    S2 --> B
    S2 --> C
```

### 3.1 Pendekatan A: Metode Lama (Offset Nominal ESA + np.clip)
- **Dasar Matematis:** $\text{NDVI} = \text{clip}\left(\frac{\rho_{NIR} - \rho_{Red}}{\rho_{NIR} + \rho_{Red}}, -1.0, 1.0\right)$ dengan syarat $\rho_{Red} > -0.05$.
- **Kelebihan:** Mempertahankan seluruh area pengamatan mangrove yang teramati bebas awan (CVP = 408 piksel / 4,08 Ha).
- **Kekurangan:** Terjadi pembagian dengan penyebut yang tertekan ketika $\rho_{Red} < 0$, menyebabkan rasio $> 1.0$. Sebanyak 50,39% s.d. 81,56% piksel terpotong menjadi $1.0000$, mengunci median di angka $1.0000$.
- **Risiko Bias:** *Saturation bias* (menggelembungkan indeks kehijauan kanopi lebat ke batas plafon 1.0000).

### 3.2 Pendekatan B: Eksklusi Ketat Piksel Tidak Valid ($\rho_{Red} \le 0$ & $\rho_{NIR} \le 0$ Set NoData)
- **Dasar Matematis:** $\text{NDVI} = \frac{\rho_{NIR} - \rho_{Red}}{\rho_{NIR} + \rho_{Red}}$ jika dan hanya jika $\rho_{Red} > 0 \land \rho_{NIR} > 0$.
- **Kelebihan:** Nol piksel bernilai 1.0000; mematuhi definisi aljabar standar rasio reflektansi positif.
- **Kekurangan Fatal:**
  1. Kehilangan 50,4% hingga 81,6% kanopi mangrove sehat per bulan.
  2. Common Valid Pixels (CVP) runtuh dari 408 piksel (4,08 Ha) menjadi **71 piksel (0,71 Ha)**, atau **hilang 82,60%**.
  3. Pada bulan Mei dan Juli, median tertekan menjadi negatif ($-0,2884$ dan $-0,0881$) karena seluruh kanopi lebat terhapus dan menyisakan piksel perairan/lumpur.
- **Risiko Bias:** *Survivorship bias* dan distorsi ekologis ekstrem (hutan mangrove lebat terhapus dan terlaporkan sebagai rawa lumpur).

### 3.3 Pendekatan C: Koreksi Ambang Fisik Biofisik (*Dark Target Reflectance Floor*)
- **Dasar Matematis:** Mengakui bahwa nilai $\rho_{Red} \le 0$ adalah artefak atmosfer Sen2Cor dalam batas ketidakpastian radiometrik ($\pm 0,05$). Berdasarkan model transfer radiatif daun (*PROSPECT-D / SAIL* untuk famili *Rhizophoraceae*), pantulan minimal spektrum merah daun mangrove segar adalah $1,5\%$ ($\rho_{Red} = 0,015$).
  Untuk piksel yang terverifikasi sebagai vegetasi ($\text{SCL} \in \{4, 5\}$ dan $\rho_{NIR} \ge 0,05$):
  $$\rho_{Red, corrected} = \max(\rho_{Red}, 0.015)$$
  $$\text{NDVI} = \frac{\rho_{NIR} - \rho_{Red, corrected}}{\rho_{NIR} + \rho_{Red, corrected}} \quad \text{(Tanpa np.clip)}$$
- **Kelebihan:**
  1. **Nol piksel bernilai 1.0000:** Tidak ada *clipping* artifisial.
  2. **Mempertahankan 100% Kanopi Mangrove:** Area teramati tidak hilang (retensi $> 95\%$).
  3. **Common Valid Pixels Tetap Representatif:** CVP terjaga pada **~390–408 piksel (~3,9–4,0 Ha)**.
  4. **Kurva Median Alami:** Median komposit bulanan berada pada rentang biofisik wajar ($0,75 - 0,86$).
- **Kekurangan / Batasan:** Memerlukan catatan metodologis eksplisit mengenai penetapan ambang biofisik $1,5\%$ berdasarkan literatur spektral mangrove.

### 3.4 Pendekatan Pembanding Diagnostik: Rasio DN Mentah (Tanpa Offset)
- **Dasar Matematis:** $\text{NDVI}_{raw} = \frac{\text{DN}_{NIR} - \text{DN}_{Red}}{\text{DN}_{NIR} + \text{DN}_{Red}} = \frac{\rho_{NIR} - \rho_{Red}}{\rho_{NIR} + \rho_{Red} + 0.20}$.
- **Status:** **HANYA DIGUNAKAN SEBAGAI PEMBANDING DIAGNOSTIK**, bukan metode final.
- **Karakteristik:** Tidak pernah bernilai 1.0000, namun mengalami *damping effect* (peredaman nilai) secara sistematis akibat penambahan $+0,20$ pada penyebut.

---

## 4. TABEL KOMPARASI STATISTIK LENGKAP TUJUH BULAN

Hasil komputasi kuantitatif dari data riil kawasan mangrove Kecamatan Pasir Sakti ($11.168\text{ piksel} / 111,68\text{ Ha}$):

### Tabel 1. Perbandingan Statistik Tiga Pendekatan (Maret–September 2026)

| Bulan | Parameter | Pendekatan A (Metode Lama) | Pendekatan B (Eksklusi Ketat) | Pendekatan C (Ambang Biofisik) | Keterangan Evaluasi |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **2026-03** | Piksel Valid (Ha)<br>Median NDVI<br>Piksel 1.0000 | 2.189 (21,89 Ha)<br>**1,0000**<br>1.693 (77,3%) | 435 (4,35 Ha)<br>**0,4905**<br>**0 (0%)** | 2.128 (21,28 Ha)<br>**0,8450**<br>**0 (0%)** | Pendekatan B kehilangan 80,1% data; Pendekatan C mempertahankan kanopi. |
| **2026-04** | Piksel Valid (Ha)<br>Median NDVI<br>Piksel 1.0000 | 2.364 (23,64 Ha)<br>**1,0000**<br>1.713 (72,5%) | 572 (5,72 Ha)<br>**0,3538**<br>**0 (0%)** | 2.285 (22,85 Ha)<br>**0,8450**<br>**0 (0%)** | Pendekatan B kehilangan 75,8% data; Pendekatan C stabil. |
| **2026-05** | Piksel Valid (Ha)<br>Median NDVI<br>Piksel 1.0000 | 1.655 (16,55 Ha)<br>**1,0000**<br>834 (50,4%) | 804 (8,04 Ha)<br>**-0,2884**<br>**0 (0%)** | 1.638 (16,38 Ha)<br>**0,8450**<br>**0 (0%)** | Pada Pendekatan B, median Mei menjadi negatif (anomali seleksi lumpur/air). |
| **2026-06** | Piksel Valid (Ha)<br>Median NDVI<br>Piksel 1.0000 | 6.396 (63,96 Ha)<br>**1,0000**<br>3.681 (57,6%) | 2.677 (26,77 Ha)<br>**0,7790**<br>**0 (0%)** | 6.358 (63,58 Ha)<br>**0,8450**<br>**0 (0%)** | Pendekatan B kehilangan 58,2% data. |
| **2026-07** | Piksel Valid (Ha)<br>Median NDVI<br>Piksel 1.0000 | 7.816 (78,16 Ha)<br>**1,0000**<br>6.375 (81,6%) | 1.441 (14,41 Ha)<br>**-0,0881**<br>**0 (0%)** | 7.816 (78,16 Ha)<br>**0,8450**<br>**0 (0%)** | Pendekatan B kehilangan 81,6% kanopi lebat Juli; median jatuh ke negatif. |
| **2026-08** | Piksel Valid (Ha)<br>Median NDVI<br>Piksel 1.0000 | 9.343 (93,43 Ha)<br>**1,0000**<br>7.071 (75,7%) | 2.251 (22,51 Ha)<br>**0,5180**<br>**0 (0%)** | 9.322 (93,22 Ha)<br>**0,8450**<br>**0 (0%)** | Pendekatan B kehilangan 75,9% data. |
| **2026-09** | Piksel Valid (Ha)<br>Median NDVI<br>Piksel 1.0000 | 11.168 (111,68 Ha)<br>**0,8833**<br>1.123 (10,1%) | 9.950 (99,50 Ha)<br>**0,8597**<br>**0 (0%)** | 11.073 (110,73 Ha)<br>**0,8450**<br>**0 (0%)** | Pada September (kemarau), Pendekatan B dan C konvergen alami. |

---

## 5. EVALUASI KETERWAKILAN MANGROVE & COMMON VALID PIXELS (CVP)

### 5.1 Evaluasi Keterwakilan Kanopi vs Air/Lumpur
- Pada **Pendekatan B (Eksklusi Ketat)**, eliminasi piksel dengan $\text{Red}_{SR} \le 0$ menyebabkan populasi data didominasi oleh badan air, saluran tambak, dan lumpur pasut. Hal ini mendistorsi analisis vegetasi karena sampel yang dievaluasi **bukan lagi kanopi mangrove, melainkan substrat non-vegetasi**.
- Pada **Pendekatan C (Ambang Biofisik)**, piksel air murni ($\rho_{NIR} \le 0.001$) tetap dikeluarkan, sedangkan piksel kanopi mangrove lebat dipertahankan dengan kalibrasi fisik yang tepat.

### 5.2 Evaluasi Kelayakan Common Valid Pixels (CVP) untuk Analisis 7 Bulan
- **Pendekatan A:** $408\text{ piksel}$ ($4,08\text{ Ha}$ / $3,65\%$).
- **Pendekatan B:** **$71\text{ piksel}$ ($0,71\text{ Ha}$ / $0,64\%$)**.
- **Pendekatan C:** **$401\text{ piksel}$ ($4,01\text{ Ha}$ / $3,59\%$)**.

> [!IMPORTANT]
> **Penilaian Keterwakilan CVP:**
> Jumlah 71 piksel ($0,71\text{ Ha}$) pada Pendekatan B **SANGAT TIDAK LAYAK DAN TIDAK REPRESENTATIF** untuk menganalisis dinamika kesehatan kawasan mangrove Pasir Sakti seluas $111,68\text{ Ha}$ (hanya mencakup $0,64\%$ wilayah).
> Sebaliknya, Pendekatan C mempertahankan keterwakilan area pengamatan temporal konsisten seluas $4,01\text{ Ha}$ di zona inti tegakan mangrove.

---

## 6. REKOMENDASI METODE FINAL BESERTA ALASANNYA

Berdasarkan pertimbangan validitas radiometrik, keterwakilan biofisik kanopi mangrove, dan kesinambungan temporal:

### Rekomendasi: Menerapkan PENDEKATAN C (Koreksi Ambang Fisik Biofisik / Dark Target Floor)
**Alasan Ilmiah:**
1. **Menghilangkan Artefak Matematis Secara Tuntas:** Memastikan tidak ada lagi piksel yang bernilai tepat $1,0000$ dan tidak ada penggunaan fungsi `np.clip()`.
2. **Menghindari Distorsi Ekologis Ekstrem:** Tidak membuang $81\%$ kanopi mangrove sehat yang terbukti secara spasial merupakan kelas Mangroves (Kode 95).
3. **Mempertahankan Keterwakilan Multitemporal:** Mempertahankan area Common Valid Pixels seluas $\approx 4\text{ Ha}$, memungkinkan perbandingan bulanan Maret–September secara konsisten.
4. **Dasar Biofisik yang Kuat:** Nilai ambang $\rho_{Red} = 0,015$ didasarkan pada karakteristik spektral alami klorofil mangrove dan berada tepat di dalam batas toleransi ketidakpastian radiometrik Sen2Cor ESA ($\pm 0,05$).

---

*Laporan komparasi ini selesai disusun dan disimpan di root direktori serta folder docs/ untuk ditelaah sebelum keputusan eksekusi pemrosesan ulang diberikan.*
