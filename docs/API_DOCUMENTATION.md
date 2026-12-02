# DOKUMENTASI REST API & QUERY SPASIAL POSTGIS (`API_DOCUMENTATION.md`)

**Base URL Lokal:** `http://localhost:3000` (Same-origin pada Vercel, tanpa hardcode `localhost` di frontend).  
**Format Pertukaran Spasial:** GeoJSON (`EPSG:4326`) & JSON terstruktur.  
**Keamanan Operasi Tulis (`POST`, `PUT`, `DELETE`):** Wajib menyertakan header `Authorization: Bearer <token>` (diperoleh dari `/api/auth/login` atau JWT Supabase Auth). Permintaan anonim ditolak dengan `HTTP 401`.

---

## 1. ENDPOINT SISTEM & AUTENTIKASI

| Method | Path | Auth | Deskripsi |
|---|---|---|---|
| `GET` | `/api/health` | Publik | Memeriksa status Express API, `DATABASE_URL`, koneksi PostgreSQL, dan `PostGIS_Version()`. |
| `POST` | `/api/auth/login` | Publik | Memverifikasi `access_code` terhadap `OPERATOR_ACCESS_CODE` (timing-safe) dan menerbitkan token sesi HMAC-SHA256 stateless (masa berlaku 8 jam). |
| `GET` | `/api/auth/status` | Bearer | Memvalidasi token operator atau Supabase Auth JWT yang sedang aktif. |

---

## 2. ENDPOINT CRUD DATA LAPANGAN PERSISTEN

Berlaku seragam untuk tiga modul:
- **Monitoring Mangrove:** `/api/monitoring` (`nama_lokasi`, `desa`, `tanggal_monitoring`, `kondisi_mangrove` [`Sehat|Waspada|Kritis`], `nilai_ndvi` [`-1..1`], `latitude`, `longitude`, `status_verifikasi`, `catatan`)
- **Data Penanaman KTH:** `/api/penanaman` (`nama_kegiatan`, `desa`, `tanggal_tanam`, `jenis_mangrove`, `jumlah_bibit` [`1..5000000`], `kondisi_penanaman` [`Baru Tanam|Tumbuh Baik|Perlu Penyulaman|Terdampak Abrasi`], `latitude`, `longitude`, `status_verifikasi`, `catatan`)
- **Abrasi Lapangan:** `/api/abrasi` (`nama_lokasi`, `desa`, `tanggal_pengamatan`, `jenis_perubahan` [`Abrasi|Akresi|Stabil|Kerusakan Tajuk`], `tingkat_perubahan` [`Ringan|Sedang|Berat`], `latitude`, `longitude`, `status_verifikasi`, `catatan`)

| Method | Path | Parameter / Body | Mekanisme Database & Validasi |
|---|---|---|---|
| `GET` | `/api/{modul}` | `?desa=...&q=...&limit=100&offset=0` | Pagination, pencarian `ILIKE`, filter desa, mengembalikan `items` + `geojson` (`FeatureCollection` via `ST_AsGeoJSON`). |
| `GET` | `/api/{modul}/:id` | `id` integer positif | Mengambil 1 baris & GeoJSON `Feature` (`404` jika tidak ditemukan). |
| `POST` | `/api/{modul}` | JSON payload + Bearer Token | Validasi lat/lon Pasir Sakti (tolak pertukaran lat/lon & koordinat luar area), transaksi `BEGIN..COMMIT`, simpan via `ST_SetSRID(ST_MakePoint($lon, $lat), 4326)`, auto-deteksi `id_batas_desa` via `ST_Within`. |
| `PUT` | `/api/{modul}/:id` | `id` + JSON payload + Bearer | Validasi penuh, `SELECT ... FOR UPDATE` dalam transaksi, perbarui atribut & geometri baru, hitung ulang `id_batas_desa` via `ST_Within`. |
| `DELETE` | `/api/{modul}/:id` | `id` + Bearer Token | Transaksi `DELETE ... RETURNING id`; mengembalikan `404` bila ID tidak ada. |

---

## 3. ENDPOINT REFERENSI SPASIAL

- `GET /api/referensi/batas-desa` — 8 poligon desa dari tabel `batas_desa`.
- `GET /api/referensi/prioritas?desa=...&kelas=...&limit=1000&offset=0` — Grid AHP dari `prioritas_rehabilitasi`.
- `GET /api/referensi/transek?desa=...&limit=200&offset=0` — Transek DSAS dari `transek_dsas`.

---

## 4. ENDPOINT QUERY & ANALISIS SPASIAL POSTGIS

### Query 1 — Analisis Radius Lokasi (`GET /api/spatial/buffer?lat=-5.5105&lng=105.8165&radius_m=1000`)
- **Tujuan Analisis:** Mengidentifikasi kerawanan dan potensi rehabilitasi di sekitar titik koordinat tertentu dalam radius meter yang akurat.
- **Operasi PostGIS:** `ST_SetSRID`, `ST_MakePoint`, `ST_Transform(..., 32748)`, `ST_Buffer`, `ST_DWithin`, `ST_Intersection`, `ST_Area`, `ST_Distance`.
- **SQL Inti:**
  ```sql
  WHERE ST_DWithin(ST_Transform(p.geom, 32748), ST_Transform(ST_SetSRID(ST_MakePoint($1, $2), 4326), 32748), $3)
  ```
- **Output:** Poligon buffer GeoJSON (`buffer_geojson`), luas zona buffer (`ha`), jumlah grid `Tinggi / Sedang / Rendah`, luas irisan (`ha`), luas penuh grid (`ha`), estimasi kebutuhan bibit, jumlah transek DSAS + rata-rata EPR, jumlah titik monitoring/penanaman/abrasi/KTH indikatif dalam radius, serta GeoJSON grid beririsan.
- **Contoh Interpretasi:** Radius `1.000 m` di pesisir utara Mulyo Sari (`-5.5105, 105.8165`) menjangkau zona buffer seluas ~`314,16 ha` dan menampilkan jumlah grid prioritas tinggi yang perlu ditangani KTH Pesisir Mulyo.

### Query 2 — Analisis Prioritas per Desa (`GET /api/spatial/village-summary?desa=Mulyo%20Sari` atau `desa=all`)
- **Tujuan Analisis:** Menghitung statistik prioritas rehabilitasi dan aktivitas lapangan per wilayah administrasi desa tanpa penghitungan ganda.
- **Operasi PostGIS:** `ST_Intersects`, `DISTINCT ON (p.id_grid)` (untuk agregasi `all` memilih irisan terluas agar 1 grid tidak terhitung dua kali di perbatasan), `ST_Intersection`, `ST_Area(ST_Transform(..., 32748)) / 10000.0`, dan `ST_Within` untuk titik lapangan.
- **Catatan Konsistensi:** Sistem menampilkan baik **luas irisan di dalam poligon darat COD-AB** maupun **luas penuh grid (1 ha/grid)** karena 51 grid intertidal memanjang keluar dari poligon darat desa.

### Query 3 — Cari Data dalam Wilayah / Point-in-Polygon (`GET /api/spatial/point-in-polygon?desa=Labuhan%20Ratu`)
- **Tujuan Analisis:** Menginventarisasi seluruh titik monitoring, penanaman, abrasi, serta titik indikatif KTH yang secara geometris berada di dalam poligon desa terpilih.
- **Operasi PostGIS:** `ST_Covers(batas_desa.geom, titik.geom)`.
- **Contoh Interpretasi:** Saat `desa=Labuhan Ratu` dipilih, titik `KTH Muara Jaya (Indikatif)` terdeteksi berada di dalam poligon (`ST_Covers = true`), sedangkan saat `desa=Purworejo` atau `desa=Mulyo Sari` dipilih, kedua titik literatur KTH Purworejo Asri dan Pesisir Mulyo tidak muncul karena audit geometri membuktikan titik literatur tersebut jatuh di Kec. Sragi.

### Query 4 — Ringkasan Validitas Sistem (`GET /api/spatial/summary`)
- Menghitung total fitur `ST_IsValid(geom)` pada ke-7 tabel PostGIS serta total bibit tertanam dari `data_penanaman`.
