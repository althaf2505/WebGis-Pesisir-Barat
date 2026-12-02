# RANCANGAN ARSITEKTUR WEBGIS & BASIS DATA SPASIAL (TAHAP 2)

**Proyek:** Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS  
**Tanggal Penyusunan:** 2 Desember 2026  
**Status Dokumen:** Rancangan Arsitektur Menunggu Persetujuan Pengguna (Sebelum Implementasi Tahap 3)

---

## 1. EVALUASI KONDISI AWAL & PILIHAN TEKNOLOGI

1. **Sumber Data Saat Ini:** Masih menggunakan **12 berkas GeoJSON statis** di `webgis/data/` dan 1 JSON ringkasan (`statistik_dashboard.json`) yang diekspor dari QGIS (`EPSG:32748` $\rightarrow$ `EPSG:4326`).
2. **Backend:** **Belum tersedia** (saat ini berjalan menggunakan HTTP server statis Python / Live Server).
3. **Basis Data:** **Belum tersedia** (baru ada template kosong `data/templates/template_digitasi.gpkg` berisi 5 struktur tabel lapangan).
4. **Pilihan Arsitektur yang Paling Sesuai:**
   - **Database Spasial Utama:** **PostgreSQL 14+ dengan ekstensi PostGIS 3+** (didukung penuh secara gratis di **Supabase** atau **Neon** untuk hosting cloud, serta kompatibel dengan Docker / PostgreSQL+PostGIS lokal).
   - **Backend & Web Server Terpadu:** **Node.js (v24) + Express.js** dengan driver **`pg`** (*node-postgres*), **`cors`**, dan **`dotenv`**.
     - *Alasan pemilihan:* Node.js v24.13.1 + npm 11.8.0 sudah terpasang siap pakai di komputer proyek, ringan di hosting gratis (**Render / Railway / Koyeb**), dan dapat menyajikan **API REST (`/api/...`) sekaligus berkas frontend `webgis/` dari satu server/origin yang sama** (*same-origin deployment*), sehingga menghilangkan kerumitan CORS dan *hardcode* `localhost` saat di-host!
   - **Strategi Keamanan Data Statis yang Sudah Ada:** Seluruh **12 berkas GeoJSON statis di `webgis/data/` TIDAK DIHAPUS**. Peta layer P1–P6 tetap dapat dimuat cepat seperti semula, sementara data referensi (`batas_desa`, `prioritas_ahp`, `transek_dsas`) juga di-seed ke PostGIS sebagai sumber query spasial sisi server, dan layer dinamis CRUD (**Monitoring & Tanam Lapangan KTH**) sepenuhnya dibaca/ditulis secara persisten dari/ke PostgreSQL + PostGIS.

---

## 2. DIAGRAM ALUR ARSITEKTUR SISTEM

```mermaid
flowchart LR
    subgraph CLIENT["Frontend WebGIS (webgis/ — Standar SI-PPEM)"]
        UI["HTML5 / CSS3 / Vanilla JS ES6+"]
        MAP["Leaflet.js 1.9.4\n(Peta P1-P6, Layer Dinamis DB,\nKlik Koordinat CRUD, Buffer Visual)"]
        CHARTS["Chart.js 4.4.0 &\nAHP Simulator"]
    end

    subgraph BACKEND["Backend API Server (backend/ — Node.js Express)"]
        STATIC["Express Static Middleware\n(Menyajikan webgis/ tanpa hardcode localhost)"]
        API_CRUD["REST API CRUD\n/api/monitoring\n(GET, POST, PUT, DELETE)"]
        API_SPATIAL["REST API Query Spasial\n/api/spatial/buffer\n/api/spatial/village-summary"]
        HEALTH["/api/health\n(Cek Koneksi DB & PostGIS)"]
    end

    subgraph DB["Basis Data Spasial (PostgreSQL + PostGIS)"]
        TBL_REF["Tabel Referensi Seed:\n- batas_desa (EPSG:4326)\n- prioritas_ahp (964 grid)\n- transek_dsas (102 garis)"]
        TBL_CRUD["Tabel Dinamis CRUD:\n- titik_monitoring_lapangan\n(Penanaman, Abrasi, Validasi Tajuk)\n- log_aktivitas_kth"]
        SPATIAL_IDX["GIST Spatial Indexes\n& ST_Transform(geom, 32748)"]
    end

    STATIC --> UI
    MAP <-->|JSON / GeoJSON over HTTPS| API_CRUD
    MAP <-->|JSON / GeoJSON over HTTPS| API_SPATIAL
    API_CRUD <-->|SQL + ST_GeomFromGeoJSON| TBL_CRUD
    API_SPATIAL <-->|PostGIS ST_DWithin / ST_Intersects| TBL_REF
    API_SPATIAL <-->|PostGIS Spatial Join| TBL_CRUD
    TBL_REF --- SPATIAL_IDX
    TBL_CRUD --- SPATIAL_IDX
```

---

## 3. RANCANGAN SKEMA DATABASE SPASIAL (POSTGRESQL + POSTGIS)

Mengacu pada struktur resmi `data/templates/template_digitasi.gpkg` serta layer proyek yang sudah ada, skema `database/schema.sql` akan mendefinisikan 4 tabel inti bersistem koordinat standar **`EPSG:4326` (WGS 84)** dengan perhitungan metrik (`luas`, `jarak`, `radius buffer`) menggunakan transformasi **`EPSG:32748` (UTM Zone 48S)** di dalam PostGIS:

1. **`batas_desa` (Referensi Poligon Administrasi — 8 Desa Pasir Sakti)**
   - `id` (SERIAL PK), `adm4_pcode` (VARCHAR UNIQUE), `adm4_name` (VARCHAR), `luas_ha` (NUMERIC), `luas_masker_mangrove_ha` (NUMERIC), `pct_mangrove_sehat` (NUMERIC), `luas_sehat_ha` (NUMERIC), `luas_waspada_ha` (NUMERIC), `luas_kritis_ha` (NUMERIC), `peringatan_dini` (VARCHAR), `geom` (`GEOMETRY(MultiPolygon, 4326)` + `GIST` index).
2. **`prioritas_ahp` (Referensi Grid Prioritas Rehabilitasi — 964 Grid 1 ha)**
   - `id_grid` (INTEGER PK), `desa` (VARCHAR), `skor_dss_ahp` (NUMERIC), `kelas_prioritas` (VARCHAR: Tinggi/Sedang/Rendah), `kebutuhan_bibit` (INTEGER), `skor_kesehatan`, `skor_abrasi_epr`, `skor_jarak_pantai`, `skor_jarak_muara`, `skor_elevasi`, `skor_aksesibilitas` (NUMERIC), `geom` (`GEOMETRY(Polygon, 4326)` + `GIST` index).
3. **`transek_dsas` (Referensi Transek Garis Pantai — 102 Transek)**
   - `id_transek` (INTEGER PK), `desa` (VARCHAR), `epr_m_thn` (NUMERIC), `nsm_m` (NUMERIC), `kelas_dinamika` (VARCHAR), `status_verifikasi` (VARCHAR: menandai 58 transek tengah sebagai `'Indikatif - Belum Terverifikasi Lapangan'`), `geom` (`GEOMETRY(LineString, 4326)` + `GIST` index).
4. **`titik_monitoring_lapangan` (Tabel Dinamis CRUD WebGIS — Sinkron Template Lapangan KTH)**
   - `id` (SERIAL PK)
   - `kode_titik` (VARCHAR(40) UNIQUE, mis. `MNT-2026-001`)
   - `kategori` (VARCHAR(40) CHECK IN `('Penanaman Bibit', 'Temuan Abrasi', 'Validasi Tajuk')`)
   - `nama_lokasi` (VARCHAR(150) NOT NULL)
   - `desa` (VARCHAR(80) — dapat **diisi otomatis melalui `ST_Within` terhadap `batas_desa`** di PostGIS!)
   - `kth_pelaksana` (VARCHAR(120))
   - `jenis_mangrove` (VARCHAR(100), mis. `Rhizophora apiculata`)
   - `jumlah_bibit` (INTEGER DEFAULT 0)
   - `kondisi_atau_tingkat` (VARCHAR(60), mis. `Sehat / Waspada / Kritis` atau `Abrasi Sedang / Berat`)
   - `status_validasi` (VARCHAR(80) DEFAULT `'Input WebGIS - Perlu Verifikasi Lapangan'`)
   - `tanggal_pengamatan` (DATE NOT NULL)
   - `catatan` (TEXT)
   - `sumber_data` (VARCHAR(150) DEFAULT `'Input WebGIS SI-PPEM'`)
   - `geom` (`GEOMETRY(Point, 4326)` NOT NULL + `GIST` index)
   - `created_at` (TIMESTAMPTZ DEFAULT NOW()), `updated_at` (TIMESTAMPTZ DEFAULT NOW())

*Catatan Seed Awal (`database/seed.sql` / skrip seeder otomatis):*  
Tabel `batas_desa`, `prioritas_ahp`, dan `transek_dsas` diisi dari GeoJSON tervalidasi proyek (8 desa, 964 grid = 269 Tinggi / 676 Sedang / 19 Rendah, 102 transek). Untuk `titik_monitoring_lapangan`, dapat dimulai dengan 0 baris atau contoh entri operasional yang secara eksplisit dilabeli `status_validasi = 'Simulasi Uji Sistem / Bukan Survei GPS Aktual'` agar tidak melanggar aturan larangan mengarang data lapangan!

---

## 4. RANCANGAN FITUR CRUD & QUERY SPASIAL INTERAKTIF

### A. Modul CRUD Spasial Persisten (`/api/monitoring`)
Terintegrasi langsung di Tab 2 (*Peta Interaktif*) melalui panel/drawer **"Input & Kelola Data Lapangan (DB)"** yang mempertahankan tema SI-PPEM:
- **Create (`POST /api/monitoring`):**
  - Pengguna klik tombol **"Tambah Titik di Peta"**, klik koordinat langsung pada kanvas Leaflet (atau isi `Lat`/`Lng` secara manual dengan validasi batas wilayah Pasir Sakti `lat -5.65..-5.45`, `lon 105.70..105.86`), isi kategori (`Penanaman Bibit`, `Temuan Abrasi`, `Validasi Tajuk`), jumlah bibit/kondisi, KTH, dan catatan.
  - Backend menyimpan ke PostgreSQL + PostGIS menggunakan `ST_SetSRID(ST_MakePoint($lon, $lat), 4326)`, sekaligus otomatis mendeteksi desa (`ST_Within` terhadap `batas_desa`) dan jarak ke transek terdekat (`ST_Distance` dalam meter `EPSG:32748`).
- **Read & Search (`GET /api/monitoring`):**
  - Memuat seluruh fitur GeoJSON langsung dari PostgreSQL (`json_build_object('type', 'FeatureCollection', ...)`), mendukung pencarian kata kunci (`?q=...`), filter kategori (`?kategori=...`), dan filter desa (`?desa=...`), serta menampilkannya sebagai layer interaktif + daftar tabel dengan tombol zoom ke lokasi.
- **Update (`PUT /api/monitoring/:id`):**
  - Pengguna klik **"Edit"** pada popup marker atau daftar data, mengubah atribut maupun menggeser titik koordinat baru dengan klik peta, lalu menyimpan perubahan ke database (`updated_at = NOW()`).
- **Delete (`DELETE /api/monitoring/:id`):**
  - Pengguna klik **"Hapus"**, muncul dialog konfirmasi eksplisit sebelum menghapus baris dari PostgreSQL dan memperbarui layer peta.

### B. Modul Analisis & Query Spasial PostGIS (`/api/spatial/...`)
Terintegrasi sebagai kontrol interaktif pada Tab 2 (*Peta Interaktif*) yang menampilkan hasil hitungan nyata + visualisasi zona/buffer pada peta Leaflet:
1. **Query 1 — Analisis Radius / Buffer Interaktif (`GET /api/spatial/buffer?lat=...&lng=...&radius_m=1000` atau dari Garis Pantai Terabrasi):**
   - Menggunakan PostGIS **`ST_DWithin(ST_Transform(geom, 32748), ST_Transform(pt, 32748), $radius)`** dan **`ST_Buffer(..., $radius)`**:
   - Menghitung dan mengembalikan:
     * Poligon buffer akurat berbasis meter (`EPSG:32748` $\rightarrow$ `EPSG:4326`) untuk dirender di Leaflet.
     * Jumlah & total luas (ha) grid `prioritas_ahp` (Tinggi/Sedang/Rendah) dan total estimasi bibit yang beririsan (`ST_Intersects`) dengan zona radius.
     * Jumlah & rata-rata laju EPR (`m/tahun`) transek DSAS dalam radius (dengan pemisahan status terverifikasi vs indikatif).
     * Jumlah titik monitoring lapangan (CRUD) dan total bibit tertanam di dalam radius.
2. **Query 2 — Ringkasan Spasial per Wilayah Desa (`GET /api/spatial/village-summary?desa=...`):**
   - Menggunakan **`ST_Intersects` / `ST_Within`** & **`ST_Area(ST_Transform(geom, 32748)) / 10000.0`** pada PostGIS:
   - Menghitung secara langsung dari tabel geometri PostGIS: luas total grid Prioritas Tinggi, Sedang, Rendah per desa, total kebutuhan bibit batas atas, serta rekap titik CRUD lapangan yang jatuh di dalam poligon desa tersebut (`ST_Within`).

---

## 5. DAFTAR FILE YANG AKAN DIBUAT / DIUBAH PADA TAHAP 3 (SETELAH PERSETUJUAN)

| No | File / Folder | Aksi | Alasan Perubahan |
|:---:|---|---|---|
| 1 | `backup_tahap6_rubrik/` | Buat Baru | Backup seluruh `webgis/`, `scripts/test_webgis_assets.py`, dll. sebelum implementasi arsitektur baru. |
| 2 | `database/schema.sql` | Buat Baru | Definisi tabel PostGIS (`batas_desa`, `prioritas_ahp`, `transek_dsas`, `titik_monitoring_lapangan`), constraint, dan spatial index `GIST`. |
| 3 | `database/seed_from_geojson.js` & `database/seed.sql` | Buat Baru | Skrip pengisian data referensi spasial dari GeoJSON eksisting ke PostgreSQL/PostGIS tanpa mengubah angka analisis. |
| 4 | `backend/package.json`, `backend/server.js`, `backend/db.js`, `backend/routes/monitoring.js`, `backend/routes/spatial.js` | Buat Baru | Server Express.js terpadu (API CRUD + Query Spasial PostGIS + Static WebGIS), error handling, CORS production, dan graceful fallback jika DB offline. |
| 5 | `.env.example`, `.gitignore`, `render.yaml` | Buat Baru | Standar keamanan GitHub publik (mencegah kebocoran kredensial & mencegah `data/raw/` 615 MB masuk Git) serta konfigurasi siap hosting gratis (Render + Neon/Supabase PostGIS). |
| 6 | `webgis/index.html`, `webgis/css/style.css`, `webgis/js/config.js`, `webgis/js/map.js`, `webgis/js/crud_spatial.js`, `webgis/js/app.js` | Modifikasi / Tambah | Menambah UI Panel CRUD Lapangan, Panel Query Spasial (Buffer/Radius & Hitungan per Desa), layer dinamis PostGIS, serta deteksi URL API non-localhost yang bersih. Seluruh fitur P1–P6 & Simulator AHP tetap utuh. |
| 7 | `README.md`, `DATABASE_SETUP.md`, `TESTING_REPORT.md`, `USER_MANUAL.md` | Buat / Perbarui | Kelengkapan dokumentasi wajib rubrik (12 poin README, panduan DB & hosting, hasil uji end-to-end nyata, pemetaan rubrik 100 poin). |

---

## 6. RISIKO PERUBAHAN & MITIGASI

1. **PostgreSQL Lokal Tidak Memiliki Ekstensi PostGIS:**
   - *Fakta Temuan:* `C:\laragon\bin\postgresql\postgresql-14.5-1` tidak memiliki berkas ekstensi `postgis`.
   - *Mitigasi:* Untuk menguji CRUD & query spasial PostGIS secara nyata dan sekaligus siap hosting, pengguna dapat menggunakan **Neon.tech** atau **Supabase** (keduanya menyediakan **PostgreSQL + PostGIS gratis** berbasis cloud dengan connection string `DATABASE_URL`) ATAU memasang ekstensi PostGIS pada PostgreSQL lokal. Tanpa koneksi PostgreSQL+PostGIS aktif (lokal maupun cloud), pengujian live CRUD & query PostGIS akan tertahan sampai `DATABASE_URL` diisi pada `.env`.
2. **File Berukuran Besar Saat Push ke GitHub:**
   - *Risiko:* `data/raw/` (`615 MB`) dan `data/processed/*.tif` (`335 MB`) akan ditolak oleh GitHub (`> 100 MB` per file).
   - *Mitigasi:* `.gitignore` secara ketat mengecualikan `data/raw/`, `data/processed/*.tif`, `backup_*`, `*.zip`, dan `.env`, sementara seluruh `webgis/`, `backend/`, `database/`, `scripts/`, dan dokumentasi tetap masuk ke repositori publik dengan ukuran ramping.
3. **Risiko Merusak Fitur Eksisting (P1–P6, Chart.js, Simulator AHP, KTH):**
   - *Mitigasi:* Membuat backup lengkap terlebih dahulu, mempertahankan seluruh 12 GeoJSON statis serta `statistik_dashboard.json`, dan menambahkan modul baru dalam berkas terpisah (`backend/`, `database/`, `webgis/js/crud_spatial.js`, `webgis/js/config.js`) sehingga regresi dapat dicegah dan diverifikasi ulang menggunakan `scripts/test_webgis_assets.py` + uji browser live.
