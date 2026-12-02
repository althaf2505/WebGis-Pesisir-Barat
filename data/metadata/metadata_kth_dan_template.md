# DOKUMENTASI METADATA DAN PETUNJUK DATA PRIMER KTH
**Kelompok Tani Hutan (KTH) dan Template Digitasi Mandiri**
*Wilayah: Kecamatan Pasir Sakti, Kabupaten Lampung Timur*

## 1. Prinsip Pemisahan Data Literatur dan Data Koordinat Aktual
Sesuai kaidah integritas geospasial:
- **Tabel Profil KTH** (`data/processed/kth/profil_kth_literatur.csv`) merupakan sintesis informasi kelembagaan dari publikasi akademik (Dea Annisa Salsabila 2024, Kusuma et al. 2022, Safe'i et al. 2020) yang mencatat keberadaan kelompok tani pelaksana rehabilitasi hutan mangrove di Register 15 (Resort Muara Sekampung KPHL Gunung Balak).
- **Koordinat Spasial Aktual**: Seluruh layer spasial di dalam `data/templates/template_digitasi.gpkg` **BERSTATUS KOSONG (0 OBJEK)**. Tidak ada koordinat fiktif atau titik acak yang dimasukkan ke dalam basis data sebelum adanya kegiatan survei lapangan langsung (*GPS ground-survey*).

---

## 2. Struktur Layer Template Digitasi Lapangan (`template_digitasi.gpkg`)

| Nama Layer | Tipe Geometri | Jumlah Fitur | Status Keterisian | Skema Atribut Utama |
|---|---|---|---|---|
| `pembibitan_basecamp_kth` | Point | 0 | **BELUM TERSEDIA** | `id_kth`, `nama_kelompok`, `desa`, `kapasitas_bibit`, `jenis_bibit`, `tahun_data`, `sumber_digitasi`, `keterangan` |
| `titik_penanaman` | Point | 0 | **BELUM DIDIGITASI** | `id_objek`, `desa`, `jenis_mangrove`, `jumlah_bibit`, `tanggal`, `tahun_data`, `sumber_digitasi`, `keterangan` |
| `titik_abrasi` | Point | 0 | **BELUM DIDIGITASI** | `id_objek`, `desa`, `tingkat_abrasi`, `estimasi_mundur_m`, `tanggal`, `tahun_data`, `sumber_digitasi`, `keterangan` |
| `area_rehabilitasi` | MultiPolygon | 0 | **BELUM DIDIGITASI** | `id_objek`, `desa`, `status_tumbuh`, `luas_ha`, `tahun_tanam`, `tahun_data`, `sumber_digitasi`, `keterangan` |
| `titik_validasi` | Point | 0 | **BELUM DIDIGITASI** | `id_titik`, `desa`, `kelas_lapangan`, `persen_kanopi`, `tanggal_survei`, `kode_foto_vegetasi`, `tahun_data`, `sumber`, `catatan` |

---

## 3. Prosedur Survei dan Pengisian Data Lapangan
1. **Perekaman Koordinat**: Menggunakan GPS genggam (*handheld*) atau aplikasi mobile GIS (QField / Mergin Maps) dengan datum WGS 84 (EPSG:4326 atau langsung ditransformasikan ke UTM 48S EPSG:32748).
2. **Formulir Isian**: Form atribut telah dikonfigurasi dengan tipe data numerik dan teks standar agar tidak terjadi galat input.
3. **Dokumentasi Lapangan**: Setiap titik validasi dan penanaman wajib menyertakan kode foto georeferensi (*geotagged photos*) kanopi dan substrat pantai.
"""
