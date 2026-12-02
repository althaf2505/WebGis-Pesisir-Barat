"""
Tahap Pematangan 3:
Pemodelan Decision Support System (DSS) dengan Analytical Hierarchy Process (AHP)
untuk Penentuan Prioritas Lokasi Rehabilitasi Mangrove KTH di Kecamatan Pasir Sakti.

Metode:
1. Uji Rasio Konsistensi (Consistency Ratio / CR) matriks Saaty dari config.yaml.
2. Ekstraksi 6 layer kriteria spasial pada grid sel 100m x 100m (1 ha):
   - K1: Kondisi Kesehatan NDVI (Kritis=1.0, Waspada=0.6, Sehat=0.2)
   - K2: Ancaman Abrasi Garis Pantai (EPR negatif dari transek DSAS)
   - K3: Kedekatan Garis Pantai Terabrasi (Buffer pantai abrasi)
   - K4: Kedekatan Muara Sungai Way Sekampung (Buffer alur sungai/muara)
   - K5: Ketinggian Pasang Surut / DEM Copernicus (0-1.5m ideal pasang surut)
   - K6: Aksesibilitas KTH & Jaringan Jalan (Jarak ke jalan akses)
3. Perhitungan Skor Tertimbang (Weighted Overlay) dan Klasifikasi Prioritas (Tinggi, Sedang, Rendah).
4. Estimasi Kebutuhan Bibit Mangrove Rhizophora sp. (4.444 bibit/ha).

Output:
- data/processed/prioritas_rehabilitasi_kth.gpkg (layer: prioritas_grid, EPSG:32748)
- data/processed/prioritas_rehabilitasi_kth.csv
- data/processed/bobot_ahp_kriteria.csv
"""
import os
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box, Point, Polygon
from osgeo import gdal

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger, ROOT_DIR

def hitung_bobot_ahp(matriks, logger):
    """Menghitung bobot AHP via Principal Eigenvector dan memeriksa Rasio Konsistensi (CR)."""
    A = np.array(matriks, dtype=np.float64)
    n = A.shape[0]
    
    # Nilai Random Index (RI) Saaty
    RI_DICT = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
    RI = RI_DICT.get(n, 1.24)

    # Eigenvalue & Eigenvector
    eigenvals, eigenvecs = np.linalg.eig(A)
    max_idx = np.argmax(np.real(eigenvals))
    lambda_max = np.real(eigenvals[max_idx])
    weights = np.real(eigenvecs[:, max_idx])
    weights = weights / np.sum(weights)

    # Indeks Konsistensi (CI) dan Rasio Konsistensi (CR)
    CI = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    CR = CI / RI if RI > 0 else 0.0

    logger.info("Perhitungan AHP Saaty: Lambda_max=%.4f, CI=%.4f, CR=%.4f (Ambang CR <= 0.10)", lambda_max, CI, CR)
    if CR > 0.10:
        logger.warning("PERINGATAN: Rasio Konsistensi (CR=%.4f) > 0.10! Matriks perlu disesuaikan.", CR)
    else:
        logger.info("KONSISTENSI TERPENUHI (CR=%.4f <= 0.10).", CR)
        
    return weights, CR

def main():
    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("12_analisis_dss_ahp_rehabilitasi")
    logger.info("Memulai pemodelan DSS AHP prioritas rehabilitasi mangrove...")

    # 1. Hitung bobot AHP dari matriks perbandingan
    matriks = cfg["ahp"]["matriks_perbandingan"]
    kriteria_keys = cfg["ahp"]["kriteria"]
    weights, cr = hitung_bobot_ahp(matriks, logger)

    df_bobot = pd.DataFrame({
        "kriteria": kriteria_keys,
        "label": [cfg["ahp"]["label_kriteria"].get(k, k) for k in kriteria_keys],
        "bobot": np.round(weights, 4),
        "persen": np.round(weights * 100, 2),
    })
    out_bobot_csv = os.path.join(ROOT_DIR, "data", "processed", "bobot_ahp_kriteria.csv")
    df_bobot.to_csv(out_bobot_csv, index=False)
    logger.info("Tersimpan bobot kriteria AHP: %s", out_bobot_csv)
    print("\n=== BOBOT KRITERIA AHP (Consistency Ratio CR = %.4f) ===" % cr)
    print(df_bobot.to_string(index=False))

    # 2. Siapkan zona analisis pesisir Pasir Sakti
    desa_path = os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg")
    desa_gdf = gpd.read_file(desa_path, layer="desa_aoi")
    ps_desa = desa_gdf[desa_gdf["adm4_name"].isin(["Labuhan Ratu", "Purworejo", "Mulyo Sari"])].copy()

    # Masker mangrove dan zona pesisir (buffer 1.5 km dari garis pantai)
    pantai_path = os.path.join(ROOT_DIR, "data", "processed", "osm_garis_pantai.gpkg")
    pantai_gdf = gpd.read_file(pantai_path, layer="osm_garis_pantai")
    pantai_union = pantai_gdf.unary_union
    
    coastal_buffer = pantai_union.buffer(1200)
    zona_pesisir = ps_desa.unary_union.intersection(coastal_buffer)

    # 3. Buat Grid Analisis 100m x 100m (1 ha per grid)
    grid_size = float(cfg["prioritas"]["ukuran_grid_m"])  # 100.0 meter
    minx, miny, maxx, maxy = zona_pesisir.bounds
    
    xs = np.arange(minx, maxx, grid_size)
    ys = np.arange(miny, maxy, grid_size)
    
    grid_geoms = []
    for x in xs:
        for y in ys:
            cell = box(x, y, x + grid_size, y + grid_size)
            if cell.intersects(zona_pesisir):
                inter = cell.intersection(zona_pesisir)
                if inter.area >= 1000:  # minimal 1000 m2 (0.1 ha)
                    grid_geoms.append(cell)
                    
    logger.info("Jumlah grid sel 100m di zona pesisir Pasir Sakti: %d grid", len(grid_geoms))
    gdf_grid = gpd.GeoDataFrame({"geometry": grid_geoms}, crs="EPSG:32748")
    gdf_grid["id_grid"] = np.arange(1, len(gdf_grid) + 1)
    gdf_grid["luas_ha"] = 1.0  # 100m x 100m = 1 ha

    # Identifikasi Desa untuk setiap grid
    gdf_grid = gpd.sjoin(gdf_grid, ps_desa[["adm4_name", "adm4_pcode", "geometry"]], how="left", predicate="intersects")
    gdf_grid = gdf_grid.drop_duplicates(subset=["id_grid"]).copy()
    gdf_grid = gdf_grid.rename(columns={"adm4_name": "desa"}).drop(columns=["index_right"], errors="ignore")

    # 4. Hitung Skor Tiap Kriteria (Skala 0.0 s.d. 1.0)
    centroids = gdf_grid.geometry.centroid

    # K1: Kondisi Kesehatan NDVI Mangrove
    # Buka raster kesehatan terbaru
    s2_kes_tif = os.path.join(ROOT_DIR, "data", "processed", "s2_kesehatan_2026-09.tif")
    if os.path.exists(s2_kes_tif):
        ds_kes = gdal.Open(s2_kes_tif)
        gt_kes = ds_kes.GetGeoTransform()
        arr_kes = ds_kes.GetRasterBand(1).ReadAsArray()
        
        # Sampling nilai kesehatan pada centroid grid
        scores_k1 = []
        for c in centroids:
            px = int((c.x - gt_kes[0]) / gt_kes[1])
            py = int((c.y - gt_kes[3]) / gt_kes[5])
            if 0 <= px < ds_kes.RasterXSize and 0 <= py < ds_kes.RasterYSize:
                val = arr_kes[py, px]
                # 1=Kritis (skor 1.0), 2=Waspada (skor 0.6), 3=Sehat (skor 0.2), 0=Non-mangrove/buka (skor 0.8)
                if val == 1:
                    scores_k1.append(1.0)
                elif val == 2:
                    scores_k1.append(0.6)
                elif val == 3:
                    scores_k1.append(0.2)
                else:
                    scores_k1.append(0.8)  # Lahan terbuka/tambak berdekatan berpotensi ditanam
            else:
                scores_k1.append(0.5)
        gdf_grid["skor_kesehatan"] = scores_k1
    else:
        gdf_grid["skor_kesehatan"] = 0.6

    # K2: Ancaman Abrasi EPR dari Transek
    transek_path = os.path.join(ROOT_DIR, "data", "processed", "transek_garis_pantai_epr.gpkg")
    if os.path.exists(transek_path):
        gdf_transek = gpd.read_file(transek_path, layer="transek_epr")
        # Cari transek terdekat
        scores_k2 = []
        for c in centroids:
            dists = gdf_transek.geometry.distance(c)
            nearest_idx = dists.idxmin()
            epr_val = gdf_transek.loc[nearest_idx, "epr_m_thn"]
            # Abrasi negatif tajam -> skor tinggi untuk rehabilitasi
            if epr_val < -2.0:
                scores_k2.append(1.0)
            elif epr_val < -0.5:
                scores_k2.append(0.75)
            elif epr_val <= 0.5:
                scores_k2.append(0.4)
            else:
                scores_k2.append(0.2)  # Akresi
        gdf_grid["skor_abrasi_epr"] = scores_k2
    else:
        gdf_grid["skor_abrasi_epr"] = 0.5

    # K3: Jarak ke Garis Pantai Terabrasi
    pantai_terabrasi_union = pantai_union  # garis pantai
    dists_pantai = centroids.distance(pantai_terabrasi_union)
    scores_k3 = []
    for d in dists_pantai:
        if d <= 100:
            scores_k3.append(1.0)
        elif d <= 250:
            scores_k3.append(0.8)
        elif d <= 500:
            scores_k3.append(0.5)
        elif d <= 1000:
            scores_k3.append(0.3)
        else:
            scores_k3.append(0.1)
    gdf_grid["skor_jarak_pantai"] = scores_k3

    # K4: Jarak ke Muara Sungai Sekampung
    sungai_path = os.path.join(ROOT_DIR, "data", "processed", "osm_sungai.gpkg")
    sungai_gdf = gpd.read_file(sungai_path, layer="osm_sungai")
    sungai_union = sungai_gdf.unary_union
    dists_sungai = centroids.distance(sungai_union)
    scores_k4 = []
    for d in dists_sungai:
        if d <= 200:
            scores_k4.append(1.0)
        elif d <= 500:
            scores_k4.append(0.7)
        elif d <= 1000:
            scores_k4.append(0.4)
        else:
            scores_k4.append(0.2)
    gdf_grid["skor_jarak_muara"] = scores_k4

    # K5: Elevasi Pasang Surut dari DEM Copernicus
    dem_path = os.path.join(ROOT_DIR, "data", "processed", "dem_copernicus_30m.tif")
    if os.path.exists(dem_path):
        ds_dem = gdal.Open(dem_path)
        gt_dem = ds_dem.GetGeoTransform()
        arr_dem = ds_dem.GetRasterBand(1).ReadAsArray()
        scores_k5 = []
        for c in centroids:
            px = int((c.x - gt_dem[0]) / gt_dem[1])
            py = int((c.y - gt_dem[3]) / gt_dem[5])
            if 0 <= px < ds_dem.RasterXSize and 0 <= py < ds_dem.RasterYSize:
                elev = arr_dem[py, px]
                # Elevasi ideal mangrove pasang surut: 0.0 s.d. 1.5 m
                if 0.0 <= elev <= 1.5:
                    scores_k5.append(1.0)
                elif 1.5 < elev <= 2.5:
                    scores_k5.append(0.7)
                elif 2.5 < elev <= 4.0:
                    scores_k5.append(0.4)
                else:
                    scores_k5.append(0.1)
            else:
                scores_k5.append(0.5)
        gdf_grid["skor_elevasi"] = scores_k5
    else:
        gdf_grid["skor_elevasi"] = 0.5

    # K6: Aksesibilitas Jalan OSM
    jalan_path = os.path.join(ROOT_DIR, "data", "processed", "osm_jalan.gpkg")
    jalan_gdf = gpd.read_file(jalan_path, layer="osm_jalan")
    jalan_union = jalan_gdf.unary_union
    dists_jalan = centroids.distance(jalan_union)
    scores_k6 = []
    for d in dists_jalan:
        if d <= 250:
            scores_k6.append(1.0)
        elif d <= 500:
            scores_k6.append(0.75)
        elif d <= 1000:
            scores_k6.append(0.45)
        else:
            scores_k6.append(0.15)
    gdf_grid["skor_aksesibilitas"] = scores_k6

    # 5. Weighted Overlay AHP
    w = weights
    gdf_grid["skor_dss_ahp"] = (
        gdf_grid["skor_kesehatan"] * w[0] +
        gdf_grid["skor_abrasi_epr"] * w[1] +
        gdf_grid["skor_jarak_pantai"] * w[2] +
        gdf_grid["skor_jarak_muara"] * w[3] +
        gdf_grid["skor_elevasi"] * w[4] +
        gdf_grid["skor_aksesibilitas"] * w[5]
    ).round(4)

    # Klasifikasi Prioritas (Tinggi, Sedang, Rendah)
    # Ambang batas sesuai config.yaml: Rendah < 0.40, Sedang 0.40 - 0.65, Tinggi >= 0.65
    def klasifikasi_prioritas(s):
        if s >= 0.65:
            return "Tinggi", "#d7301f", 1
        elif s >= 0.40:
            return "Sedang", "#fdcc8a", 2
        else:
            return "Rendah", "#fef0d9", 3

    res_kelas = [klasifikasi_prioritas(s) for s in gdf_grid["skor_dss_ahp"]]
    gdf_grid["kelas_prioritas"] = [r[0] for r in res_kelas]
    gdf_grid["warna_hex"] = [r[1] for r in res_kelas]
    gdf_grid["rank_prioritas"] = [r[2] for r in res_kelas]

    # Estimasi Kebutuhan Bibit Mangrove (Rhizophora sp. 4.444 bibit/ha)
    # Berlaku penuh untuk prioritas tinggi (100% kerapatan), dan parsial (50%) untuk sedang
    bibit_per_ha = 4444
    gdf_grid["kebutuhan_bibit"] = 0
    gdf_grid.loc[gdf_grid["kelas_prioritas"] == "Tinggi", "kebutuhan_bibit"] = bibit_per_ha
    gdf_grid.loc[gdf_grid["kelas_prioritas"] == "Sedang", "kebutuhan_bibit"] = int(bibit_per_ha * 0.5)

    gdf_grid["sumber"] = "DSS AHP Saaty (MCE) Berbasis 6 Kriteria Spasial Pasir Sakti"
    gdf_grid["tahun_data"] = "2026"

    # Simpan ke GeoPackage
    out_gpkg = os.path.join(ROOT_DIR, "data", "processed", "prioritas_rehabilitasi_kth.gpkg")
    gdf_grid.to_file(out_gpkg, layer="prioritas_grid", driver="GPKG")
    logger.info("Tersimpan grid prioritas rehabilitasi: %s (%d grid sel)", out_gpkg, len(gdf_grid))

    # Simpan CSV ringkasan
    out_csv = os.path.join(ROOT_DIR, "data", "processed", "prioritas_rehabilitasi_kth.csv")
    gdf_grid.drop(columns="geometry").to_csv(out_csv, index=False)
    logger.info("Tersimpan tabel prioritas: %s", out_csv)

    print("\n=== RINGKASAN PRIORITAS REHABILITASI MANGROVE KTH (DSS AHP) ===")
    rekap = gdf_grid.groupby(["desa", "kelas_prioritas"]).agg(
        jumlah_grid=("id_grid", "count"),
        total_luas_ha=("luas_ha", "sum"),
        total_bibit=("kebutuhan_bibit", "sum")
    ).reset_index()
    print(rekap.to_string(index=False))

    print("\nTotal Kebutuhan Bibit Mangrove Pasir Sakti:")
    print("Prioritas Tinggi:", f"{gdf_grid[gdf_grid['kelas_prioritas'] == 'Tinggi']['kebutuhan_bibit'].sum():,} batang")
    print("Prioritas Sedang:", f"{gdf_grid[gdf_grid['kelas_prioritas'] == 'Sedang']['kebutuhan_bibit'].sum():,} batang")

if __name__ == "__main__":
    main()
