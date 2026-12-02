# AUDIT TEKNIS FUNGSI SIG WEBGIS MANGROVE PASIR SAKTI (TAHAP 1)

**Proyek:** Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS  
**Tanggal Audit:** 2 Desember 2026  
**Fokus Audit:** Aspek 1 — Fungsi SIG (**Bobot 40 Poin**) & Kesiapan Infrastruktur Backend/PostgreSQL-PostGIS  
**Dasar Acuan:** Inspeksi langsung kode di `webgis/`, `scripts/`, `data/`, dan lingkungan runtime lokal.

---

## 1. RINGKASAN STATUS FUNGSI SIG (40 POIN)

| Sub-Komponen Fungsi SIG | Bobot | Status Saat Ini | Ringkasan Temuan |
|---|---:|---|---|
| **1.1 Peta Dasar, Layer, Legenda, & Popup** | **10** | **TERPENUHI** *(Perlu 1 sinkronisasi minor)* | Leaflet v1.9.4 aktif dengan 3 basemap bebas watermark, 14 kontrol layer dalam 5 grup, preset P2–P6, skala grafis, koordinat kursor, legenda collapsible, filter atribut desa/prioritas, serta Simulator AHP Saaty (`269 / 676 / 19 ha`). **Catatan:** Popup 3 titik KTH di `webgis/js/map.js` belum mencantumkan hasil audit Point-in-Polygon (bahwa titik indikatif Purworejo & Mulyo Sari jatuh di luar poligon desa Pasir Sakti / di wilayah Kec. Sragi). |
| **1.2 Data Dinamis (CRUD Terhubung Database)** | **15** | **BELUM TERPENUHI** | Belum ada backend REST API, belum ada PostgreSQL+PostGIS aktif, belum ada UI form Create/Read/Update/Delete melalui web, serta belum ada autentikasi/pengamanan endpoint `POST/PUT/DELETE`. |
| **1.3 Analisis & Query Spasial Interaktif** | **15** | **TERPENUHI SEBAGIAN** | Filter desa & prioritas saat ini berjalan di browser berbasis properti teks JavaScript (`f.properties.desa === villageName`), bukan query geometri spasial di PostGIS (`ST_Intersects`, `ST_Within`, `ST_DWithin`, `ST_Buffer` dalam proyeksi metrik `EPSG:32748`). |

---

## 2. AUDIT SUB-KOMPONEN 1.1 — PETA DASAR, LAYER, LEGENDA, POPUP, & SIMULATOR (10 POIN)

Pemeriksaan kode pada `webgis/index.html`, `webgis/js/map.js`, `webgis/js/ahp_simulator.js`, `webgis/js/charts.js`, dan `webgis/js/app.js`:

1. **Basemap (`webgis/js/map.js`):**
   - Tersedia 3 pilihan basemap fungsional tanpa watermark API key:
     * `Esri Light Gray` (`World_Light_Gray_Base/MapServer/tile`)
     * `OpenStreetMap` (`tile.openstreetmap.org`)
     * `Esri World Imagery` (`World_Imagery/MapServer/tile`)
2. **Layer Control & Layer Grouping (`webgis/index.html` & `map.js`):**
   - Tersedia 14 layer aktif/toggleable dalam 5 grup dengan custom Leaflet `pane` z-ordering (`paneBaseAdmin` 310 s.d. `paneProportional` 370):
     * Grup 01 Administrasi (P1): `batasKec`, `batasDesa`, `batasAoi`
     * Grup 02 Kesehatan & Tutupan (P2): `kesehatanP2`, `mangroveEsa`, `mangroveGmw`, `tutupanLahan` (lazy-loaded dengan indikator loading)
     * Grup 03 Pantai & Indikator Desa (P3/P5/P6): `transekEpr`, `p5Koroplet`, `p6SimbolKritis`
     * Grup 04 Prioritas Tanam KTH (P4): `prioritasAhp`, `poskoKth`
     * Grup 05 Data Dasar OSM: `sungaiMuara`, `jaringanJalan`
   - Tersedia tombol preset cepat Peta Tematik (`Terpadu`, `P2 Kesehatan`, `P3 DSAS`, `P4 Prioritas`, `P5 % Sehat`, `P6 Kritis`), slider opacity, dan tombol reset tampilan (`Luas Kecamatan`, `Koridor Pesisir`, `Reset Semua Filter & Zoom`).
3. **Legenda & Popup (`map.js` & `index.html`):**
   - Legenda mengambang (*collapsible*) sesuai simbologi P2, P3, P4, P5, P6, dan Posko KTH.
   - Seluruh layer utama memiliki popup atribut informatif, termasuk catatan keterbatasan 58 transek tengah (`Belum Terverifikasi Lapangan`), catatan *canopy density proxy* pada P2, dan catatan *silvofishery* 20%–30% pada grid P4.
   - **Temuan Perbaikan Popup KTH:** Popup `poskoKth` (`map.js` baris 408–462) sudah memiliki badge `"Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan."`, namun belum memperingatkan pengguna bahwa hasil uji *Point-in-Polygon* untuk koordinat indikatif **KTH Purworejo Asri** dan **KTH Pesisir Mulyo** berada di luar poligon desa klaim (masuk wilayah Kec. Sragi).
4. **Filter & Simulator AHP (`ahp_simulator.js`):**
   - Simulator AHP berjalan real-time pada 964 grid (`CR = 0,0065`), default bobot Saaty menghasilkan **269 ha Tinggi / 676 ha Sedang / 19 ha Rendah / 2.697.508 bibit** + 4 skenario uji sensitivitas.
5. **Responsivitas:**
   - Grid CSS responsif (`1024px` & `768px` breakpoint), `nav-link` wrap bersih tanpa scrollbar horizontal.

---

## 3. AUDIT SUB-KOMPONEN 1.2 — CRUD DATA DINAMIS & EVALUASI POSTGRESQL / POSTGIS LOKAL (15 POIN)

### A. Status Aplikasi Saat Ini
- **Backend Server:** **TIDAK ADA** (`0` file server API di workspace; aplikasi dijalankan statis melalui `python -m http.server 8080 --directory webgis`).
- **Endpoint API:** **TIDAK ADA** (`POST`, `GET`, `PUT`, `DELETE` belum tersedia).
- **UI CRUD:** **TIDAK ADA** form tambah/ubah/hapus maupun tombol klik peta untuk input titik baru di `webgis/index.html`.
- **Skema Template yang Sudah Tersedia (`data/templates/template_digitasi.gpkg`):**
  Sudah tersedia 5 layer skema kosong (`0 rows`) di `EPSG:32748` yang menjadi acuan resmi domain proyek:
  1. `titik_penanaman` (`id_objek`, `desa`, `jenis_mangrove`, `jumlah_bibit`, `tanggal`, `tahun_data`, `sumber_digitasi`, `keterangan`)
  2. `titik_validasi` (`id_titik`, `desa`, `kelas_lapangan`, `persen_kanopi`, `tanggal_survei`, `kode_foto_vegetasi`, `tahun_data`, `sumber`, `catatan`)
  3. `titik_abrasi` (`id_objek`, `desa`, `tingkat_abrasi`, `estimasi_mundur_m`, `tanggal`, `tahun_data`, `sumber_digitasi`, `keterangan`)
  4. `area_rehabilitasi` (`MULTIPOLYGON`, `id_objek`, `desa`, `status_tumbuh`, `luas_ha`, `tahun_tanam`, `tahun_data`, `sumber_digitasi`, `keterangan`)
  5. `pembibitan_basecamp_kth` (`id_kth`, `nama_kelompok`, `desa`, `kapasitas_bibit`, `jenis_bibit`, `tahun_data`, `sumber_digitasi`, `keterangan`)

### B. Evaluasi Teknis PostgreSQL & PostGIS Lokal
Pemeriksaan langsung dilakukan terhadap sistem Windows lokal pada tanggal 2 Desember 2026:

| Komponen | Hasil Pemeriksaan Empiris | Status Kesiapan |
|---|---|---|
| **Binary PostgreSQL** | Terpasang di `C:\laragon\bin\postgresql\postgresql-14.5-1\bin\` (`psql.exe`, `pg_isready.exe` ada). | Ada biner dasar |
| **Service / Proses PostgreSQL** | `pg_isready -h localhost -p 5432` mengembalikan kode `2 (no response)`. Tidak ada proses `postgres.exe` aktif di `tasklist` dan tidak ada Windows Service PostgreSQL terdaftar. | **BELUM BERJALAN** |
| **Ekstensi PostGIS** | Direktori `C:\laragon\bin\postgresql\postgresql-14.5-1\share\extension` berisi `292` berkas ekstensi bawaan, namun **`0` berkas `postgis*`** (`postgis files: []`). | **BELUM TERPASANG** |
| **Runtime Backend Tersedia** | `Node.js v24.13.1` + `npm 11.8.0` dan `Python 3.13 / 3.14` siap digunakan. | **SIAP** |
| **GDAL / SpatiaLite (QGIS)** | `ogr2ogr.exe` dan `spatialite.dll` ada di `C:\Program Files\QGIS 3.44.13\bin` (berguna untuk utilitas konversi, namun bukan server PostgreSQL+PostGIS). | Pendukung saja |

**Kesimpulan Evaluasi Database:**  
PostgreSQL lokal (Laragon 14.5) **BELUM siap menjalankan fungsi PostGIS** karena service belum berjalan dan **ekstensi PostGIS belum terinstal**. Sebelum Tahap 3 (implementasi CRUD & query PostGIS), ekstensi PostGIS harus diinstal pada PostgreSQL lokal (mis. melalui PostGIS Windows installer / StackBuilder / PostgreSQL 16 + PostGIS Bundle) dan service dinyalakan, atau disambungkan ke instance PostgreSQL+PostGIS lokal yang valid.

---

## 4. AUDIT SUB-KOMPONEN 1.3 — ANALISIS & QUERY SPASIAL INTERAKTIF (15 POIN)

- **Kondisi Saat Ini:**
  - `MapEngine.filterByVillage()` dan `MapEngine.filterByPriority()` di `webgis/js/map.js` bekerja dengan menyaring properti JSON di memori browser (`f.properties.desa === villageName`).
  - Tidak ada pemanggilan API ke PostGIS untuk operasi geometri seperti `ST_Intersects`, `ST_Within`, `ST_DWithin`, `ST_Buffer`, atau `ST_Area(ST_Transform(geom, 32748))`.
- **Gap yang Harus Dibangun di Tahap 3–4:**
  1. Memuat layer referensi spasial (`batas_desa`, `prioritas_ahp`, `transek_dsas`) ke tabel PostGIS (`SRID 4326`) dengan indeks spasial `GiST`.
  2. Membangun **Panel Analisis & Query Spasial** untuk tiga query nyata berbasis PostGIS (`ST_Transform(..., 32748)` untuk metrik meter/hektar):
     - **Query A — Analisis Prioritas Rehabilitasi per Desa:** Menggunakan `ST_Intersects` / `ST_Within` antara `prioritas_ahp` dan `batas_desa` terpilih, menghitung jumlah grid Tinggi/Sedang/Rendah, luas dalam hektar, dan estimasi kebutuhan bibit, ditampilkan dalam tabel & grafik ringkas + sorotan di peta.
     - **Query B — Query Radius / Buffer Interaktif:** Pengguna klik titik di peta dan masukkan radius (meter), PostGIS menjalankan `ST_Buffer` & `ST_DWithin` dalam proyeksi `EPSG:32748` terhadap `prioritas_ahp` dan `titik_monitoring_lapangan`, lalu mengembalikan geometri poligon buffer + fitur di dalamnya + ringkasan luas/jumlah ke Leaflet.
     - **Query C — Query Titik Monitoring dalam Wilayah Desa:** Menggunakan `ST_Within` untuk menghitung jumlah titik penanaman, pengamatan, dan abrasi yang berada di dalam poligon desa terpilih (`batas_desa`), sekaligus memverifikasi konsistensi spasial input lapangan.

---

*Laporan ini merupakan hasil audit Tahap 1 untuk Aspek Fungsi SIG (40 Poin). Implementasi database & backend menunggu konfirmasi pengguna dan kesiapan ekstensi PostGIS.*
