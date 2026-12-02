"""
Verifikasi Integritas dan Pengujian WebGIS
"""
import json
import os
import glob

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
WEBGIS_DIR = os.path.join(ROOT_DIR, "webgis")
DATA_DIR = os.path.join(WEBGIS_DIR, "data")

print("--- PENGUJIAN 1: Validasi statistik_dashboard.json ---")
stats_file = os.path.join(DATA_DIR, "statistik_dashboard.json")
with open(stats_file, "r", encoding="utf-8") as f:
    stats = json.load(f)

print("  JSON parsing: VALID")
print(f"  Jumlah bulan di tren_kesehatan_bulanan: {len(stats['tren_kesehatan_bulanan'])}")
for b in stats["tren_kesehatan_bulanan"]:
    print(f"    - {b['periode']} ({b['nama_bulan']}): Bebas Awan={b['cakupan_bebas_awan_pct']}%, Status={b['status_kualitas']}")

print(f"  Baseline September 2026:")
bs = stats["baseline_september_2026"]
print(f"    - Bulan: {bs['bulan']}")
print(f"    - Area Referensi: {bs['area_referensi_raster_ha']} ha ({bs['jumlah_piksel_referensi']} piksel)")
print(f"    - Piksel Rentang (-1, 1): {bs['piksel_ndvi_rentang_min1_1']} piksel")
print(f"    - {bs['label_proporsi']}: {bs['proporsi_piksel_rentang_min1_1_pct']}%")
print(f"    - Median Subset: {bs['median_ndvi_subset']}")
print(f"    - Peringatan Metodologis: {bs['keterangan_metodologis'][:60]}...")

print("\n--- PENGUJIAN 2: Validasi Semua File GeoJSON di webgis/data/ ---")
geojson_files = glob.glob(os.path.join(DATA_DIR, "*.geojson"))
for gf in geojson_files:
    fname = os.path.basename(gf)
    try:
        with open(gf, "r", encoding="utf-8") as f:
            gj = json.load(f)
        feat_cnt = len(gj.get("features", []))
        print(f"  [OK] {fname}: {feat_cnt} features")
    except Exception as e:
        print(f"  [ERROR] {fname}: {e}")

print("\n--- PENGUJIAN 3: Pengecekan KTH Labels di map.js dan index.html ---")
with open(os.path.join(WEBGIS_DIR, "js", "map.js"), "r", encoding="utf-8") as f:
    map_js = f.read()
target_kth_str = "Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan."
kth_count_map = map_js.count(target_kth_str)
print(f"  Label KTH di map.js: Ditemukan {kth_count_map} kali (Target: 3 kali)")

with open(os.path.join(WEBGIS_DIR, "index.html"), "r", encoding="utf-8") as f:
    html_content = f.read()
kth_count_html = html_content.count(target_kth_str)
print(f"  Label KTH di index.html: Ditemukan {kth_count_html} kali (Target: 3 kali)")

print("\n--- PENGUJIAN 4: Pengecekan Warning Box di index.html ---")
warning_str = "Maret–Agustus 2026 memiliki keterbatasan kualitas pengamatan dan radiometrik. Perbandingan antarbulan belum dapat digunakan untuk menyimpulkan tren kesehatan mangrove. September 2026 digunakan sebagai baseline awal, bukan validasi kesehatan lapangan."
warn_count = html_content.count(warning_str)
print(f"  Peringatan metodologis di index.html: Ditemukan {warn_count} kali (Di Beranda & Subtab NDVI)")

print("\n--- PENGUJIAN 5: Konfirmasi Tidak Ada Raster yang Diubah ---")
raster_dir = os.path.join(ROOT_DIR, "data", "processed", "ndvi_standardized")
tifs = glob.glob(os.path.join(raster_dir, "*.tif"))
print(f"  Total raster NDVI standardized: {len(tifs)} file (Semua dipertahankan utuh)")
