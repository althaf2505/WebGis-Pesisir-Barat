# LAPORAN KESIAPAN VERCEL & ARSITEKTUR SERVERLESS (`VERCEL_READINESS.md`)

Dokumen ini memverifikasi kesesuaian kode dengan arsitektur resmi **Express on Vercel Functions** + **Supabase PostgreSQL/PostGIS** tanpa melakukan deployment langsung.

---

## 1. CHECKLIST KEPATUHAN ARSITEKTUR VERCEL

| Kriteria Teknis Vercel | Implementasi di Proyek | Status |
|---|---|---|
| **Entry Point Express Serverless** | Berkas [api/index.js](file:///c:/SIG%20UAS/UAP%20SIG%20PROJECT/UAP%20SIG%20PROJECT/api/index.js) mengekspor instance `app` dari [backend/app.js](file:///c:/SIG%20UAS/UAP%20SIG%20PROJECT/UAP%20SIG%20PROJECT/backend/app.js) tanpa memanggil `app.listen()`. | **TERPENUHI** |
| **Static Assets di `public/`** | Seluruh berkas frontend (`index.html`, `css/`, `js/`, `data/`, `assets/`) disiapkan di direktori root `public/` agar dilayani langsung oleh CDN Vercel. | **TERPENUHI** |
| **Tidak Bergantung `express.static()` di Serverless** | Pada `backend/app.js`, middleware `express.static(publicDir)` hanya diaktifkan saat `!env.isVercel` (pengembangan lokal). | **TERPENUHI** |
| **Routing API & Konfigurasi** | [vercel.json](file:///c:/SIG%20UAS/UAP%20SIG%20PROJECT/UAP%20SIG%20PROJECT/vercel.json) mengarahkan `/api/(.*)` ke `/api/index.js` dengan `includeFiles: "backend/**"`. | **TERPENUHI** |
| **Ukuran Bundle Ringan** | [\.vercelignore](file:///c:/SIG%20UAS/UAP%20SIG%20PROJECT/UAP%20SIG%20PROJECT/.vercelignore) mengecualikan `data/raw/` (`615 MB`), `data/processed/` (`335 MB`), `backup_*`, `outputs/`, `webgis.zip`, dan `*.docx`. | **TERPENUHI** |
| **Konfigurasi Koneksi DB Serverless** | `backend/database/pool.js` memakai SSL (`rejectUnauthorized: false` via env), `max: 1` di Vercel, dan query stateless tanpa named prepared statements (kompatibel Supabase Transaction Pooler port `6543`). | **TERPENUHI** |
| **Tanpa Hardcode `localhost` di Production** | `public/js/config.js` memakai mode same-origin (`API_BASE_URL = ''`), sehingga panggilan `/api/...` otomatis mengikuti domain Vercel aktif. | **TERPENUHI** |
| **Tanpa Secret di Frontend / Source Code** | Tidak ada password, `DATABASE_URL`, atau `service_role` key pada berkas `public/` maupun `backend/`; seluruh rahasia ditempatkan di Environment Variables. | **TERPENUHI** |

---

## 2. VARIABEL ENVIRONMENT YANG HARUS DIISI DI VERCEL DASHBOARD (OLEH PEMILIK PROYEK)

Saat nanti Anda melakukan deployment sendiri melalui akun Vercel:
1. `DATABASE_URL` = URI **Transaction Pooler** Supabase (port `6543`).
2. `DB_SSL` = `true`
3. `DB_POOL_MAX` = `1`
4. `AUTH_SECRET` = string acak minimal 32 karakter.
5. `OPERATOR_ACCESS_CODE` = kode sandi operator KTH untuk login UI CRUD.
6. `CORS_ORIGIN` = URL domain Vercel Anda (atau kosongkan jika same-origin).
7. *(Opsional)* `SUPABASE_URL` & `SUPABASE_ANON_KEY` (JANGAN masukkan `service_role` key).
