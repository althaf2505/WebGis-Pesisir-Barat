# LAPORAN PENGUJIAN WEBGIS & API SIG (`TESTING_REPORT_SIG.md`)

**Tanggal Pengujian:** 2 Desember 2026  
**Lingkungan Uji:** Windows, Node.js `v24.13.1`, Python `3.13` / `QGIS Python 3.12`.

---

## 1. PENGUJIAN YANG SUDAH DIJALANKAN DAN LULUS

| Jenis Pengujian | Perintah / Alat | Hasil Terobservasi |
|---|---|---|
| **Uji Validasi 12 GeoJSON & 6 GPKG Master + PiP KTH** | `scripts/run_pyqgis.ps1 scripts/audit_spatial_sig_tahap1.py` | **LULUS 100%** — `0` geometri invalid/kosong/null pada 12 GeoJSON (`EPSG:4326`), keselarasan fitur/luas dengan GPKG (`EPSG:32748`), serta bukti anomali PiP 2 titik KTH (`Purworejo Asri` `3.358,5 m`, `Pesisir Mulyo` `8.756,8 m` di Kec. Sragi). |
| **Uji Regresi Aset WebGIS** | `py -3.13 scripts/test_webgis_assets.py` | **LULUS 5/5** — JSON valid (`7` bulan), `12` GeoJSON valid, `3/3` label wajib KTH di `map.js` & `index.html`, `2` kotak peringatan metodologi, `7` raster standardized utuh. |
| **Uji API Express, Validator Spasial, Auth, & Vercel Entrypoint** | `npm run test:api` (`backend/tests/run_api_tests.js`) | **12 PASS, 1 SKIPPED, 0 FAIL**:<br>- Tolak pertukaran lat/lon (`105.81, -5.51`).<br>- Tolak koordinat luar Pasir Sakti (`-6.20, 106.80`).<br>- Tolak NDVI invalid (`1.8`), bibit `<= 0`, radius di luar `50..10000 m`.<br>- `api/index.js` mengekspor fungsi Express valid; `public/` lengkap.<br>- Operasi tulis anonim (`POST/PUT/DELETE`) ditolak `HTTP 401`.<br>- Login `/api/auth/login` & `/api/auth/status` lulus.<br>- Kondisi DB belum dikonfigurasi ditangani rapi (`HTTP 503 DB_NOT_CONFIGURED`). |

---

## 2. PENGUJIAN YANG BELUM DAPAT DISELESAIKAN (JUJUR & TERBUKA)

1. **Uji Persistensi CRUD & Query Spasial Nyata pada Supabase PostGIS (`[SKIPPED]` pada `npm run test:api`):**
   - **Penyebab:** File `.env` dengan `DATABASE_URL` Supabase belum tersedia (dan PostgreSQL lokal Laragon tidak memiliki ekstensi PostGIS).
   - **Cara Menyelesaikan Setelah `.env` Diisi:** Jalankan `npm run db:import` lalu `npm run test:api`; skrip pengujian otomatis akan menguji `POST -> GET -> PUT -> DELETE -> 404` pada ke-3 tabel serta `/api/spatial/buffer`, `/api/spatial/village-summary`, dan `/api/spatial/point-in-polygon`.
2. **Uji Interaktif Browser Lengkap (`http://localhost:3000/`) untuk Panel CRUD & Query Baru:**
   - **Status:** Server Express lokal (`backend/server.js`) berhasil dijalankan di `http://localhost:3000`, namun sesi peramban otomatis dihentikan karena pengambilalihan kendali tab oleh pengguna (*user takeover*). Oleh karena itu, pengujian interaktif panel UI CRUD/Spatial pada browser lokal belum diselesaikan secara otomatis oleh agen pada sesi ini.

---

## 3. VERIFIKASI INTEGRITAS RASTER PENELITIAN

Seluruh berkas raster NDVI dan kesehatan di `data/processed/` tidak disentuh dan dipertahankan identik 100% sesuai verifikasi `scripts/verify_raster_hashes.py` serta `scripts/test_webgis_assets.py`.
