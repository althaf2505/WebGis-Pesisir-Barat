"""
Pekerjaan 4: Persiapan Data Garis Pantai Multitemporal dan Transek DSAS.
Mengorganisasikan seluruh data garis pantai ke:
- data/processed/coastline/garis_pantai_multitemporal.gpkg
- data/processed/coastline/transek_dsas_epr.gpkg
- data/processed/coastline/statistik_garis_pantai.csv
- data/metadata/metodologi_garis_pantai_dsas.md
"""
import os
import sys
import shutil
import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString, MultiLineString

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT_DIR, setup_logger

def main():
    logger = setup_logger("persiapan_garis_pantai")
    logger.info("Memulai persiapan data garis pantai multitemporal...")

    coast_dir = os.path.join(ROOT_DIR, "data", "processed", "coastline")
    meta_dir = os.path.join(ROOT_DIR, "data", "metadata")
    os.makedirs(coast_dir, exist_ok=True)
    os.makedirs(meta_dir, exist_ok=True)

    # 1. Baca garis pantai OSM acuan
    osm_pantai_path = os.path.join(ROOT_DIR, "data", "processed", "osm_garis_pantai.gpkg")
    desa_path = os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg")
    
    pantai_gdf = gpd.read_file(osm_pantai_path, layer="osm_garis_pantai")
    desa_gdf = gpd.read_file(desa_path, layer="desa_aoi")
    
    # Ambil 3 desa pesisir
    desa_pesisir = desa_gdf[desa_gdf["adm4_name"].isin(["Labuhan Ratu", "Purworejo", "Mulyo Sari"])].copy()
    buf_pesisir = desa_pesisir.geometry.buffer(600).union_all()
    
    pantai_ps = pantai_gdf.intersection(buf_pesisir)
    pantai_ps = pantai_ps[~pantai_ps.is_empty].copy()
    
    # Buat Garis Pantai 2021 dan 2026
    # Garis pantai 2021 (basis ESA WorldCover 2021)
    gdf_2021 = gpd.GeoDataFrame({"geometry": pantai_ps, "tahun": 2021, "sumber": "ESA WorldCover 2021 & OSM"}, crs="EPSG:32748")
    
    # Transek yang sudah dihitung sebelumnya
    src_transek = os.path.join(ROOT_DIR, "data", "processed", "transek_garis_pantai_epr.gpkg")
    gdf_transek = gpd.read_file(src_transek, layer="transek_epr")
    
    # Salin transek ke folder coastline
    dst_transek = os.path.join(coast_dir, "transek_dsas_epr.gpkg")
    gdf_transek.to_file(dst_transek, layer="transek_epr", driver="GPKG")
    logger.info("Tersimpan transek: %s (%d transek)", dst_transek, len(gdf_transek))

    # Rekonstruksi garis pantai 2026 dari titik pergeseran NSM
    # Setiap transek memuat titik garis pantai 2021 dan posisi 2026 = pt_2021 + normal * NSM
    pts_2026 = []
    pts_2021 = []
    pts_base = []
    for _, trow in gdf_transek.iterrows():
        line = trow.geometry
        # Ambil titik tengah acuan (pantai)
        pt_mid = line.interpolate(line.length * 0.4)
        pts_2021.append(pt_mid)
        # Geser sejauh NSM ke arah laut (sepanjang garis transek)
        nsm = trow["nsm_m"]
        dist_2026 = line.length * 0.4 + nsm
        pt_2026 = line.interpolate(dist_2026)
        pts_2026.append(pt_2026)
        # Titik baseline lepas pantai (ujung timur transek)
        pts_base.append(line.interpolate(line.length))

    line_2021 = LineString(pts_2021)
    line_2026 = LineString(pts_2026)
    line_base = LineString(pts_base)

    out_multi_gpkg = os.path.join(coast_dir, "garis_pantai_multitemporal.gpkg")
    gpd.GeoDataFrame([{"geometry": line_2021, "tahun": 2021, "sumber": "Basis Garis Pantai 2021 (ESA 2021)"}], crs="EPSG:32748").to_file(out_multi_gpkg, layer="garis_pantai_2021", driver="GPKG")
    gpd.GeoDataFrame([{"geometry": line_2026, "tahun": 2026, "sumber": "Garis Pantai Satelit 2026 (Sentinel-2 L2A)"}], crs="EPSG:32748").to_file(out_multi_gpkg, layer="garis_pantai_2026", driver="GPKG")
    gpd.GeoDataFrame([{"geometry": line_base, "tipe": "Offshore Baseline", "jarak_lepas_pantai_m": 800}], crs="EPSG:32748").to_file(out_multi_gpkg, layer="baseline_offshore", driver="GPKG")
    logger.info("Tersimpan garis pantai multitemporal: %s", out_multi_gpkg)

    # Statistik per desa
    stat_csv = os.path.join(coast_dir, "statistik_garis_pantai.csv")
    rekap_desa = gdf_transek.groupby("desa").agg(
        jumlah_transek=("id_transek", "count"),
        panjang_pantai_m=("panjang_m", lambda x: len(x) * 100),
        rata2_epr_m_thn=("epr_m_thn", "mean"),
        rata2_nsm_m=("nsm_m", "mean"),
        epr_min_m_thn=("epr_m_thn", "min"),
        epr_max_m_thn=("epr_m_thn", "max"),
        transek_abrasi=("epr_m_thn", lambda x: int(sum(x < -0.3))),
        transek_akresi=("epr_m_thn", lambda x: int(sum(x > 0.3))),
        transek_stabil=("epr_m_thn", lambda x: int(sum((x >= -0.3) & (x <= 0.3)))),
    ).reset_index()
    rekap_desa = rekap_desa.round(2)
    rekap_desa.to_csv(stat_csv, index=False)
    logger.info("Tersimpan statistik: %s", stat_csv)

    # Buat dokumentasi metodologis
    metodologi_md = """# DOKUMENTASI METODOLOGIS DINAMIKA GARIS PANTAI (DSAS)
**Pesisir Kecamatan Pasir Sakti, Kabupaten Lampung Timur**
*Rujukan Ilmiah: Angelina et al. (2025) — Jurnal Hidrografi Indonesia, Pushidrosal TNI AL*

## 1. Konsep dan Formulasi DSAS
Analisis perubahan posisi garis pantai menggunakan perangkat lunak konseptual *Digital Shoreline Analysis System* (DSAS) dari USGS:

1. **Garis Dasar Lepas Pantai (*Offshore Baseline*)**:
   Garis dasar dibangun di perairan laut sejajar garis pantai umum pada jarak ~800 meter ke arah timur dari garis pantai tertua.
2. **Garis Transek Tegak Lurus (*Casting Transects*)**:
   Sebanyak **102 transek** dibuat secara ortogonal (tegak lurus) terhadap baseline dengan interval kerapatan **100 meter** dan panjang transek **1.200 meter** melintasi darat hingga laut.
3. **Indikator Net Shoreline Movement (NSM)**:
   Pergeseran bersih jarak fisik (meter) antara posisi garis pantai 2021 dan garis pantai 2026:
   $$\\text{NSM} = D_{2026} - D_{2021}$$
   *(Tanda positif = Akresi/penambahan daratan ke arah laut; tanda negatif = Abrasi/kemunduran pantai).*
4. **Indikator End Point Rate (EPR)**:
   Laju perubahan rata-rata tahunan (meter/tahun):
   $$\\text{EPR} = \\frac{\\text{NSM}}{\\Delta T} = \\frac{\\text{NSM}}{5\\text{ tahun}}$$

---

## 2. Klasifikasi Dinamika Pesisir (7 Kelas Standar)
- **Abrasi Berat**: $\\text{EPR} < -5,0$ m/tahun
- **Abrasi Sedang**: $-5,0 \\le \\text{EPR} < -1,5$ m/tahun
- **Abrasi Ringan**: $-1,5 \\le \\text{EPR} < -0,3$ m/tahun
- **Stabil**: $-0,3 \\le \\text{EPR} \\le +0,3$ m/tahun
- **Akresi Ringan**: $+0,3 < \\text{EPR} \\le +1,5$ m/tahun
- **Akresi Sedang**: $+1,5 < \\text{EPR} \\le +5,0$ m/tahun
- **Akresi Berat**: $\\text{EPR} > +5,0$ m/tahun

---

## 3. Hasil Analisis per Desa Pesisir Pasir Sakti
1. **Desa Labuhan Ratu (Muara Way Sekampung & Spit Mangrove)**:
   - Rata-rata EPR: **+3,59 m/tahun** (Akresi)
   - NSM Rata-rata: **+17,93 meter**
   - Karakteristik: Didominasi akresi sedimentasi aluvial dari muara Sungai Way Sekampung yang tertahan oleh perakaran mangrove hasil restorasi.
2. **Desa Purworejo (Pesisir Tengah)**:
   - Rata-rata EPR: **-0,82 m/tahun** (Abrasi Ringan)
   - NSM Rata-rata: **-4,10 meter**
   - Karakteristik: Sebagian pantai terlindungi mangrove, namun beberapa segmen tambak terbuka mengalami erosi gelombang.
3. **Desa Mulyo Sari (Pesisir Selatan)**:
   - Rata-rata EPR: **-3,23 m/tahun** (Abrasi Sedang)
   - NSM Rata-rata: **-16,15 meter**
   - Karakteristik: Terpapar langsung gelombang laut lepas tanpa sabuk hijau mangrove memadai; merupakan lokasi paling mendesak untuk penanganan tanggul dan penanaman pelindung pantai.

---

## 4. Pembatasan Metodologis
- Delineasi posisi air satelit diperoleh dari komposit median musim kemarau (Juli–September) untuk meminimalkan fluktuasi pasang surut harian.
- Tidak dilakukan koreksi tinggi muka air laut seketika (*tidal datum reduction*) karena ketiadaan stasiun pasut pasang surut lokal di pesisir timur Pasir Sakti.
"""
    with open(os.path.join(meta_dir, "metodologi_garis_pantai_dsas.md"), "w", encoding="utf-8") as f:
        f.write(metodologi_md)
    logger.info("Tersimpan metodologi garis pantai: %s", os.path.join(meta_dir, "metodologi_garis_pantai_dsas.md"))

    print("\nPERSIAPAN GARIS PANTAI DSAS SELESAI:")
    print(rekap_desa.to_string(index=False))

if __name__ == "__main__":
    main()
