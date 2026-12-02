# AUDIT IMPLEMENTASI & INVENTARISASI PROYEK (TAHAP 1)
## Proyek WebGIS Mangrove Pasir Sakti — Target Arsitektur: Vercel + Supabase PostgreSQL/PostGIS

**Tanggal Audit:** 2 Desember 2026  
**Judul Proyek:** Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS  
**Lingkup Evaluasi:** Aspek Fungsi SIG (40 Poin) & Data Spasial (15 Poin) menuju arsitektur `Frontend (public/) -> Express API (Vercel Function) -> Supabase PostgreSQL/PostGIS`.

---

## 1. KONDISI AWAL WORKSPACE

Pemeriksaan langsung struktur direktori (`webgis/`, `data/`, `scripts/`, `docs/`, `outputs/`):
- **Frontend Aktif:** Terletak di `webgis/` (`index.html` 1.045 baris, `css/style.css` 1.050 baris, `js/app.js`, `js/map.js`, `js/charts.js`, `js/ahp_simulator.js`), bertema **SI-PPEM** (*white & coastal teal*).
- **Data Spasial WebGIS:** 12 berkas GeoJSON (`EPSG:4326` / `CRS84`) dan `statistik_dashboard.json` di `webgis/data/`, serta 7 pasangan peta cetak 300 DPI (PDF + PNG) di `webgis/assets/peta_cetak/`.
- **Master GIS & Template:** `mangrove_pasir_sakti.qgz`, `config.yaml`, 6 master GeoPackage di `data/processed/` (`EPSG:32748`), 20 raster NDVI/kesehatan (`data/processed/`), dan template survei `data/templates/template_digitasi.gpkg` (5 layer `0` baris).
- **Backend & Database:** Belum ada `package.json`, belum ada server Express, belum ada SQL schema/seed, belum ada konfigurasi `.env.example` atau `vercel.json`.
- **PostgreSQL Lokal:** `C:\laragon\bin\postgresql\postgresql-14.5-1` terhenti (`pg_isready` tidak merespons) dan tidak memiliki ekstensi PostGIS (`0` berkas `postgis*` dari `292` ekstensi). Target database produksi dan pengujian nyata menggunakan **Supabase PostgreSQL + PostGIS** via connection pooler.

---

## 2. DAFTAR FITUR YANG SUDAH BERFUNGSI (WAJIB DIPERTAHANKAN)

1. **5 Tab SPA Utama SI-PPEM:** Beranda, Peta Interaktif, Analisis & Metodologi, Katalog & Unduh Peta, Profil Wilayah & KTH.
2. **Peta Leaflet Interaktif:** 3 basemap bebas *watermark* (*Esri Light Gray*, *OpenStreetMap*, *Esri World Imagery*), 14 layer dalam 5 grup dengan *pane* bertingkat, skala grafis, koordinat real-time, slider transparansi, preset P2–P6, tombol fokus wilayah, dan legenda *collapsible*.
3. **5 Grafik Chart.js:** Sebaran NDVI 7 bulan, Tutupan Lahan ESA 9 kelas, Laju Pantai DSAS EPR, Kesehatan P5/P6 per Desa, dan Disparitas ESA vs GMW.
4. **Simulator Interaktif DSS AHP:** 964 grid (`CR = 0,0065`), default Saaty (`269 ha Tinggi / 676 ha Sedang / 19 ha Rendah; 2.697.508 bibit`), dan 4 skenario uji sensitivitas.
5. **Katalog Peta 300 DPI:** 7 layout P1–P6 & Tutupan Lahan dengan modal *lightbox preview* + unduhan PDF/PNG.
6. **Integritas Data Riset:** Angka baseline September 2026 (`111,68 ha`: Sehat `54,69 ha`, Waspada `0,98 ha`, Kritis `56,01 ha`), DSAS (`102` transek; Labuhan Ratu `+3,59 m/thn`; Mulyo Sari `-3,23 m/thn`; 58 transek tengah indikatif `-0,50 m/thn`), serta status indikatif KTH tetap terjaga.

---

## 3. DAFTAR KEKURANGAN YANG AKAN DIIMPLEMENTASIKAN

| Kategori | Kekurangan Saat Ini | Rencana Pemenuhan |
|---|---|---|
| **Backend & Vercel Readiness** | Belum ada Node.js Express API maupun konfigurasi `public/` + `api/index.js` Vercel Function. | Bangun Express modular (`backend/routes`, `controllers`, `services`, `validators`, `middleware`, `database`) + entrypoint `api/index.js` + aset statis di `public/` + `.vercelignore` & `vercel.json`. |
| **Database PostGIS** | Belum ada skema tabel dinamis maupun referensi di PostgreSQL/PostGIS. | Buat `database/schema.sql`, `database/seed.sql`, dan importer referensi `database/import_referensi.js` untuk tabel `monitoring_mangrove`, `data_penanaman`, `data_abrasi_lapangan`, `batas_desa`, `prioritas_rehabilitasi`, `transek_dsas`, dan `titik_kth_indikatif`. |
| **CRUD Persisten Web** | Belum ada form Create/Read/Update/Delete melalui klik peta dan API. | Tambah modul **Data Monitoring & Tanam Lapangan** di antarmuka WebGIS terhubung ke endpoint `/api/monitoring`, `/api/penanaman`, `/api/abrasi` dengan autentikasi operasi tulis. |
| **Query Spasial PostGIS** | Filter desa/prioritas masih filter teks frontend. | Tambah panel **Analisis dan Query Spasial** yang memanggil PostGIS (`ST_DWithin`, `ST_Buffer`, `ST_Intersects`, `ST_Within`, `ST_Area` pada `EPSG:32748`): Analisis Radius Lokasi, Analisis Prioritas per Desa, dan Cari Data dalam Wilayah. |
| **Audit Titik KTH** | Popup `KTH Purworejo Asri (-5.5840, 105.8142)` dan `KTH Pesisir Mulyo (-5.6020, 105.8170)` belum menandai hasil uji *Point-in-Polygon* (jatuh di Kec. Sragi). | Pertahankan koordinat asli tanpa fabrikasi, tambahkan status `indikatif_belum_verifikasi`, penanda visual berbeda, dan peringatan anomali di popup + tabel validasi. |

---

## 4. INVENTARISASI DATASET

| Dataset | Sumber File | Fitur | CRS Asli / Web | Status Validasi | Target di PostGIS |
|---|---|---:|---|---|---|
| Batas Kec. Pasir Sakti | `batas_pasir_sakti.geojson` | 1 | `32748` / `4326` | Valid (`12.206,42 ha`) | Layer statis Leaflet |
| Batas 8 Desa Pasir Sakti | `batas_desa_pasir_sakti.geojson` | 8 | `32748` / `4326` | Valid (`0` invalid) | `batas_desa` |
| Batas Kec. AOI | `batas_kecamatan_aoi.geojson` | 5 | `32748` / `4326` | Valid (`60.515,64 ha`) | Layer statis Leaflet |
| Kesehatan Tajuk P2 | `kesehatan_mangrove_2026_09.geojson` | 9 | `32748` / `4326` | Valid (`111,68 ha` raster) | Layer statis Leaflet |
| Mangrove ESA & GMW | `mangrove_esa_2021.geojson`, `mangrove_gmw_2020.geojson` | 15 & 100 | `32748` / `4326` | Valid (`111,82` & `225,85 ha`) | Layer statis Leaflet |
| Tutupan Lahan ESA | `tutupan_lahan_pasir_sakti_fast.geojson` | 9 | `32748` / `4326` | Valid (`12.205,81 ha`) | Layer statis Leaflet |
| Grid Prioritas AHP P4 | `prioritas_rehabilitasi_kth.geojson` | 964 | `32748` / `4326` | Valid (`269/676/19 ha`) | `prioritas_rehabilitasi` |
| Transek DSAS P3 | `transek_garis_pantai_epr.geojson` | 102 | `32748` / `4326` | Valid (58 tengah indikatif) | `transek_dsas` |
| OSM Sungai & Jalan | `osm_sungai.geojson`, `osm_jalan.geojson` | 53 & 488 | `32748` / `4326` | Valid | Layer statis Leaflet |
| Posko KTH Literatur | `webgis/js/map.js` (`poskoData`) | 3 | `4326` | 2 titik anomali di Kec. Sragi | `titik_kth_indikatif` |
| Template Survei Kosong | `data/templates/template_digitasi.gpkg` | 0 | `32748` | Acuan skema tabel | `monitoring_mangrove`, `data_penanaman`, `data_abrasi_lapangan` |

---

## 5. RENCANA PERUBAHAN & RISIKO TEKNIS

1. **Struktur Vercel (`public/` + `api/index.js`):** Menyalin aset frontend ke `public/` dan tetap menjaga kesesuaian dengan `webgis/` agar pengujian lokal maupun struktur Vercel CDN berjalan mulus. `vercel.json` dan `.vercelignore` memastikan berkas besar (`data/raw/` `615 MB`, `data/processed/` `335 MB`, `backup_*`) **tidak** masuk bundle Vercel Function.
2. **Risiko Koneksi Supabase Serverless:** Pooler Transaction Mode Supabase (port `6543`) memutus koneksi antartransaksi. Mitigasi: pakai pool kecil (`max: 1` di Vercel), SSL aktif, dan hindari *named prepared statements*.
3. **Risiko Keamanan Operasi Tulis:** Tanpa autentikasi, `POST/PUT/DELETE` berisiko disalahgunakan publik. Mitigasi: seluruh endpoint tulis wajib menyertakan Bearer token (mendukung Supabase Auth JWT atau Operator Token terverifikasi server).
4. **Risiko Tanpa Akses Supabase Live di Lingkungan Uji Lokal:** Karena belum ada kredensial Supabase dan PostgreSQL lokal tidak memiliki PostGIS, pengujian koneksi live Supabase akan didokumentasikan secara jujur sebagai bagian konfigurasi pengguna, sementara validasi SQL, API, validasi koordinat, auth, dan UI frontend diuji nyata secara lokal.
