"""
Penyelarasan statistik_dashboard.json dengan hasil audit metodologi final:
- Memuat 7 bulan lengkap (Maret - September 2026) dengan metadata kualitas
- Menambahkan objek baseline_september_2026 sesuai instruksi Tugas 3
- Menambahkan peringatan metodologis sesuai Tugas 4
"""
import json
import os

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
STATS_PATH = os.path.join(ROOT_DIR, "webgis", "data", "statistik_dashboard.json")

with open(STATS_PATH, "r", encoding="utf-8") as f:
    stats = json.load(f)

# 1. Update ringkasan_umum dengan area referensi raster 111.68 ha
stats["ringkasan_umum"]["area_referensi_raster_ha"] = 111.68
stats["ringkasan_umum"]["jumlah_piksel_referensi"] = 11168

# 2. Update tren_kesehatan_bulanan memuat 7 bulan lengkap
tren_7_bulan = [
    {
        "periode": "2026-03",
        "nama_bulan": "Maret 2026",
        "cakupan_data_pct": 19.60,
        "cakupan_bebas_awan_pct": 19.60,
        "status_kualitas": "Rendah",
        "luas_sehat_ha": 18.76,
        "luas_waspada_ha": 1.01,
        "luas_kritis_ha": 2.12,
        "pct_sehat": 16.80,
        "catatan_kualitas": "Kualitas pengamatan rendah akibat tutupan awan kumulus pesisir mencapai 80,4% dan over-koreksi radiometrik."
    },
    {
        "periode": "2026-04",
        "nama_bulan": "April 2026",
        "cakupan_data_pct": 21.17,
        "cakupan_bebas_awan_pct": 21.17,
        "status_kualitas": "Rendah",
        "luas_sehat_ha": 18.97,
        "luas_waspada_ha": 1.05,
        "luas_kritis_ha": 3.62,
        "pct_sehat": 16.99,
        "catatan_kualitas": "Kualitas pengamatan rendah akibat tutupan awan kumulus pesisir mencapai 78,8% dan over-koreksi radiometrik."
    },
    {
        "periode": "2026-05",
        "nama_bulan": "Mei 2026",
        "cakupan_data_pct": 14.82,
        "cakupan_bebas_awan_pct": 14.82,
        "status_kualitas": "Rendah",
        "luas_sehat_ha": 9.71,
        "luas_waspada_ha": 0.44,
        "luas_kritis_ha": 6.40,
        "pct_sehat": 8.69,
        "catatan_kualitas": "Kualitas pengamatan rendah akibat tutupan awan kumulus pesisir mencapai 85,2% dan pasang purnama (spring tide)."
    },
    {
        "periode": "2026-06",
        "nama_bulan": "Juni 2026",
        "cakupan_data_pct": 57.27,
        "cakupan_bebas_awan_pct": 57.27,
        "status_kualitas": "Terbatas",
        "luas_sehat_ha": 55.16,
        "luas_waspada_ha": 1.79,
        "luas_kritis_ha": 7.01,
        "pct_sehat": 49.39,
        "catatan_kualitas": "Cakupan cerah meningkat (57,27%), namun 57,6% kanopi lebat terpotong oleh clipping radiometrik Red <= 0."
    },
    {
        "periode": "2026-07",
        "nama_bulan": "Juli 2026",
        "cakupan_data_pct": 69.99,
        "cakupan_bebas_awan_pct": 69.99,
        "status_kualitas": "Terbatas",
        "luas_sehat_ha": 67.36,
        "luas_waspada_ha": 1.40,
        "luas_kritis_ha": 9.40,
        "pct_sehat": 60.32,
        "catatan_kualitas": "Cakupan bebas awan 69,99%, namun 81,6% kanopi mengalami over-koreksi radiometrik aerosol pesisir."
    },
    {
        "periode": "2026-08",
        "nama_bulan": "Agustus 2026",
        "cakupan_data_pct": 83.66,
        "cakupan_bebas_awan_pct": 83.66,
        "status_kualitas": "Terbatas",
        "luas_sehat_ha": 81.61,
        "luas_waspada_ha": 1.95,
        "luas_kritis_ha": 9.87,
        "pct_sehat": 73.07,
        "catatan_kualitas": "Cakupan bebas awan 83,66%, namun 75,7% kanopi memiliki Red negatif akibat over-subtraction aerosol."
    },
    {
        "periode": "2026-09",
        "nama_bulan": "September 2026",
        "cakupan_data_pct": 100.0,
        "cakupan_bebas_awan_pct": 100.0,
        "status_kualitas": "Baseline awal",
        "luas_sehat_ha": 83.35,
        "luas_waspada_ha": 7.31,
        "luas_kritis_ha": 21.02,
        "pct_sehat": 74.63,
        "catatan_kualitas": "Cakupan bebas awan 100%, 89,09% piksel berada dalam rentang (-1,1) dengan median 0,8597. Ditetapkan sebagai baseline awal."
    }
]
stats["tren_kesehatan_bulanan"] = tren_7_bulan

# 3. Tambahkan informasi Baseline September 2026 (Tugas 3)
stats["baseline_september_2026"] = {
    "bulan": "September 2026",
    "area_referensi_raster_ha": 111.68,
    "jumlah_piksel_referensi": 11168,
    "piksel_ndvi_rentang_min1_1": 9950,
    "proporsi_piksel_rentang_min1_1_pct": 89.09,
    "label_proporsi": "Proporsi piksel dengan NDVI dalam rentang (-1,1)",
    "median_ndvi_subset": 0.8597,
    "rata_rata_ndvi_subset": 0.6551,
    "piksel_clipped_1": 1123,
    "piksel_clipped_min1": 95,
    "status_kualitas": "Baseline awal",
    "keterangan_metodologis": "Maret–Agustus 2026 memiliki keterbatasan kualitas pengamatan dan radiometrik. Perbandingan antarbulan belum dapat digunakan untuk menyimpulkan tren kesehatan mangrove. September 2026 digunakan sebagai baseline awal, bukan validasi kesehatan lapangan.",
    "catatan_radiometrik": "Hasil ini belum membuktikan seluruh piksel memiliki reflektansi permukaan yang valid secara radiometrik. September 2026 digunakan sebagai baseline awal kondisi tutupan tajuk, bukan validasi diagnosis kesehatan lapangan."
}

# Simpan kembali statistik_dashboard.json dengan format rapi
with open(STATS_PATH, "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=2, ensure_ascii=False)

print(f"Sukses memperbarui: {STATS_PATH}")
print(f"Total bulan di tren_kesehatan_bulanan: {len(stats['tren_kesehatan_bulanan'])}")
print(f"Kunci baseline_september_2026 terdaftar: {list(stats['baseline_september_2026'].keys())}")
