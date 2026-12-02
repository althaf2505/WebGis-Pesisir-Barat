# DOKUMENTASI METODOLOGIS VALIDASI INDEKS VEGETASI (NDVI)
**Pemantauan Kondisi Kanopi Mangrove Kecamatan Pasir Sakti, Lampung Timur**

## 1. Landasan Teori dan Karakteristik Indeks
Indeks Vegetasi Selisih Ternormalisasi (*Normalized Difference Vegetation Index* / NDVI) dihitung dari kanal Spektrometer Pencitra Multispektral (*MultiSpectral Instrument* / MSI) satelit Sentinel-2 L2A:

$$\text{NDVI} = \frac{\text{B8 (Near Infrared 842 nm)} - \text{B4 (Red 665 nm)}}{\text{B8 (NIR)} + \text{B4 (Red)}}$$

- **Koreksi Atmosfer**: Data yang digunakan telah terkoreksi secara radiometrik dan atmosferik menjadi pantulan permukaan dasar atmosfer (*Bottom-Of-Atmosphere* / BOA Surface Reflectance).
- **Resolusi Spasial**: 10 meter x 10 meter (1 piksel = 100 m² = 0,01 ha).
- **Proyeksi Geospasial**: WGS 84 / UTM Zone 48S (EPSG:32748).

---

## 2. Ambang Batas Klasifikasi (Berdasarkan Literatur)
Klasifikasi kondisi kerapatan kanopi vegetasi mangrove menggunakan rujukan penelitian **Okta Mulya Sari (2023)** dan **Safe'i et al. (2020)** di pesisir Kabupaten Lampung Timur:

1. **Kelas 3 — Sehat / Kerapatan Tinggi (NDVI ≥ 0,55)**:
   Kanopi vegetasi mangrove lebat, penutupan tajuk rapat (> 70%), pantulan inframerah dekat kuat menandakan struktur sel mesofil daun aktif berfotosintesis.
2. **Kelas 2 — Waspada / Kerapatan Sedang (0,35 ≤ NDVI < 0,55)**:
   Kanopi terbuka atau sedang (penutupan tajuk 50–70%), vegetasi mengalami gangguan parsial, atau tegakan bibit muda hasil penanaman baru.
3. **Kelas 1 — Kritis / Kerapatan Rendah / Tertekan (NDVI < 0,35)**:
   Kanopi jarang (< 50%), kerusakan tegakan mangrove akibat abrasi, genangan air berlebih saat pasang, atau alih fungsi tambak.

> [!IMPORTANT]
> **PERINGATAN METODOLOGIS**:
> Nilai NDVI adalah pengukuran proksi biofisik tutupan daun (kehijauan/indeks kehijauan tajuk) dari pantulan spektral satelit, dan **BUKAN PENGUKURAN LANGSUNG KESEHATAN EKOSISTEM HUTAN**. Ambang batas ini merupakan klasifikasi berbasis literatur dan bukan pengganti validasi lapangan langsung (*ground-truthing* via hemispherical canopy photography atau densiometer).

---

## 3. Faktor Pengaruh Spektral dan Pembatasan Analisis
1. **Pengaruh Pasang Surut Air Laut**:
   Air memiliki daya serap inframerah dekat (NIR) yang sangat tinggi. Saat citra satelit diakuisisi pada kondisi air pasang tinggi (*high tide*), genangan air di bawah lantai hutan mangrove menyerap sebagian energi NIR sehingga menurunkan nilai NDVI hingga 0,05–0,15 poin tanpa berarti pohon mengalami kematian.
2. **Pengaruh Musim dan Tutupan Awan**:
   - Periode **Maret – Mei 2026** (akhir musim penghujan/peralihan) memiliki tutupan awan kumulus pesisir tinggi, menghasilkan cakupan piksel bebas awan yang rendah (15%–19%).
   - Periode **Juni – September 2026** (musim kemarau) menghasilkan kualitas data terbaik dengan cakupan bebas awan 60% hingga 100% (September).
3. **Penanganan Data Rusak**:
   Citra bulan Oktober 2026 mengalami kegagalan unduhan jaringan COG dari AWS STAC (0 piksel valid). Sesuai prinsip integritas ilmiah, berkas tersebut **DIKARANTINA** dan tidak dimasukkan ke dalam rangkaian analisis deret waktu.
