# PANDUAN KONFIGURASI SUPABASE POSTGRESQL + POSTGIS (`DATABASE_SETUP.md`)

Dokumen ini menjelaskan langkah-langkah menyambungkan aplikasi WebGIS ke **Supabase PostgreSQL + PostGIS** serta pengujian lokalnya.

---

## 1. PERSIAPAN DI DASHBOARD SUPABASE (OLEH PEMILIK PROYEK)

1. Buka proyek Supabase Anda di dashboard web.
2. Masuk ke menu **Database** $\rightarrow$ **Extensions**.
3. Cari **`postgis`** dan aktifkan pada schema **`extensions`**.
4. Masuk ke menu **Connect** (tombol di bagian atas dashboard) dan pilih tab **Transaction pooler** (port **`6543`**):
   - Salin URI koneksi PostgreSQL dengan format:
     `postgresql://postgres.[PROJECT-REF]:[PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres`
   - *Catatan:* Mode Transaction Pooler adalah rekomendasi resmi Supabase untuk fungsi serverless **Vercel Functions** karena mencegah kehabisan batas koneksi (`too many connections`).

---

## 2. KONFIGURASI ENVIRONMENT LOKAL (`.env`)

1. Salin berkas contoh `.env.example` menjadi `.env` di root proyek:
   ```powershell
   copy .env.example .env
   ```
2. Isi variabel berikut di dalam `.env` (jangan pernah commit `.env`):
   ```env
   PORT=3000
   DATABASE_URL=postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:6543/postgres
   DB_SSL=true
   DB_POOL_MAX=1
   CORS_ORIGIN=http://localhost:3000
   AUTH_SECRET=isi_string_acak_minimal_32_karakter
   OPERATOR_ACCESS_CODE=kode_operator_kth_anda
   ```
   *(Opsional jika memakai login JWT Supabase Auth: isi juga `SUPABASE_URL` dan `SUPABASE_ANON_KEY`, JANGAN isi `service_role` key).*

---

## 3. INISIALISASI SKEMA & IMPOR DATA REFERENSI SPASIAL

Setelah `.env` terisi, jalankan satu perintah berikut dari terminal root proyek:

```powershell
npm run db:import
```

Perintah tersebut menjalankan `database/import_referensi.js` yang secara berurutan dan idempoten akan:
1. Menjalankan `database/schema.sql` (mengaktifkan PostGIS, membuat 7 tabel, constraint `ST_IsValid`, trigger, dan indeks `GiST`).
2. Mengimpor `batas_desa_pasir_sakti.geojson` (**8 desa**) ke `public.batas_desa`.
3. Mengimpor `prioritas_rehabilitasi_kth.geojson` (**964 grid AHP**) ke `public.prioritas_rehabilitasi`.
4. Mengimpor `transek_garis_pantai_epr.geojson` (**102 transek DSAS**) ke `public.transek_dsas`.
5. Menjalankan `database/seed.sql` untuk memuat **3 titik indikatif KTH** (dengan catatan audit *Point-in-Polygon* tanpa koordinat fiktif).

---

## 4. VERIFIKASI KONEKSI

1. Jalankan server Express lokal:
   ```powershell
   npm start
   ```
2. Buka `http://localhost:3000/api/health`. Pastikan respons JSON menunjukkan:
   ```json
   {
     "success": true,
     "db_configured": true,
     "db_connected": true,
     "postgis_ready": true
   }
   ```
3. Jalankan uji otomatis penuh (termasuk uji CRUD & Query PostGIS nyata):
   ```powershell
   npm run test:api
   ```

---

## 5. CATATAN TENTANG POSTGRESQL LOKAL (LARAGON)

Hasil audit lokal tanggal 2 Desember 2026 mencatat bahwa `C:\laragon\bin\postgresql\postgresql-14.5-1` **belum memiliki ekstensi PostGIS** (`0` berkas `postgis*` di `share/extension`). Oleh karena itu, pengujian PostGIS nyata dilakukan terhadap **Supabase PostgreSQL + PostGIS** melalui `DATABASE_URL`, bukan PostgreSQL Laragon tanpa PostGIS.
