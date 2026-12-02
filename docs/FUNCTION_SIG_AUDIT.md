# AUDIT FUNGSI SIG WEBGIS MANGROVE PASIR SAKTI (PASCA-IMPLEMENTASI TAHAP 3–8)

**Proyek:** Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS  
**Tanggal Pembaruan:** 2 Desember 2026

---

## PEMETAAN KOMPONEN FUNGSI SIG (40 POIN)

| Sub-Komponen | Bobot | Status Implementasi Kode | Bukti Berkas & Fitur | Catatan Verifikasi Live |
|---|---:|---|---|---|
| **1. Peta Dasar, Layer, Legenda, Popup** | **10** | **SIAP & TERUJI** | `public/js/map.js`, `public/index.html`, `public/js/ahp_simulator.js`: 3 basemap bebas watermark, 17 layer checkbox (6 grup termasuk 3 layer PostGIS), preset P2–P6, legenda collapsible, popup audit PiP KTH, Simulator AHP (`269/676/19 ha`). | Teruji visual di peramban sebelumnya (`Esri Light Gray`/`OSM`/`Esri Imagery`); aset lolos `test_webgis_assets.py` (5/5). |
| **2. CRUD Data Dinamis (Database PostGIS)** | **15** | **KODE SELESAI (BELUM UJI SUPABASE LIVE)** | `database/schema.sql` (`monitoring_mangrove`, `data_penanaman`, `data_abrasi_lapangan`), `backend/services/crudService.js`, `backend/middleware/auth.js`, `public/js/crud_panel.js` (form klik peta, tabel, filter, edit, konfirmasi hapus). | Validasi input, auth `401`, transaksi SQL, & error `503` teruji di `npm run test:api`; **uji persistensi PostgreSQL+PostGIS nyata menunggu `DATABASE_URL` Supabase dari pemilik proyek**. |
| **3. Analisis & Query Spasial Interaktif (PostGIS)** | **15** | **KODE SELESAI (BELUM UJI SUPABASE LIVE)** | `backend/services/spatialService.js`, `backend/routes/spatialRoutes.js`, `public/js/spatial_query.js`: (1) Radius/Buffer `ST_DWithin` + `ST_Buffer` (`EPSG:32748`), (2) Analisis Prioritas Desa `ST_Intersects` + `ST_Area` anti-duplikasi `DISTINCT ON`, (3) Point-in-Polygon `ST_Covers`. | Validasi parameter query (`radius_m`, `lat/lon`) teruji di `npm run test:api`; **eksekusi query PostGIS nyata menunggu `DATABASE_URL` Supabase**. |
