# Panduan Pengambilan Data Lapangan & Primer (Non-Pribadi)

Dokumen ini memandu pengumpulan data primer dari lapangan maupun wawancara kelembagaan KTH tanpa memuat data pribadi (dilarang mencatat nama individu, NIK, alamat rumah, foto wajah/orang, atau pelat nomor kendaraan).

## 1. Template Wawancara Kelembagaan KTH
Isi satu baris per kelompok di `data/templates/template_wawancara_kth.csv` (lalu simpan salinan hasil isian di `data/raw/kth_terverifikasi.csv`).

Pertanyaan terstruktur untuk penyuluh/pengurus kelompok (catat hanya informasi kelembagaan & spasial):
1. **Nama Kelompok / KTH**: nama resmi kelompok (contoh: `KTH Pantai Lestari` — bukan nama ketua/anggota).
2. **Desa Wilayah Kerja**: nama desa di Kecamatan Pasir Sakti.
3. **Koordinat Basecamp / Pembibitan (EPSG:4326)**: lintang & bujur (`lat`, `lon`) diambil dengan GPS HP/Avenza di lokasi pembibitan/sekretariat (bukan alamat rumah pribadi).
4. **Kapasitas Pembibitan (bibit/siklus)** & **Jenis Mangrove Utama** (mis. *Rhizophora mucronata*, *Rhizophora apiculata*, *Avicennia marina*).
5. **Luas Kelolaan Indikatif (ha)** & **Tahun Mulai Aktif**.
6. **Kendala Utama Lapangan**: abrasi, hama teritip/kepiting, perubahan salinitas, akses bibit, atau batas kelola.
7. **Sumber Informasi**: `Wawancara Kelembagaan KTH / Penyuluh KPH` + tanggal.

## 2. Template Form Titik Validasi Kesehatan Mangrove & Penutupan Lahan
Selama titik validasi lapangan belum diisi, seluruh klasifikasi kesehatan mangrove berstatus **"BELUM DIVALIDASI"** dan ambang NDVI berstatus **"BELUM DIKALIBRASI"**.

Gunakan `data/templates/template_titik_validasi.csv` (atau layer `titik_validasi` pada `data/templates/template_digitasi.gpkg`):
- `id_titik`: kode unik (mis. `VAL-001`)
- `lat`, `lon`: koordinat WGS 84 (`EPSG:4326`), akurasi GPS <= 10 m
- `desa`: nama desa
- `kelas_lapangan`: salah satu dari `Sehat`, `Waspada`, `Kritis`, `Non-Mangrove`
  - **Sehat**: kanopi rapat (>70%), daun hijau segar, regenerasi anakan baik
  - **Waspada**: kanopi sedang (40–70%), sebagian menguning/terganggu atau ada pembukaan kecil
  - **Kritis**: kanopi jarang (<40%), pohon mati/rebah, terabrasi parah, atau tambak terbuka bekas mangrove
- `persen_kanopi_estimasi`: angka 0–100 (estimasi visual di plot 10x10 m)
- `tanggal_survei`: format `YYYY-MM-DD`
- `kode_foto_vegetasi`: kode/nama file foto **hanya tegakan vegetasi/substrat, DILARANG ada orang atau pelat kendaraan**
- `catatan_lapangan`: kondisi substrat, pasang surut saat pengamatan, gangguan
- `sumber`: mis. `Survei Lapangan Tim SIG`

## 3. Panduan Digitasi Mandiri di QGIS (`data/templates/template_digitasi.gpkg`)
Buka `data/templates/template_digitasi.gpkg` di QGIS bersama basemap citra resolusi tinggi (mis. Google Satellite / Bing Aerial / Esri World Imagery):
1. Aktifkan *Toggle Editing* pada salah satu dari 4 layer:
   - `titik_penanaman` (Point, EPSG:32748)
   - `titik_abrasi` (Point, EPSG:32748)
   - `area_rehabilitasi` (Polygon, EPSG:32748)
   - `pembibitan_basecamp_kth` (Point, EPSG:32748)
2. Isi form atribut wajib (tidak boleh ada data pribadi):
   - `sumber_digitasi`: cantumkan sumber citra/tahun atau URL berita/laporan resmi
   - `tahun_data`: tahun objek/kejadian
   - `keterangan`: ringkasan singkat (mis. `Rehabilitasi gagal tumbuh`, `Tebing pantai tererosi`)
3. Simpan edit (*Save Layer Edits*), lalu jalankan ulang skrip pipeline agar jumlah objek terhitung otomatis.
