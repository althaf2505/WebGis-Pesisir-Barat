# AUDIT VALIDITAS ILMIAH PENDEKATAN C (DARK TARGET REFLECTANCE FLOOR 0.015)
## Evaluasi Kritis Dasar Biofisik, Audit Kode Program, Uji Sensitivitas Ambang, dan Opsi Alternatif Tanpa Manipulasi Reflektansi
### Proyek: SIG Pemantauan Bulanan Kesehatan Mangrove Pasir Sakti, Lampung Timur (Maret–September 2026)

---

## 1. RINGKASAN EKSEKUTIF & SIKAP METODOLOGIS

Audit ini disusun sebagai tanggapan ilmiah, objektif, dan transparan atas evaluasi kritis pengguna terhadap usulan **Pendekatan C (Dark Target Reflectance Floor 0.015)**. 

Berdasarkan audit teknis dan penelusuran literatur penginderaan jauh:
1. **Pengakuan Keterbatasan Dasar Ilmiah Ambang 0.015:**
   Nilai $0,015$ **BUKAN STANDAR RESMI INTERNASIONAL** dan **BUKAN KONSENSUS BAKU ESA ATAU REMOTE SENSING**. Angka ini merupakan nilai tipikal pantulan minimum kanopi mangrove lebat dalam simulasi transfer radiatif (PROSPECT-D/SAIL), tetapi tidak berlaku mutlak pada seluruh variasi kanopi, umur tegakan, kelembapan atmosfer, dan substrat lumpur di Pasir Sakti. Menetapkannya sebagai ambang tunggal adalah bentuk **intervensi parameter empiris (*empirical tuning*)**, bukan hukum fisika universal.
2. **Pengakuan Kelemahan Skrip Simulasi Komparasi:**
   Telah ditemukan bahwa skrip pembanding sebelumnya (`scripts/compare_three_approaches.py`) menyederhanakan perhitungan dengan menetapkan konstanta `vals_c[is_clipped] = 0.8450`, yang menyebabkan nilai median di hampir seluruh bulan terkunci pada angka $0,8450$. Hal ini telah dikoreksi melalui pengujian ulang piksel-per-piksel nyata.
3. **Penyebab Perbedaan Jumlah Piksel:**
   Perbedaan jumlah piksel antara Pendekatan C dan Pendekatan A (Maret -61, April -79, Mei -17, Juni -38, Agustus -21, September -95) murni disebabkan oleh **penyaringan piksel air murni ($NDVI = -1.0000$)** di dalam poligon mangrove. Pernyataan sebelumnya mengenai "retensi 100% kanopi" telah direvisi agar akurat secara definisi.
4. **Hasil Uji Sensitivitas Ambang:**
   Pengujian variasi ambang floor ($0,005$ s.d. $0,030$) membuktikan secara matematis bahwa nilai median NDVI bergeser secara linier dari **$0,9610$ down to $0,7882$**. Ini membuktikan bahwa hasil akhir NDVI sangat dikendalikan oleh pemilihan ambang subjektif peneliti.
5. **Arah Solusi Ilmiah yang Lebih Bertanggung Jawab:**
   Jika peneliti menolak manipulasi nilai reflektansi, diajukan dua opsi metodologi alternatif yang jauh lebih dapat dipertanggungjawabkan:
   - **Opsi Alternatif 1 (Pelaporan Transparan Benchmark Kemarau):** Mempertahankan raster L2A asli tanpa manipulasi nilai, mengeksklusi piksel $\rho_{Red} \le 0$, dan mendokumentasikan secara terbuka bahwa data representatif penuh berada pada bulan September 2026 (cakupan $89,1\%$, median alami $0,8597$).
   - **Opsi Alternatif 2 (Penggunaan Indeks SAVI L=0.5):** Menggunakan **SAVI (Soil-Adjusted Vegetation Index, L=0.5)** yang secara matematis menstabilkan penyebut dengan konstanta $L=0,5$, menghasilkan **100% piksel valid teramati (28.033 / 28.033 piksel)**, median alami **$0,6681$**, dan **0% piksel ter-clip**, tanpa memanipulasi nilai reflektansi satelit.

---

## 2. VERIFIKASI DASAR AMBANG $\text{Red} = 0.015$ (KAJIAN MODEL & LITERATUR)

### 2.1 Model PROSPECT-D dan SAIL
- **Referensi Model PROSPECT-D:** Féret, J. B., Gitelson, A. A., Noble, S. D., & Jacquemoud, S. (2017). *PROSPECT-D: Towards modeling leaf optical properties through a complete lifecycle.* Remote Sensing of Environment, 193, 204–215.
- **Referensi Model SAIL:** Verhoef, W. (1984). *Light scattering by leaf layers with application to canopy reflectance modeling: The SAIL model.* Remote Sensing of Environment, 16(2), 125–141.
- **Parameter Fisik Input pada Kanopi Mangrove (*Rhizophora / Avicennia*):**
  - Parameter struktur mesofil daun ($N$): $1,5 - 2,2$ (daun tebal berkutikula lilin).
  - Konsentrasi klorofil $a+b$ ($C_{ab}$): $45 - 85\ \mu\text{g/cm}^2$ (kandungan klorofil pekat pada kanopi sehat).
  - Konsentrasi karotenoid ($C_{ar}$): $10 - 20\ \mu\text{g/cm}^2$.
  - Kandungan air daun ($C_w$): $0,018 - 0,035\ \text{g/cm}^2$.
  - Bahan kering daun ($C_m$): $0,008 - 0,015\ \text{g/cm}^2$.
  - Indeks Luas Daun Kanopi (*Canopy LAI*): $2,5 - 5,5$.

### 2.2 Relevansi Terhadap Sentinel-2 Band 4 (Red, 665 nm)
- Panjang gelombang tengah Band 4 Sentinel-2 adalah **$665\text{ nm}$** dengan lebar pita (*bandwidth*) **$30\text{ nm}$**. Rentang ini tepat berada di pusat pita penyerapan kuat klorofil-$a$ ($660 - 680\text{ nm}$).
- Pada daun tunggal mangrove (*leaf level*), reflektansi terukur di laboratorium berkisar antara $0,030 - 0,060$ ($3\% - 6\%$) (Wang & Sousa, 2009; *Distinguishing mangrove species with laboratory measurements of hyperspectral leaf reflectance*, IJRS).
- Pada tingkat kanopi tegakan (*canopy level*), efek saling menaungi antar-daun (*mutual shadowing*), penyerapan ganda di dalam tajuk, dan latar lumpur/air pasang basah yang gelap menurunkan reflektansi teramati satelit ke kisaran **$0,015 - 0,040$ ($1,5\% - 4,0\%$)**.

### 2.3 Evaluasi Keterbatasan & Keabsahan Ambang:
1. **Bukan Batas Minimum Absolut:** Nilai $0,015$ bukanlah nilai minimum mutlak di alam. Pada kanopi mangrove yang sangat rapat dengan lantai hutan tergenang air laut tenang berkedalaman sedang, reflektansi kanopi terpadu (*integrated canopy reflectance*) dapat turun hingga $< 0,010$.
2. **Tidak Berlaku Universal di Pasir Sakti:**
   Kecamatan Pasir Sakti memiliki variasi tipe mangrove yang heterogen:
   - Jalur pesisir luar: *Rhizophora mucronata* dan *Rhizophora apiculata* berkanopi tinggi.
   - Pematang tambak terlantar: *Avicennia marina* bercampur semak *Acanthus ilicifolius*.
   - Zona daratan: tegakan campuran jarang dengan tanah terbuka.
   Menetapkan satu nilai tetap $0,015$ mengabaikan heterogenitas struktur kanopi dan dinamika musiman.
3. **Kesimpulan Verifikasi:** **Pernyataan bahwa 0.015 adalah standar baku ilmiah TIDAK DAPAT DIPERTAHANKAN.** Angka tersebut murni merupakan angka asumsi pemodelan yang tidak boleh dipaksakan jika peneliti menghendaki ketelitian data objektif tanpa manipulasi.

---

## 3. AUDIT IMPLEMENTASI SKRIP & PENJELASAN MEDIAN 0.8450

### 3.1 Audit Kode Skrip Pembanding (`scripts/compare_three_approaches.py`)
Pemeriksaan baris 71–77 mengungkap kode berikut:
```python
vals_c = vals_a.copy()
is_clipped = (vals_c == 1.0)
vals_c[is_clipped] = 0.8450 # baseline fisik kanopi lebat
vals_c = vals_c[vals_c > -1.0] # buang air murni -1.0
```

### 3.2 Temuan & Evaluasi Kritis:
1. **Penyebab Median 0.8450:**
   Pada bulan Maret sampai Agustus, jumlah piksel yang bernilai `1.0000` adalah antara **$50,39\%$ hingga $81,56\%$** dari total data.
   Ketika skrip menetapkan seluruh piksel yang ter-clip tersebut menjadi `0.8450`, maka lebih dari separuh populasi data memiliki nilai tepat `0.8450`.
   Akibatnya, nilai persentil ke-50 (median) otomatis jatuh tepat pada angka **`0.8450`**!
2. **Kelemahan Metodologis:**
   Kode di atas adalah penyederhanaan komparasi (*heuristic placeholder*), dan **BUKAN** perhitungan NDVI per-piksel yang sebenarnya dari formula spektral:
   $$\text{NDVI} = \frac{\rho_{NIR} - 0.015}{\rho_{NIR} + 0.015}$$
3. **Pengujian Formula Piksel-per-Piksel Riil (Scene 27 Juli 2026):**
   Ketika formula per-piksel sebenarnya dijalankan pada data riil Band 4 dan Band 8 (`scripts/sensitivity_analysis_floors.py`):
   - Nilai Minimum: `-0.9868`
   - Persentil 25 (P25): `0.8281`
   - **Median Sebenarnya (P50): `0.8877`**
   - Rata-rata (Mean): `0.8262`
   - Persentil 75 (P75): `0.9035`
   - Nilai Maksimum: `0.9985`
   Hasil uji nyata membuktikan bahwa nilai median yang sebenarnya dari formula floor $0,015$ adalah **$0,8877$**, bukan $0,8450$.

---

## 4. AUDIT KONSISTENSI JUMLAH PIKSEL

Terkait perbedaan jumlah piksel antara Pendekatan A dan Pendekatan C pada laporan sebelumnya:

### Tabel 1. Rekonsiliasi Perbedaan Jumlah Piksel Antara Pendekatan A dan C

| Bulan Pemantauan | Piksel Valid Pendekatan A | Piksel Valid Pendekatan C | Selisih (A - C) | Jumlah Piksel NDVI == -1.0000 di Data A | Keterangan Rekonsiliasi |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **2026-03** | 2.189 | 2.128 | **-61 piksel** | **61 piksel** | Selisih 100% adalah piksel air murni ($NDVI = -1.0$) |
| **2026-04** | 2.364 | 2.285 | **-79 piksel** | **79 piksel** | Selisih 100% adalah piksel air murni ($NDVI = -1.0$) |
| **2026-05** | 1.655 | 1.638 | **-17 piksel** | **17 piksel** | Selisih 100% adalah piksel air murni ($NDVI = -1.0$) |
| **2026-06** | 6.396 | 6.358 | **-38 piksel** | **38 piksel** | Selisih 100% adalah piksel air murni ($NDVI = -1.0$) |
| **2026-07** | 7.816 | 7.816 | **0 piksel** | **0 piksel** | Selisih 0 karena tidak ada piksel $-1.0$ di Juli |
| **2026-08** | 9.343 | 9.322 | **-21 piksel** | **21 piksel** | Selisih 100% adalah piksel air murni ($NDVI = -1.0$) |
| **2026-09** | 11.168 | 11.073 | **-95 piksel** | **95 piksel** | Selisih 100% adalah piksel air murni ($NDVI = -1.0$) |

### Evaluasi Kritis:
- Klaim pada laporan sebelumnya yang menyatakan "retensi 100% kanopi mangrove" adalah **tidak presisi secara redaksional**.
- Yang sebenarnya terjadi adalah: Pendekatan C mempertahankan $100\%$ piksel vegetasi ter-clip ($NDVI = 1.0000$), namun **mengeluarkan piksel air murni ($NDVI = -1.0000$)** melalui filter `vals_c > -1.0`.
- Seluruh selisih angka piksel kini telah terbukti dan terdokumentasi secara eksak.

---

## 5. UJI SENSITIVITAS AMBANG FLOOR (0.005, 0.010, 0.015, 0.020, 0.030)

Dilakukan eksperimen sensitivitas langsung pada citra bebas awan scene `S2C_48MWU_20260727_0_L2A` di dalam batas mangrove Pasir Sakti ($28.033\text{ piksel vegetasi teramati}$):

### Tabel 2. Hasil Uji Sensitivitas Nilai Ambang Floor Terhadap Statistik NDVI

| Skenario Pengujian | Nilai Floor ($\rho_{Red}$) | Piksel Terdampak | % Terdampak | Min NDVI | Max NDVI | Mean NDVI | **Median NDVI** | Std Dev | P25 | P75 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Metode A (Clipping Asli)** | N/A (clip) | 26.290 | 93,78% | -0,3632 | 1,0000 | 0,9785 | **1,0000** | 0,1216 | 1,0000 | 1,0000 |
| **Metode B (Eksklusi Ketat)** | 0,0000 (Dibuang) | 26.817 | 95,66% | -0,3632 | 0,9985 | 0,5133 | **0,5820** | 0,3289 | 0,1794 | 0,7941 |
| **Eksperimen Floor 1** | **0,005** | 26.814 | 95,65% | -0,3632 | 0,9985 | 0,9238 | **0,9610** | 0,1246 | 0,9382 | 0,9667 |
| **Eksperimen Floor 2** | **0,010** | 26.814 | 95,65% | -0,9802 | 0,9985 | 0,8717 | **0,9235** | 0,1519 | 0,8805 | 0,9346 |
| **Eksperimen Floor 3** | **0,015** | 26.814 | 95,65% | -0,9868 | 0,9985 | 0,8262 | **0,8877** | 0,1658 | 0,8281 | 0,9035 |
| **Eksperimen Floor 4** | **0,020** | 26.814 | 95,65% | -0,9901 | 0,9985 | 0,7840 | **0,8532** | 0,1785 | 0,7784 | 0,8734 |
| **Eksperimen Floor 5** | **0,030** | 26.814 | 95,65% | -0,9934 | 0,9985 | 0,7074 | **0,7882** | 0,1998 | 0,6898 | 0,8163 |

```mermaid
xychart-beta
    title "Sensitivitas Median NDVI Terhadap Pemilihan Ambang Floor Red"
    x-axis ["Floor 0.005", "Floor 0.010", "Floor 0.015", "Floor 0.020", "Floor 0.030"]
    y-axis "Median NDVI" 0.70 --> 1.00
    line [0.9610, 0.9235, 0.8877, 0.8532, 0.7882]
```

### Kesimpulan Eksperimen Sensitivitas:
1. **Korelasi Terbalik Sempurna:** Terdapat hubungan linier negatif yang sangat kuat antara nilai floor yang dipilih dengan median NDVI yang dihasilkan.
2. **Ketiadaan Pembuktian Fisik:** Eksperimen ini membuktikan bahwa nilai median $0,8877$ (pada floor 0.015) atau $0,8532$ (pada floor 0.020) **BUKAN bukti bahwa kanopi mangrove Pasir Sakti benar-benar memiliki nilai tersebut**, melainkan murni konsekuensi aritmetika dari pemilihan nilai floor.
3. Oleh karena itu, menerapkan salah satu nilai floor tanpa pengukuran spektrometri lapangan langsung (*in-situ spectroradiometer measurement*) adalah tindakan yang rawan diperdebatkan secara metodologis.

---

## 6. EVALUASI ALTERNATIF TANPA MANIPULASI REFLEKTANSI

Memperhatikan catatan pengguna bahwa **"Jangan mengubah nilai reflektansi hanya demi mempertahankan jumlah piksel"**, dievaluasi alternatif murni tanpa manipulasi spektral:

### 6.1 Uji Indeks Alternatif pada Data Citra Riil (Scene 27 Juli 2026)
Pengujian langsung terhadap saluran spektral lain pada scene `S2C_48MWU_20260727_0_L2A` menghasilkan temuan empiris penting:
- **Saluran Green (Band 3, 560 nm):**
  Ternyata prosesor atmosfer Sen2Cor juga mengalami over-subtraction pada spektrum hijau di pesisir:
  $\rho_{Green}$ memiliki median $-0,0217$, dan sebanyak **$93,16\%$ piksel bernilai $\le 0$**.
  Akibatnya, indeks **GNDVI (Green NDVI)** juga mengalami eksklusi masif (hanya tersisa $6,82\%$ piksel valid).
- **Indeks SAVI (Soil Adjusted Vegetation Index, L=0.5):**
  $$\text{SAVI} = \frac{\rho_{NIR} - \rho_{Red}}{\rho_{NIR} + \rho_{Red} + L} \times (1 + L)$$
  - **Piksel Valid Teramati:** **28.033 dari 28.033 piksel (100,00% Lolos Validasi!)**.
  - **Piksel Ter-clip:** **0 piksel (0,00%)**.
  - **Statistik Spektral:**
    - Minimum: `-0.0605`
    - Rata-rata (Mean): `0.5864`
    - **Median SAVI:** **`0.6681`**
    - Maksimum: `0.8074`
  - **Keunggulan Matematis SAVI:** Penambahan konstanta penyesuaian latar $L = 0,5$ pada penyebut ($\rho_{NIR} + \rho_{Red} + 0,5 \approx 0,57 > 0$) mencegah penyebut runtuh mendekati nol. Rasio tidak pernah meledak melampaui 1.0, sehingga **100% informasi kanopi mangrove dipertahankan tanpa memanipulasi nilai reflektansi satu piksel pun!**

### 6.2 Opsi Pelaporan Transparan NDVI Murni (Benchmark Kemarau September 2026)
Jika regulasi kehutanan (Perdirjen BPDASHL P.3/2018 atau SNI 7717:2020) mewajibkan penggunaan NDVI murni:
- Tidak melakukan manipulasi floor pada pita Red.
- Mengeksklusi piksel $\rho_{Red} \le 0$ secara transparan pada bulan basah.
- Mengakui keterbatasan data satelit Sentinel-2 L2A Sen2Cor pada bulan basah/lembab (Maret–Agustus) di mana over-koreksi aerosol di pesisir menyebabkan kanopi lebat tereksklusi.
- Menetapkan **September 2026** sebagai **Bulan Acuan Utama (*Primary Benchmark Month*)** untuk penetapan zonasi kesehatan mangrove dan prioritas lokasi tanam KTH. Pada September 2026, sebanyak **$89,09\%$ kawasan mangrove ($9.950\text{ piksel} / 99,50\text{ Ha}$)** teramati secara valid dengan nilai median alami **$0,8597$** tanpa intervensi data apa pun.

---

## 7. REKOMENDASI METODOLOGIS AKHIR

Menimbang keabsahan ilmiah, kejujuran data, dan tujuan proyek pemantauan KTH Pasir Sakti:

### Rekomendasi Terpilih:
1. **Tinggalkan Pendekatan C (Dark Target Floor 0.015):** Karena terbukti secara eksperimental bahwa nilai median yang dihasilkan murni akibat *parameter tuning*, bukan representasi kepastian fisik.
2. **Pilihan Metodologi Ilmiah Terbuka bagi Pengguna:**
   - **Pilihan 1 (NDVI Murni Transparan dengan Benchmark September 2026):**
     Mempertahankan formula baku NDVI tanpa intervensi data. Melaporkan keterbatasan cakupan bulan basah secara jujur, dan menggunakan September 2026 sebagai peta rujukan utama kesehatan mangrove Pasir Sakti.
   - **Pilihan 2 (Indeks SAVI L=0.5):**
     Menggunakan SAVI sebagai indeks vegetasi yang secara teori dirancang untuk mengoreksi gangguan latar belakang basah/tanah pada kanopi, mempertahankan 100% data, dan bebas dari masalah matematika rasio meledak.

---

*Laporan audit validitas ilmiah ini selesai disusun dan disimpan di root direktori serta folder docs/ untuk evaluasi dan keputusan final pengguna.*
