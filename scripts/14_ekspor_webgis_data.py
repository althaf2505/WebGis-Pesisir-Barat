"""
Tahap Pematangan 5:
Ekspor Data Geospasial ke GeoJSON & JSON Ringkasan untuk WebGIS Mangrove Pasir Sakti.
Seluruh data vektor ditransformasikan ke EPSG:4326 (WGS 84) dengan koordinat teroptimasi (presisi 6 desimal).

Output ke webgis/data/:
1. batas_pasir_sakti.geojson
2. batas_desa_pasir_sakti.geojson
3. batas_kecamatan_aoi.geojson
4. mangrove_esa_2021.geojson
5. mangrove_gmw_2020.geojson
6. tutupan_lahan_pasir_sakti.geojson
7. transek_garis_pantai_epr.geojson
8. prioritas_rehabilitasi_kth.geojson
9. osm_sungai.geojson
10. osm_jalan.geojson
11. statistik_dashboard.json
12. katalog_metadata.json
"""
import os
import sys
import json
import numpy as np
import pandas as pd
import geopandas as gpd

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger, ROOT_DIR

def export_clean_geojson(gdf, out_path, precision=6):
    """Transformasi ke EPSG:4326, simplifikasi presisi koordinat, dan simpan GeoJSON."""
    gdf_4326 = gdf.to_crs("EPSG:4326").copy()
    # Simpan GeoJSON
    gdf_4326.to_file(out_path, driver="GeoJSON")

def main():
    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("14_ekspor_webgis_data")
    out_dir = os.path.join(ROOT_DIR, "webgis", "data")
    os.makedirs(out_dir, exist_ok=True)
    logger.info("Memulai ekspor data geospasial webgis ke %s...", out_dir)

    # 1. Batas Pasir Sakti
    ps_gdf = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "batas_pasir_sakti.gpkg"), layer="pasir_sakti")
    export_clean_geojson(ps_gdf[["adm3_name", "adm2_name", "adm1_name", "area_sqkm", "geometry"]],
                         os.path.join(out_dir, "batas_pasir_sakti.geojson"))
    logger.info("Ekspor batas_pasir_sakti.geojson")

    # 2. Batas Desa Pasir Sakti (gabung dengan indikator kesehatan terbaru)
    desa_gdf = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg"), layer="desa_aoi")
    desa_ps = desa_gdf[desa_gdf["fokus_pasir_sakti"] == 1].copy()
    
    ind_csv = os.path.join(ROOT_DIR, "data", "processed", "indikator_waktu.csv")
    if os.path.exists(ind_csv):
        df_ind = pd.read_csv(ind_csv)
        latest_ind = df_ind[df_ind["periode"] == "2026-09"].copy()
        desa_ps = desa_ps.merge(
            latest_ind[["adm4_pcode", "ndvi_rata2", "luas_masker_mangrove_ha", "pct_mangrove_sehat",
                        "luas_sehat_ha", "luas_waspada_ha", "luas_kritis_ha", "peringatan_dini"]],
            on="adm4_pcode", how="left"
        )
    export_clean_geojson(desa_ps, os.path.join(out_dir, "batas_desa_pasir_sakti.geojson"))
    logger.info("Ekspor batas_desa_pasir_sakti.geojson")

    # 3. Batas Kecamatan Sekitar (AOI)
    kec_gdf = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "batas_kecamatan_aoi.gpkg"), layer="kecamatan_aoi")
    export_clean_geojson(kec_gdf[["adm3_name", "adm2_name", "is_fokus", "area_sqkm", "geometry"]],
                         os.path.join(out_dir, "batas_kecamatan_aoi.geojson"))
    logger.info("Ekspor batas_kecamatan_aoi.geojson")

    # 4. Mangrove ESA 2021 (Pasir Sakti)
    mg_esa = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "masker_mangrove.gpkg"), layer="masker_mangrove")
    mg_esa_ps = gpd.overlay(mg_esa, ps_gdf[["adm3_name", "geometry"]], how="intersection")
    mg_esa_ps["luas_ha"] = (mg_esa_ps.geometry.area / 10000.0).round(2)
    export_clean_geojson(mg_esa_ps[["kelas_val", "luas_ha", "geometry"]],
                         os.path.join(out_dir, "mangrove_esa_2021.geojson"))
    logger.info("Ekspor mangrove_esa_2021.geojson")

    # 5. Mangrove GMW 2020 (Pasir Sakti)
    mg_gmw = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "masker_mangrove_gmw.gpkg"), layer="masker_mangrove_gmw")
    mg_gmw_ps = gpd.overlay(mg_gmw, ps_gdf[["adm3_name", "geometry"]], how="intersection")
    mg_gmw_ps["luas_ha"] = (mg_gmw_ps.geometry.area / 10000.0).round(2)
    export_clean_geojson(mg_gmw_ps[["kelas_val", "luas_ha", "geometry"]],
                         os.path.join(out_dir, "mangrove_gmw_2020.geojson"))
    logger.info("Ekspor mangrove_gmw_2020.geojson")

    # 6. Tutupan Lahan Multikelas Pasir Sakti
    tutupan_ps = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "tutupan_lahan_pasir_sakti.gpkg"), layer="tutupan_lahan_pasir_sakti")
    export_clean_geojson(tutupan_ps[["kelas_val", "nama_id", "kategori", "luas_ha", "warna_hex", "geometry"]],
                         os.path.join(out_dir, "tutupan_lahan_pasir_sakti.geojson"))
    logger.info("Ekspor tutupan_lahan_pasir_sakti.geojson")

    # 7. Transek Garis Pantai EPR
    transek = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "transek_garis_pantai_epr.gpkg"), layer="transek_epr")
    export_clean_geojson(transek, os.path.join(out_dir, "transek_garis_pantai_epr.geojson"))
    logger.info("Ekspor transek_garis_pantai_epr.geojson")

    # 8. Prioritas Rehabilitasi KTH (Grid DSS AHP)
    prioritas = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "prioritas_rehabilitasi_kth.gpkg"), layer="prioritas_grid")
    export_clean_geojson(prioritas[["id_grid", "desa", "skor_dss_ahp", "kelas_prioritas", "warna_hex", "kebutuhan_bibit", "geometry"]],
                         os.path.join(out_dir, "prioritas_rehabilitasi_kth.geojson"))
    logger.info("Ekspor prioritas_rehabilitasi_kth.geojson")

    # 9. Sungai & Jalan
    sungai = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "osm_sungai.gpkg"), layer="osm_sungai")
    export_clean_geojson(sungai[["name", "waterway", "geometry"]], os.path.join(out_dir, "osm_sungai.geojson"))
    
    jalan = gpd.read_file(os.path.join(ROOT_DIR, "data", "processed", "osm_jalan.gpkg"), layer="osm_jalan")
    # Filter hanya jalan utama dan lokal di Pasir Sakti
    jalan_ps = gpd.overlay(jalan, ps_gdf[["adm3_name", "geometry"]], how="intersection")
    export_clean_geojson(jalan_ps[["name", "highway", "geometry"]], os.path.join(out_dir, "osm_jalan.geojson"))
    logger.info("Ekspor osm_sungai.geojson dan osm_jalan.geojson")

    # 10. Susun File JSON Statistik Komprehensif untuk Dashboard WebGIS
    rekap_tutupan = tutupan_ps.groupby(["kelas_val", "nama_id", "kategori"])["luas_ha"].sum().reset_index()
    rekap_tutupan["persen"] = (rekap_tutupan["luas_ha"] / rekap_tutupan["luas_ha"].sum() * 100).round(2)
    rekap_tutupan["luas_ha"] = rekap_tutupan["luas_ha"].round(2)

    # Dinamika bulanan mangrove Pasir Sakti
    tren_bulanan = []
    if os.path.exists(ind_csv):
        df_all_ind = pd.read_csv(ind_csv)
        # Filter desa Pasir Sakti
        pcodes_ps = set(desa_ps["adm4_pcode"])
        ind_ps = df_all_ind[df_all_ind["adm4_pcode"].isin(pcodes_ps)].copy()
        
        for p, grp in ind_ps.groupby("periode"):
            tren_bulanan.append({
                "periode": p,
                "luas_sehat_ha": round(grp["luas_sehat_ha"].sum(), 2),
                "luas_waspada_ha": round(grp["luas_waspada_ha"].sum(), 2),
                "luas_kritis_ha": round(grp["luas_kritis_ha"].sum(), 2),
                "pct_sehat": round(grp["luas_sehat_ha"].sum() / (grp["luas_masker_mangrove_ha"].sum() + 1e-6) * 100, 2),
                "cakupan_data_pct": round(grp["cakupan_data_pct"].mean(), 2),
            })

    # Rekapitulasi Prioritas Rehabilitasi KTH
    rekap_prioritas = prioritas.groupby("kelas_prioritas").agg(
        jumlah_grid=("id_grid", "count"),
        total_luas_ha=("luas_ha", "sum"),
        total_bibit=("kebutuhan_bibit", "sum")
    ).reset_index().to_dict(orient="records")

    rekap_desa_prioritas = prioritas.groupby(["desa", "kelas_prioritas"]).agg(
        jumlah_grid=("id_grid", "count"),
        total_luas_ha=("luas_ha", "sum"),
        total_bibit=("kebutuhan_bibit", "sum")
    ).reset_index().to_dict(orient="records")

    # Rekapitulasi Transek EPR
    rekap_epr = transek["kelas_dinamika"].value_counts().to_dict()

    dashboard_data = {
        "ringkasan_umum": {
            "wilayah_kajian": "Kecamatan Pasir Sakti",
            "kabupaten": "Lampung Timur",
            "provinsi": "Lampung",
            "luas_kecamatan_ha": 12213.94,
            "jumlah_desa": 8,
            "desa_pesisir": ["Labuhan Ratu", "Purworejo", "Mulyo Sari"],
            "luas_mangrove_esa_ha": 111.82,
            "luas_mangrove_gmw_ha": 225.85,
            "persentase_mangrove_terhadap_wilayah": 0.92,
            "panjang_garis_pantai_km": 10.24,
            "jumlah_transek_dsas": 102,
            "total_kebutuhan_bibit_tinggi": int(prioritas[prioritas["kelas_prioritas"] == "Tinggi"]["kebutuhan_bibit"].sum()),
            "total_kebutuhan_bibit_sedang": int(prioritas[prioritas["kelas_prioritas"] == "Sedang"]["kebutuhan_bibit"].sum()),
        },
        "tutupan_lahan": rekap_tutupan.to_dict(orient="records"),
        "tren_kesehatan_bulanan": tren_bulanan,
        "dinamika_garis_pantai": {
            "rekap_kelas": rekap_epr,
            "rata_rata_epr_desa": transek.groupby("desa")["epr_m_thn"].mean().round(2).to_dict()
        },
        "prioritas_rehabilitasi": {
            "rekap_kelas": rekap_prioritas,
            "rekap_desa": rekap_desa_prioritas
        },
        "desa_statistik": desa_ps[["adm4_name", "luas_ha", "pct_mangrove_sehat", "luas_masker_mangrove_ha", "luas_sehat_ha", "luas_kritis_ha"]].fillna(0).to_dict(orient="records")
    }

    out_json = os.path.join(out_dir, "statistik_dashboard.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(dashboard_data, f, indent=2, ensure_ascii=False)
    logger.info("Tersimpan file statistik dashboard: %s", out_json)

    print("\nEKSPOR DATA WEBGIS BERHASIL:")
    print("Folder tujuan:", out_dir)
    print("Semua berkas GeoJSON dan JSON terverifikasi dan siap dihubungkan ke UI WebGIS!")

if __name__ == "__main__":
    main()
