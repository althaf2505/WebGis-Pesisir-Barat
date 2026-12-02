# AUDIT AWAL PROYEK

Tanggal audit: 2026-11-26  
Direktori kerja: `d:\Downloads\UAP SIG PROJECT`

## 1. Kondisi Awal Workspace
- Pada saat inisialisasi proyek di `d:\Downloads\UAP SIG PROJECT`, direktori kerja dalam kondisi **kosong (0 berkas)** dan proyek dibangun bersih dari awal sesuai arahan pengguna (tidak menyalin berkas dari folder lama di luar workspace).
- Snapshot kondisi awal disimpan di `backup_sebelum_final/` untuk menjaga keterlacakan prosedur audit.

## 2. Status Data Sintetis / `[SIMULASI]`
- Jumlah layer sintetis atau berlabel `[SIMULASI]` pada kondisi awal di workspace ini: **0**.
- Sesuai aturan proyek (**OVERRIDE DATA #1**), seluruh hasil akhir (`.qgz`, `outputs/`, `webgis/`, tabel, dan dokumentasi) hanya boleh memuat **data nyata dengan sumber tercatat** atau layer kosong berstatus `"BELUM TERSEDIA"` / `"BELUM DIDIGITASI"`.
- Data sintetis hanya diizinkan berada di folder `tests/` untuk pengujian unit skrip.

## 3. Rencana Penggantian / Pengisian Data Nyata (Tahap A)
| Komponen | Sumber Target (Terbuka / Primer) | Status Awal | Rencana |
|---|---|---|---|
| Batas Kecamatan & Desa | HDX COD-AB / geoBoundaries / GADM / OSM Overpass | Belum diunduh | Verifikasi akses HTTP, pilih sumber paling akurat & lengkap untuk Pasir Sakti & sekitar |
| Jaringan Jalan, Sungai, Bangunan, Garis Pantai, Dermaga | OpenStreetMap (Overpass API) | Belum diunduh | Unduh langsung untuk AOI non-persegi |
| Masker Mangrove | ESA WorldCover 2021 (kelas 95) & Global Mangrove Watch v3 | Belum diunduh | Unduh & bandingkan selisih luas antar sumber |
| Elevasi / DEM | Copernicus DEM GLO-30 | Belum diunduh | Unduh untuk AOI |
| Citra Dinamis Bulanan (2026-03 s.d. 2026-09 + demo 2026-10) | Sentinel-2 L2A (Earth Search / Planetary Computer STAC) | Belum diunduh | Tahap B |
| Statistik Mangrove Resmi | BPS Kab. Lampung Timur / Prov. Lampung | Belum dicek | Verifikasi akses |
| Titik KTH, Titik Penanaman, Titik Abrasi, Area Rehabilitasi, Titik Validasi | Data primer / digitasi mandiri oleh pengguna | Kosong (0 objek) | Sediakan template GeoPackage + form + `PENGAMBILAN_DATA_LAPANGAN.md`; biarkan kosong (`BELUM DIDIGITASI` / `BELUM TERSEDIA`) |
