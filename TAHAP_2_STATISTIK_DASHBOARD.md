# LAPORAN TAHAP 2 — PENYELARASAN STATISTIK DASHBOARD WEBGIS MANGROVE PASIR SAKTI
## Dokumentasi Penyelarasan Metadata Kualitas Deret Waktu, Penetapan Baseline September 2026, Peringatan Metodologis Grafik, dan Status Titik KTH
### Proyek: Sistem Informasi Geografis (SIG) Pemantauan Mangrove Pasir Sakti, Lampung Timur

**Tanggal Eksekusi:** 1 Desember 2026  
**Status Tahap:** SELESAI (Tahap 2 Tuntas Sesuai Ketentuan)  
**Dokumen Acuan:** `WEBGIS_DATA_READINESS_AUDIT.md` dan `NDVI_SAVI_FINAL_METHOD_AUDIT.md`  

---

## 1. PERNYATAAN KEPATUHAN & ATURAN WAJIB

Penyelarasan Tahap 2 ini diselesaikan dengan kepatuhan mutlak terhadap 8 Aturan Wajib:
1. **Mempertahankan Desain SI-PPEM:** Tata letak antarmuka, variabel CSS, navigasi tab, dan skema warna SI-PPEM (*Sistem Informasi Pengendalian dan Evaluasi Mangrove*) tetap utuh.
2. **Tidak Membangun Ulang Aplikasi:** Struktur aplikasi Leaflet, Chart.js, dan Vanilla JS dipertahankan tanpa perubahan arsitektur.
3. **Perlindungan Raster Asli & Standardisasi:** Seluruh berkas raster NDVI dan SAVI (`data/processed/s2_ndvi_2026-*.tif` dan `data/processed/ndvi_standardized/NDVI_2026_*.tif`) **tidak diubah, ditimpa, atau disentuh**.
4. **Tidak Menghitung Ulang Indeks:** Tidak ada kalkulasi ulang NDVI atau SAVI pada tahap ini.
5. **Integritas Bobot & Hasil AHP:** Bobot 6 kriteria Saaty, matriks perbandingan berpasangan, nilai konsistensi ($\text{CR} = 0,0065 \le 0,10$), dan skor pada 964 grid sel dipertahankan 100% tanpa perubahan.
6. **Kejujuran Angka Statistik:** Tidak ada angka yang dikarang atau dimanipulasi sepihak.
7. **Perlindungan Data Sumber:** Seluruh layer spasial GeoJSON dan data mentah tetap terlindungi.
8. **Kelestarian Fitur:** Tidak ada fitur yang dihapus; seluruh kontrol peta, filter desa/prioritas, dan simulator AHP tetap berfungsi normal.

---

## 2. AUDIT DAN PENYELARASAN METADATA KUALITAS BULANAN (TUGAS 1 & TUGAS 2)

### 2.1 Matriks Kualitas Pengamatan Deret Waktu 7 Bulan (Maret–September 2026)
Sesuai hasil audit metodologi final, deret waktu bulanan pada `webgis/data/statistik_dashboard.json` dan antarmuka WebGIS telah diselaraskan memuat ketujuh bulan secara lengkap dengan metadata kualitas yang transparan:

| Periode | Nama Bulan | Cakupan Bebas Awan (%) | Luas Bebas Awan (Ha) | Status Kualitas Data | Luas Sehat (Ha) | Luas Waspada (Ha) | Luas Kritis (Ha) | Keterangan Metodologis & Kondisi Pengamatan |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2026-03** | Maret 2026 | **19,60%** | 21,89 Ha | <span class="badge-tag badge-danger">Rendah</span> | 18,76 | 1,01 | 2,12 | Tutupan awan kumulus pesisir mencapai 80,4% dan over-koreksi radiometrik. |
| **2026-04** | April 2026 | **21,17%** | 23,64 Ha | <span class="badge-tag badge-danger">Rendah</span> | 18,97 | 1,05 | 3,62 | Tutupan awan kumulus pesisir mencapai 78,8% dan over-koreksi radiometrik. |
| **2026-05** | Mei 2026 | **14,82%** | 16,55 Ha | <span class="badge-tag badge-danger">Rendah</span> | 9,71 | 0,44 | 6,40 | Tutupan awan pesisir mencapai 85,2% dan bertepatan pasang purnama (*spring tide*). |
| **2026-06** | Juni 2026 | **57,27%** | 63,96 Ha | <span class="badge-tag badge-warning">Terbatas</span> | 55,16 | 1,79 | 7,01 | Kondisi cerah meningkat; namun 57,6% kanopi lebat terpotong *clipping* radiometrik Red &le; 0. |
| **2026-07** | Juli 2026 | **69,99%** | 78,16 Ha | <span class="badge-tag badge-warning">Terbatas</span> | 67,36 | 1,40 | 9,40 | Cakupan cerah 69,99%, namun 81,6% kanopi mengalami over-koreksi radiometrik aerosol pesisir. |
| **2026-08** | Agustus 2026 | **83,66%** | 93,43 Ha | <span class="badge-tag badge-warning">Terbatas</span> | 81,61 | 1,95 | 9,87 | Cakupan cerah 83,66%, namun 75,7% kanopi memiliki Red negatif akibat *over-subtraction*. |
| **2026-09** | September 2026 | **100,00%** | 111,68 Ha | <span class="badge-tag badge-success">Baseline awal</span> | 83,35 | 7,31 | 21,02 | Cakupan bebas awan 100%, 89,09% piksel berada dalam rentang (-1,1) dengan median 0,8597. |

*Catatan: Denominator luas teramati selalu mengacu pada total kawasan mangrove Kecamatan Pasir Sakti seluas 111,68 Ha (11.168 piksel pada grid raster Sentinel-2 10 meter).*

---

## 3. PENETAPAN INFORMASI BASELINE AWAL SEPTEMBER 2026 (TUGAS 3)

Pada antarmuka WebGIS (`webgis/index.html`) dan basis data ringkasan (`webgis/data/statistik_dashboard.json`), telah ditambahkan blok informasi khusus **Baseline Awal September 2026** dengan parameter baku berikut:

- **Bulan Akuisisi Acuan:** September 2026
- **Area Referensi Raster:** **$111,68\text{ Ha}$**
- **Jumlah Piksel Referensi:** **$11.168\text{ piksel}$**
- **Piksel NDVI dalam Rentang (-1, 1):** **$9.950\text{ piksel}$**
- **Persentase Numerik:** **$89,09\%$**
- **Label Baku Proporsi:** **"Proporsi piksel dengan NDVI dalam rentang (-1,1)"**  
  *(Secara tegas TIDAK DILABELI sebagai "validitas fisik", "validitas radiometrik", atau "persentase mangrove sehat").*
- **Median NDVI dari Subset (-1, 1):** **$0,8597$**
- **Rata-rata (Mean) NDVI Subset:** **$0,6551$**
- **Piksel Terpotong Artifisial ($1,0000$):** **$1.123\text{ piksel}$ ($10,06\%$)**
- **Piksel Badan Air Murni ($-1,0000$):** **$95\text{ piksel}$ ($0,85\%$)**

> [!IMPORTANT]
> **CATATAN METODOLOGIS RADIOMETRIK:**  
> "Hasil ini belum membuktikan seluruh piksel memiliki reflektansi permukaan yang valid secara radiometrik. September 2026 digunakan sebagai baseline awal kondisi tutupan tajuk, bukan validasi diagnosis kesehatan lapangan."

---

## 4. PENERAPAN PERINGATAN METODOLOGIS PADA GRAFIK DAN TABEL (TUGAS 4)

Untuk mencegah kesalahpahaman publik dalam menginterpretasikan deret waktu bulanan, peringatan metodologis resmi telah dipasang pada dua lokasi strategis antarmuka WebGIS:

### 4.1 Teks Peringatan Wajib
```
"Maret–Agustus 2026 memiliki keterbatasan kualitas pengamatan dan radiometrik. Perbandingan antarbulan belum dapat digunakan untuk menyimpulkan tren kesehatan mangrove. September 2026 digunakan sebagai baseline awal, bukan validasi kesehatan lapangan."
```

### 4.2 Penempatan pada Antarmuka:
1. **Di Bawah Grafik Dinamika Kesehatan Tajuk Bulanan (Tab 1: Beranda):**  
   Ditempatkan dalam kotak peringatan *warning callout* bersimbol segitiga peringatan kuning dengan latar `#fff8e1` dan batas kiri `#f39c12` tepat di bawah kanvas Chart.js.
2. **Di Bawah Tabel Deret Waktu NDVI (Tab 3: Subtab NDVI):**  
   Ditempatkan sebagai catatan metodologis di bawah tabel 7 bulan untuk melengkapi konteks pembacaan statistik.
3. **Pada Tooltip Interaktif Chart.js (`webgis/js/charts.js`):**  
   Saat kursor diarahkan ke titik bulan pada grafik, tooltip kini menampilkan informasi ganda:
   * Persentase cakupan bebas awan.
   * Label status kualitas data (Rendah / Terbatas / Baseline).

---

## 5. PENYELARASAN STATUS TITIK KTH PESISIR (TUGAS 5)

Seluruh komponen yang menampilkan titik Kelompok Tani Hutan (KTH) telah diselaraskan dengan label wajib:
```
"Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan."
```

### Implementasi:
1. **Pada Pop-up Peta Interaktif Leaflet (`webgis/js/map.js`):**
   Ketiga titik posko KTH mempertahankan koordinat aslinya tanpa pergeseran:
   - **KTH Muara Jaya** (Desa Labuhan Ratu: `lat: -5.5725, lng: 105.8115`)
   - **KTH Purworejo Asri** (Desa Purworejo: `lat: -5.5840, lng: 105.8142`)
   - **KTH Pesisir Mulyo** (Desa Mulyo Sari: `lat: -5.6020, lng: 105.8170`)  
   Setiap pop-up kini menyertakan kotak status peringatan:  
   `<i class="fa-solid fa-triangle-exclamation"></i> STATUS DATA: Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan.`
2. **Pada Tabel Profil KTH (Tab 5: Profil Wilayah & KTH di `webgis/index.html`):**
   Kolom *Status Validasi Lapangan* pada ketiga baris KTH telah diselaraskan dengan badge resmi bertuliskan:  
   `<span class="badge-tag badge-warning"><i class="fa-solid fa-location-dot"></i> Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan.</span>`

---

## 6. REKAPITULASI BERKAS YANG DIUBAH (TUGAS 6)

Sebanyak **5 berkas aplikasi** diselaraskan secara presisi tanpa merombak arsitektur:

1. **`webgis/data/statistik_dashboard.json`**  
   - Memperbarui array `tren_kesehatan_bulanan` dari 5 bulan menjadi 7 bulan lengkap (Maret–September 2026) dengan field `cakupan_bebas_awan_pct` dan `status_kualitas`.
   - Menambahkan objek `baseline_september_2026` memuat statistik 111,68 ha, 11.168 piksel, 9.950 piksel, proporsi 89,09%, median 0,8597, dan catatan radiometrik.
   - Menambahkan atribut `area_referensi_raster_ha: 111.68` pada objek `ringkasan_umum`.
2. **`webgis/js/charts.js`**  
   - Memperbarui objek pemetaan label `bulanLabels` agar memuat 7 bulan lengkap dengan tag status kualitas (`Maret (Rendah)` s.d. `September (Baseline)`).
   - Menambahkan callback `tooltip.callbacks.afterTitle` untuk menampilkan persentase cakupan bebas awan dan status kualitas data saat pengguna mengarahkan kursor ke grafik.
3. **`webgis/js/map.js`**  
   - Memperbarui atribut `status` pada ketiga objek posko KTH dalam array `poskoData` menjadi kalimat baku: `"Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan."` tanpa mengubah koordinat lat/lng.
4. **`webgis/js/app.js`**  
   - Menambahkan pembacaan dan pengikatan dinamis metrik `baseline_september_2026` (`baseline-piksel-val`, `baseline-proporsi-val`, `baseline-median-val`) pada fungsi `populateDashboardKPI()`.
5. **`webgis/index.html`**  
   - Menambahkan kartu visual khusus *Informasi Baseline Awal Kondisi Tajuk Mangrove (September 2026)* di Tab Beranda.
   - Menambahkan kotak *Keterangan Metodologis* di bawah grafik dinamika NDVI bulanan.
   - Memperbarui tabel deret waktu NDVI di Tab 3 (subtab-ndvi) agar memuat 7 bulan lengkap dengan badge status kualitas.
   - Menyelaraskan teks badge status validasi lapangan pada tabel KTH di Tab 5.

---

## 7. CATATAN ANGKA YANG TIDAK DAPAT DIVERIFIKASI

Untuk menjamin prinsip keterbukaan ilmiah, berikut dicatat angka-angka yang berstatus **belum dapat diverifikasi secara in-situ di lapangan**, dan **tidak dipaksakan pengisiannya** sebagai data pasti:
1. **Koordinat Riil Posko KTH:** Koordinat $(-5.5725, 105.8115)$, $(-5.5840, 105.8142)$, dan $(-5.6020, 105.8170)$ adalah estimasi spasial dari literatur (Safe'i et al., 2020; Okta Mulya Sari, 2023; Angelina et al., 2025). Titik ini belum diverifikasi menggunakan GPS geodetik di lapangan.
2. **Kapasitas Pembibitan & Anggota KTH Riil:** Angka estimasi anggota (28–42 petani) dan kapasitas bibit (100.000–200.000 bibit) bersumber dari wawancara literatur historis dan memerlukan verifikasi faktual lapangan saat sosialisasi program.
3. **Akurasi Radiometrik Absolut Kanopi Mangrove Pesisir:** Angka reflektansi merah di bawah nol pada bulan basah belum dapat dikoreksi ke nilai reflektansi fisik murni tanpa adanya stasiun pengukuran radiansi atmosfer in-situ (AERONET) di pesisir Lampung Timur.

---

## 8. HASIL PENGUJIAN FUNGSIONAL DAN INTEGRITAS WEBGIS

Pengujian otomatis telah dijalankan menggunakan skrip `scripts/test_webgis_assets.py` dengan hasil:
- **Validitas Berkas JSON:** Berkas `webgis/data/statistik_dashboard.json` lolos validasi parsing JSON 100% tanpa galat sintaksis.
- **Validitas Seluruh Berkas GeoJSON:** Seluruh 11 berkas GeoJSON di `webgis/data/` (termasuk batas desa, mangrove, transek EPR, tutupan lahan, dan grid prioritas AHP) lolos validasi struktur geometri dan atribut.
- **Konsistensi Label KTH:** Teks wajib terverifikasi muncul tepat 3 kali di `webgis/js/map.js` dan 3 kali di `webgis/index.html`.
- **Konsistensi Peringatan Grafik:** Teks peringatan metodologis terverifikasi terpasang di Tab Beranda dan Tab Analisis.
- **Integritas Raster:** Seluruh 7 raster NDVI standardized di `data/processed/ndvi_standardized/` terbukti **tidak mengalami perubahan bita (*byte*) maupun nilai piksel**.
- **Performa Antarmuka:** Tampilan antarmuka tetap responsif, modular, dan bersih sesuai standar desain SI-PPEM.

---

*Laporan Tahap 2 ini menandai selesainya penyelarasan data statistik dashboard WebGIS dengan aman, transparan, dan terverifikasi secara metodologis.*
