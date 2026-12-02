# RANCANGAN BASIS DATA SPASIAL (SUPABASE POSTGRESQL + POSTGIS)

**Proyek:** Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS  
**Berkas Skema SQL:** `database/schema.sql`  
**Berkas Seed Awal:** `database/seed.sql`  
**Skrip Impor Referensi:** `database/import_referensi.js`

---

## 1. PRINSIP DESAIN SPASIAL & CRS

- **Ekstensi PostGIS:** Diaktifkan di schema `extensions` (`CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA extensions;`) sesuai standar keamanan Supabase agar tidak terekspos pada schema `public` Data API.
- **SRID Penyimpanan:** Seluruh kolom `geom` disimpan dalam **`EPSG:4326` (WGS 84)** agar seragam dengan GeoJSON (`CRS84`) dan Leaflet.js.
- **Transformasi Metrik (`EPSG:32748`):** Seluruh perhitungan jarak meter (`ST_DWithin`, `ST_Distance`), radius buffer (`ST_Buffer`), panjang transek (`ST_Length`), dan luas hektare (`ST_Area / 10000.0`) dieksekusi dengan transformasi eksplisit `ST_Transform(geom, 32748)` (WGS 84 / UTM Zone 48S).
- **Validitas Geometri & Indeks:** Setiap tabel memiliki `CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)` serta indeks spasial **`GiST`**.

---

## 2. DAFTAR TABEL & SPESIFIKASI KOLOM

### A. Tabel Data Dinamis Lapangan (CRUD Persisten WebGIS)

#### 1. `public.monitoring_mangrove`
Mencatat hasil pengamatan kesehatan tajuk mangrove di lapangan.
- `id` (`SERIAL PRIMARY KEY`)
- `nama_lokasi` (`VARCHAR(150) NOT NULL`)
- `desa` (`VARCHAR(100) NOT NULL`)
- `id_batas_desa` (`INTEGER REFERENCES batas_desa(id) ON DELETE SET NULL`, diisi otomatis via `ST_Within`)
- `tanggal_monitoring` (`DATE NOT NULL`)
- `kondisi_mangrove` (`VARCHAR(30) CHECK IN ('Sehat', 'Waspada', 'Kritis')`)
- `nilai_ndvi` (`NUMERIC(5,3) CHECK (-1.0 .. 1.0)`)
- `catatan` (`TEXT`), `sumber_data` (`VARCHAR(150)`), `status_verifikasi` (`VARCHAR(60)`)
- `created_by` (`VARCHAR(100)`), `geom` (`geometry(Point, 4326) NOT NULL`), `created_at`, `updated_at`

#### 2. `public.data_penanaman`
Mencatat realisasi penanaman bibit mangrove KTH.
- `id` (`SERIAL PRIMARY KEY`)
- `nama_kegiatan` (`VARCHAR(150) NOT NULL`)
- `desa` (`VARCHAR(100) NOT NULL`)
- `id_batas_desa` (`INTEGER REFERENCES batas_desa(id) ON DELETE SET NULL`)
- `tanggal_tanam` (`DATE NOT NULL`)
- `jenis_mangrove` (`VARCHAR(120) NOT NULL`)
- `jumlah_bibit` (`INTEGER CHECK (jumlah_bibit > 0 AND jumlah_bibit <= 5000000)`)
- `kondisi_penanaman` (`VARCHAR(50) CHECK IN ('Baru Tanam', 'Tumbuh Baik', 'Perlu Penyulaman', 'Terdampak Abrasi')`)
- `catatan`, `sumber_data`, `status_verifikasi`, `created_by`, `geom` (`geometry(Point, 4326) NOT NULL`), `created_at`, `updated_at`

#### 3. `public.data_abrasi_lapangan`
Mencatat temuan perubahan garis pantai atau kerusakan tajuk lapangan.
- **Konsistensi Geometri:** Menggunakan tipe **`POINT (SRID 4326)`** mengikuti skema `titik_abrasi` pada `data/templates/template_digitasi.gpkg`.
- Kolom: `id`, `nama_lokasi`, `desa`, `id_batas_desa` (FK), `tanggal_pengamatan`, `jenis_perubahan` (`'Abrasi' | 'Akresi' | 'Stabil' | 'Kerusakan Tajuk'`), `tingkat_perubahan` (`'Ringan' | 'Sedang' | 'Berat'`), `catatan`, `sumber_data`, `status_verifikasi`, `created_by`, `geom` (`geometry(Point, 4326)`), `created_at`, `updated_at`.

---

### B. Tabel Referensi Spasial (Impor Dataset Tervalidasi)

4. **`public.batas_desa`** — 8 poligon desa Kec. Pasir Sakti (`geometry(MultiPolygon, 4326)`), lengkap dengan atribut P5/P6 (`luas_masker_mangrove_ha`, `pct_mangrove_sehat`, `luas_sehat_ha`, `luas_waspada_ha`, `luas_kritis_ha`, `peringatan_dini`).
5. **`public.prioritas_rehabilitasi`** — 964 grid AHP `100m x 100m` (`geometry(Polygon, 4326)`), mempertahankan skor Saaty (`CR=0,0065`), kelas `Tinggi/Sedang/Rendah`, dan estimasi batas atas `kebutuhan_bibit`.
6. **`public.transek_dsas`** — 102 transek garis pantai (`geometry(LineString, 4326)`), mempertahankan nilai `epr_m_thn`, `nsm_m`, serta `status_verifikasi = 'indikatif_belum_verifikasi'` pada 58 transek segmen tengah.
7. **`public.titik_kth_indikatif`** — 3 titik literatur KTH (`geometry(Point, 4326)`) dengan `status_verifikasi = 'indikatif_belum_verifikasi'` dan catatan hasil audit *Point-in-Polygon* (tidak ada pembuatan koordinat fiktif).

---

## 3. KEBIJAKAN KEAMANAN & DATA

- Operasi tulis (`INSERT`, `UPDATE`, `DELETE`) pada tabel CRUD hanya dilakukan oleh Express API setelah memverifikasi token autentikasi operator / Supabase Auth JWT.
- Browser tidak pernah terhubung langsung ke PostgreSQL dan tidak pernah menyimpan kredensial database atau `service_role` key.
