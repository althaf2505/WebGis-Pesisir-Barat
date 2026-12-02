# PANDUAN DATABASE SPASIAL SUPABASE POSTGRESQL + POSTGIS

Direktori `database/` memuat skema DDL, seed awal, dan skrip impor data referensi spasial untuk proyek **WebGIS Mangrove Pasir Sakti**.

## Daftar Berkas

- `schema.sql` — Membuat ekstensi `postgis` pada schema `extensions`, fungsi trigger `updated_at`, 4 tabel referensi (`batas_desa`, `prioritas_rehabilitasi`, `transek_dsas`, `titik_kth_indikatif`), dan 3 tabel dinamis CRUD (`monitoring_mangrove`, `data_penanaman`, `data_abrasi_lapangan`) lengkap dengan `CHECK (ST_IsValid(geom))`, `SRID 4326`, serta indeks spasial `GiST`.
- `seed.sql` — Mengisi 3 titik indikatif KTH sesuai literatur dan temuan audit *Point-in-Polygon* (tanpa membuat koordinat fiktif atau baris survei lapangan palsu).
- `import_referensi.js` — Skrip Node.js idempoten untuk memuat poligon `batas_desa` (8), `prioritas_rehabilitasi` (964), `transek_dsas` (102), serta menjalankan `schema.sql` + `seed.sql`.

## Prinsip CRS & Proyeksi

- Seluruh geometri disimpan pada `SRID 4326` (WGS 84) agar konsisten dengan standar GeoJSON RFC 7946 dan Leaflet.
- Seluruh perhitungan jarak meter (`ST_DWithin`, `ST_Buffer`), panjang garis, dan luas hektare (`ST_Area(...) / 10000.0`) menggunakan transformasi eksplisit ke **`EPSG:32748` (UTM Zone 48S)** melalui `ST_Transform(geom, 32748)`.

## Cara Menjalankan ke Supabase

1. Aktifkan ekstensi **PostGIS** di Dashboard Supabase (**Database** $\rightarrow$ **Extensions** $\rightarrow$ `postgis` di schema `extensions`).
2. Salin connection string **Transaction Pooler (port 6543)** ke `.env` (`DATABASE_URL=...`).
3. Jalankan perintah:
   ```bash
   npm run db:import
   ```
   *(Atau jalankan `schema.sql` dan `seed.sql` di Supabase SQL Editor lalu jalankan `node database/import_referensi.js`)*
