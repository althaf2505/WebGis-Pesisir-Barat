# PANDUAN PENGGUNA WEBGIS SI-PPEM MANGROVE PASIR SAKTI (`USER_MANUAL.md`)

**Judul Sistem:** Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS.

---

## 1. MENJALANKAN APLIKASI SECARA LOKAL

1. Pastikan Node.js `>= 20` terpasang dan dependensi sudah diinstal (`npm install`).
2. Salin `.env.example` menjadi `.env`, isi `DATABASE_URL` (Supabase Transaction Pooler port `6543`), `AUTH_SECRET`, dan `OPERATOR_ACCESS_CODE`.
3. Impor skema & data referensi PostGIS (cukup satu kali):
   ```powershell
   npm run db:import
   ```
4. Jalankan server Express lokal:
   ```powershell
   npm start
   ```
5. Buka browser ke `http://localhost:3000`.

---

## 2. PANDUAN 5 TAB UTAMA & FITUR BARU

1. **Tab 1 — Beranda:** KPI Wilayah (`12.206 ha`), Masker Mangrove (`111,68 ha`), Garis Pantai (`10,24 km`), Kebutuhan Bibit Prioritas Tinggi (`1.195.436` btg), kartu Baseline September 2026 + Klasifikasi P2 QGIS (`54,69 ha Sehat / 0,98 ha Waspada / 56,01 ha Kritis`), Mini-map, dan 5 grafik Chart.js.
2. **Tab 2 — Peta Interaktif WebGIS:**
   - **Panel Layer (6 Grup, 17 Checkbox):** Termasuk P1 (Administrasi/OSM), P2 (Kesehatan Tajuk), P3 (Transek DSAS), P4 (Grid Prioritas AHP + Posko KTH indikatif), P5 (Koroplet % Sehat), P6 (Simbol Kritis), serta 3 layer dinamis PostGIS (`Monitoring`, `Penanaman`, `Abrasi`).
   - **Panel Data Monitoring & Tanam Lapangan (CRUD PostGIS):**
     * Klik **Login Operator** untuk membuka mode tulis.
     * Pilih jenis data (`Monitoring`, `Penanaman`, atau `Abrasi`), klik **Pilih Titik di Peta** untuk menandai lokasi langsung di peta, isi atribut, lalu klik **Simpan ke PostGIS**.
     * Gunakan tombol **Lihat**, **Edit**, atau **Hapus** (dengan konfirmasi) pada tabel maupun popup marker.
   - **Panel Analisis dan Query Spasial (PostGIS):**
     * **Analisis Radius Lokasi:** Klik titik pusat di peta + isi radius (meter) $\rightarrow$ **Jalankan Buffer** untuk memvisualisasikan poligon buffer dan statistik grid/titik dari PostGIS (`ST_DWithin` + `ST_Buffer` `EPSG:32748`).
     * **Analisis Prioritas per Desa:** Pilih desa $\rightarrow$ **Prioritas Desa (`ST_Intersects`)** untuk menghitung jumlah grid, luas irisan vs penuh, estimasi bibit, dan grafik per kelas.
     * **Cari Data dalam Wilayah:** Pilih desa $\rightarrow$ **Cari Titik dalam Wilayah (`ST_Covers`)** untuk memeriksa titik lapangan dan posisi geometris titik KTH.
3. **Tab 3 — Analisis & Metodologi:** Simulator Interaktif AHP Saaty (`CR=0,0065`, `269/676/19 ha`), Neraca Tutupan Lahan, Deret Waktu NDVI, dan DSAS P3.
4. **Tab 4 — Katalog & Unduh Peta:** Pratinjau lightbox dan unduhan PDF/PNG 300 DPI untuk peta P1–P6 & Tutupan Lahan.
5. **Tab 5 — Profil Wilayah & KTH:** Profil Mulyo Sari (Utara), Purworejo (Tengah), Labuhan Ratu (Selatan), serta catatan audit *Point-in-Polygon* untuk 3 KTH indikatif literatur.
