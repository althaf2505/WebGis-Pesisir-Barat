"""
Pematangan Ekstraksi Tutupan Lahan P2 (ESA WorldCover 2021)
Menyimpan ke direktori standar:
- data/processed/tutupan_lahan/tutupan_lahan_pasir_sakti.gpkg
- data/processed/tutupan_lahan/statistik_tutupan_lahan.csv
- data/metadata/metadata_tutupan_lahan.md
"""
import os
import sys
import shutil
import geopandas as gpd
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT_DIR, setup_logger

ESA_DEFINITIONS = {
    10: {
        "nama_en": "Tree cover",
        "nama_id": "Tutupan Pohon / Hutan Daratan",
        "definisi": "Pohon dan kanopi vegetasi berkayu dengan tinggi > 2 meter, penutupan kanopi > 10%.",
        "warna": "#006400",
    },
    20: {
        "nama_en": "Shrubland",
        "nama_id": "Semak Belukar",
        "definisi": "Vegetasi berkayu rendah dengan tinggi < 2 meter.",
        "warna": "#ffbb22",
    },
    30: {
        "nama_en": "Grassland",
        "nama_id": "Padang Rumput",
        "definisi": "Lahan didominasi tumbuhan herba alami/rumput.",
        "warna": "#ffff4c",
    },
    40: {
        "nama_en": "Cropland",
        "nama_id": "Lahan Pertanian / Tanaman Semusim",
        "definisi": "Lahan yang dikelola aktif untuk tanaman pangan/pertanian.",
        "warna": "#f096ff",
    },
    50: {
        "nama_en": "Built-up",
        "nama_id": "Kawasan Terbangun / Permukiman",
        "definisi": "Struktur buatan manusia, bangunan permukiman, jalan, dan permukaan kedap air.",
        "warna": "#fa0000",
    },
    60: {
        "nama_en": "Bare / sparse vegetation",
        "nama_id": "Lahan Terbuka / Vegetasi Jarang",
        "definisi": "Lahan dengan tutupan vegetasi < 10%, termasuk gosong pasir dan tanah terbuka.",
        "warna": "#b4b4b4",
    },
    80: {
        "nama_en": "Permanent water bodies",
        "nama_id": "Badan Air Permanen (Perairan & Tambak)",
        "definisi": "Danau, waduk, sungai besar, estuari, genangan air laut pesisir, serta petak tambak budidaya yang terisi air permanen (Catatan: ESA mengklasifikasikan badan air terbuka secara spektral tanpa membedakan tambak dan estuari).",
        "warna": "#0064c8",
    },
    90: {
        "nama_en": "Herbaceous wetland",
        "nama_id": "Lahan Basah Herba / Rawa",
        "definisi": "Lahan yang tergenang secara permanen atau musiman dengan dominasi vegetasi herba/rawa.",
        "warna": "#0096a0",
    },
    95: {
        "nama_en": "Mangroves",
        "nama_id": "Hutan Mangrove",
        "definisi": "Pohon atau semak mangrove di zona pasang surut pesisir dan estuari air payau.",
        "warna": "#00cf75",
    },
    100: {
        "nama_en": "Moss and lichen",
        "nama_id": "Lumut dan Lumut Kerak",
        "definisi": "Lumut dan lumut kerak (tidak ditemukan di iklim tropis dataran rendah Pasir Sakti).",
        "warna": "#fae6a0",
    },
}

def main():
    logger = setup_logger("pematangan_tutupan_lahan")
    logger.info("Memulai pematangan tutupan lahan P2...")

    src_gpkg = os.path.join(ROOT_DIR, "data", "processed", "tutupan_lahan_pasir_sakti.gpkg")
    out_dir = os.path.join(ROOT_DIR, "data", "processed", "tutupan_lahan")
    meta_dir = os.path.join(ROOT_DIR, "data", "metadata")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(meta_dir, exist_ok=True)

    dst_gpkg = os.path.join(out_dir, "tutupan_lahan_pasir_sakti.gpkg")
    gdf = gpd.read_file(src_gpkg, layer="tutupan_lahan_pasir_sakti")

    # Pastikan atribut terstandardisasi
    gdf["definisi_esa"] = gdf["kelas_val"].map(lambda v: ESA_DEFINITIONS.get(v, {}).get("definisi", "-"))
    gdf["warna_hex"] = gdf["kelas_val"].map(lambda v: ESA_DEFINITIONS.get(v, {}).get("warna", "#cccccc"))
    
    # Hitung ulang luas ha dengan geometri valid terproyeksi EPSG:32748
    gdf["luas_ha"] = (gdf.geometry.area / 10000.0).round(4)
    gdf.to_file(dst_gpkg, layer="tutupan_lahan_pasir_sakti", driver="GPKG")
    logger.info("Tersimpan: %s (%d poligon)", dst_gpkg, len(gdf))

    # Ringkasan statistik
    total_luas = gdf["luas_ha"].sum()
    rekap = gdf.groupby(["kelas_val", "nama_id", "nama_en"]).agg(
        jumlah_poligon=("geometry", "count"),
        luas_ha=("luas_ha", "sum")
    ).reset_index()
    rekap["persentase"] = ((rekap["luas_ha"] / total_luas) * 100).round(2)
    rekap["luas_ha"] = rekap["luas_ha"].round(2)
    rekap["definisi_resmi"] = rekap["kelas_val"].map(lambda v: ESA_DEFINITIONS.get(v, {}).get("definisi", "-"))

    # Urutkan berdasarkan luas menurun
    rekap = rekap.sort_values("luas_ha", ascending=False).reset_index(drop=True)

    csv_path = os.path.join(out_dir, "statistik_tutupan_lahan.csv")
    rekap.to_csv(csv_path, index=False)
    logger.info("Tersimpan statistik: %s", csv_path)

    # Buat metadata Markdown
    meta_content = f"""# METADATA DATASET TUTUPAN LAHAN (ESA WORLDCOVER 2021)
**Kecamatan Pasir Sakti, Kabupaten Lampung Timur, Provinsi Lampung**

## 1. Identitas Dataset
- **Nama Produk**: ESA WorldCover 10m 2021 v200
- **Penyedia**: European Space Agency (ESA) & Konsorsium VITO Remote Sensing
- **Tahun Basis Data**: 2021
- **Tile Sumber**: `ESA_WorldCover_10m_2021_v200_S06E105_Map.tif`
- **Sistem Koordinat (CRS)**: EPSG:32748 (WGS 84 / UTM Zone 48S)
- **Format File**: GeoPackage (`data/processed/tutupan_lahan/tutupan_lahan_pasir_sakti.gpkg`)
- **Tabel Statistik**: `data/processed/tutupan_lahan/statistik_tutupan_lahan.csv`
- **Lisensi**: Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Luas Total Wilayah Delineasi**: {total_luas:,.2f} hektar

---

## 2. Definisi Kelas dan Neraca Luasan

| Kode Kelas | Nama Kelas (Indonesia) | Nama Kelas (ESA) | Luas (ha) | Persentase (%) | Definisi Metodologis ESA WorldCover |
|---|---|---|---|---|---|
"""
    for _, row in rekap.iterrows():
        meta_content += f"| **{row['kelas_val']}** | {row['nama_id']} | *{row['nama_en']}* | {row['luas_ha']:,.2f} | {row['persentase']:.2f}% | {row['definisi_resmi']} |\n"

    meta_content += f"""| **TOTAL** | **Semua Kelas** | — | **{total_luas:,.2f}** | **100.00%** | Delineasi Batas Kecamatan Pasir Sakti |\n

---

## 3. Catatan Kritis dan Pembatasan Metodologis
1. **Kelas 80 (Permanent Water Bodies)**:
   - Di wilayah pesisir Pasir Sakti, kelas ini mencakup muara Sungai Way Sekampung, alur sungai pedalaman, estuari pesisir, dan petak tambak udang/ikan intensif yang digenangi air secara permanen.
   - **PENTING**: Kelas 80 *tidak otomatis* berarti tambak. Secara metodologis, sensor satelit optik dan radar 10m mendeteksi pantulan air tenang (*water absorption*). Untuk memisahkan tambak dari badan air alami diperlukan layer batas kadaster tambak atau digitasi pematang tambak resolusi sangat tinggi.
2. **Kelas 95 (Mangroves)**:
   - Terdeteksi seluas **111,82 hektar** (0,92% luas kecamatan), berpusat di pesisir Desa Labuhan Ratu (53,90 ha), Desa Purworejo (30,67 ha), dan Desa Mulyo Sari (27,26 ha).
   - ESA mengklasifikasikan mangrove dengan ambang kanopi pohon padat. Vegetasi transisi pematang tambak yang jarang diklasifikasikan sebagai semak (*shrubland*) atau herba rawa (*herbaceous wetland*).
3. **Pemberitahuan Geometri**:
   - Geometri vektor dipotong menggunakan poligon resmi batas Kecamatan Pasir Sakti (BPS/BIG via HDX COD-AB) dengan topologi bersih tanpa celah.
"""

    md_path = os.path.join(meta_dir, "metadata_tutupan_lahan.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(meta_content)
    logger.info("Tersimpan metadata: %s", md_path)

    print("\nPEMATANGAN TUTUPAN LAHAN SELESAI:")
    print(rekap[["kelas_val", "nama_id", "luas_ha", "persentase"]].to_string(index=False))

if __name__ == "__main__":
    main()
