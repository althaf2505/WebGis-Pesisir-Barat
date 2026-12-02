"""
Tahap Pematangan 1:
Ekstraksi Tutupan Lahan Multikelas ESA WorldCover 2021 v200 untuk AOI dan Kecamatan Pasir Sakti.
Menghasilkan:
1. data/processed/tutupan_lahan_aoi.gpkg (layer: tutupan_lahan, EPSG:32748)
2. data/processed/tutupan_lahan_pasir_sakti.gpkg (layer: tutupan_lahan_pasir_sakti, EPSG:32748)
3. data/processed/statistik_tutupan_lahan_desa.csv (Rekapitulasi luasan per kelas per desa)
"""
import os
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
from osgeo import gdal, ogr, osr

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger, ROOT_DIR

gdal.UseExceptions()
ogr.UseExceptions()

ESA_CLASSES = {
    10: {"nama": "Tree cover", "nama_id": "Hutan Darat / Pepohonan", "kategori": "Vegetasi", "warna": "#006400"},
    20: {"nama": "Shrubland", "nama_id": "Semak Belukar", "kategori": "Vegetasi", "warna": "#ffbb22"},
    30: {"nama": "Grassland", "nama_id": "Padang Rumput", "kategori": "Vegetasi Alami", "warna": "#ffff4c"},
    40: {"nama": "Cropland", "nama_id": "Lahan Pertanian / Tegalan", "kategori": "Budidaya", "warna": "#f096ff"},
    50: {"nama": "Built-up", "nama_id": "Permukiman & Bangunan", "kategori": "Terbangun", "warna": "#fa0000"},
    60: {"nama": "Bare / sparse vegetation", "nama_id": "Lahan Terbuka", "kategori": "Lahan Terbuka", "warna": "#b4b4b4"},
    80: {"nama": "Permanent water bodies", "nama_id": "Perairan & Tambak", "kategori": "Perairan / Tambak", "warna": "#0064c8"},
    90: {"nama": "Herbaceous wetland", "nama_id": "Rawa / Lahan Basah", "kategori": "Lahan Basah", "warna": "#0096a0"},
    95: {"nama": "Mangroves", "nama_id": "Hutan Mangrove", "kategori": "Mangrove", "warna": "#00cf75"},
}

def main():
    ensure_dirs()
    logger = setup_logger("10_tutupan_lahan_multikelas")
    logger.info("Memulai ekstraksi tutupan lahan multikelas ESA WorldCover 2021...")

    raster_aoi = os.path.join(ROOT_DIR, "data", "processed", "esa_worldcover_aoi.tif")
    if not os.path.exists(raster_aoi):
        raise FileNotFoundError(f"Raster {raster_aoi} tidak ditemukan!")

    ds = gdal.Open(raster_aoi)
    band = ds.GetRasterBand(1)
    arr = band.ReadAsArray()
    gt = ds.GetGeoTransform()
    proj_wkt = ds.GetProjection()

    # Vektorisasi poligon ESA per kelas
    logger.info("Melakukan poligonasi raster ke vektor...")
    srs = osr.SpatialReference(wkt=proj_wkt)
    
    mem_drv = ogr.GetDriverByName("Memory")
    mem_ds = mem_drv.CreateDataSource("mem_poly")
    mem_lyr = mem_ds.CreateLayer("tutupan_lahan", srs, ogr.wkbPolygon)
    
    fld_val = ogr.FieldDefn("kelas_val", ogr.OFTInteger)
    mem_lyr.CreateField(fld_val)
    
    # Polygonize
    gdal.Polygonize(band, None, mem_lyr, 0, [], callback=None)
    
    feature_count = mem_lyr.GetFeatureCount()
    logger.info("Hasil poligonasi: %d fitur poligon.", feature_count)

    # Konversi OGR layer ke GeoPandas
    records = []
    mem_lyr.ResetReading()
    for feat in mem_lyr:
        val = feat.GetField("kelas_val")
        if val in ESA_CLASSES:
            import shapely.wkt
            geom = shapely.wkt.loads(feat.GetGeometryRef().ExportToWkt())
            info = ESA_CLASSES[val]
            records.append({
                "geometry": geom,
                "kelas_val": int(val),
                "nama_en": info["nama"],
                "nama_id": info["nama_id"],
                "kategori": info["kategori"],
                "warna_hex": info["warna"],
                "sumber": "ESA WorldCover 10m 2021 v200",
                "tahun_data": "2021",
            })
    
    gdf_aoi = gpd.GeoDataFrame(records, crs="EPSG:32748")
    gdf_aoi["luas_ha"] = gdf_aoi.geometry.area / 10000.0
    
    # Filter poligon sangat kecil (artefak < 100 m2 / 1 piksel) jika ada
    gdf_aoi = gdf_aoi[gdf_aoi["luas_ha"] >= 0.01].copy()

    out_aoi_gpkg = os.path.join(ROOT_DIR, "data", "processed", "tutupan_lahan_aoi.gpkg")
    gdf_aoi.to_file(out_aoi_gpkg, layer="tutupan_lahan", driver="GPKG")
    logger.info("Tersimpan tutupan lahan AOI: %s (%d poligon, total luas: %.2f ha)",
                out_aoi_gpkg, len(gdf_aoi), gdf_aoi["luas_ha"].sum())

    # Potong dengan batas Pasir Sakti
    ps_path = os.path.join(ROOT_DIR, "data", "processed", "batas_pasir_sakti.gpkg")
    ps_gdf = gpd.read_file(ps_path, layer="pasir_sakti")
    
    gdf_ps = gpd.overlay(gdf_aoi, ps_gdf[["adm3_name", "geometry"]], how="intersection")
    gdf_ps["luas_ha"] = gdf_ps.geometry.area / 10000.0
    gdf_ps = gdf_ps[gdf_ps["luas_ha"] >= 0.01].copy()
    
    out_ps_gpkg = os.path.join(ROOT_DIR, "data", "processed", "tutupan_lahan_pasir_sakti.gpkg")
    gdf_ps.to_file(out_ps_gpkg, layer="tutupan_lahan_pasir_sakti", driver="GPKG")
    logger.info("Tersimpan tutupan lahan Pasir Sakti: %s (%d poligon, total luas: %.2f ha)",
                out_ps_gpkg, len(gdf_ps), gdf_ps["luas_ha"].sum())

    # Ringkasan per desa di Pasir Sakti
    desa_path = os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg")
    desa_gdf = gpd.read_file(desa_path, layer="desa_aoi")
    desa_ps = desa_gdf[desa_gdf["fokus_pasir_sakti"] == 1].copy()

    overlay_desa = gpd.overlay(gdf_ps, desa_ps[["adm4_name", "adm4_pcode", "geometry"]], how="intersection")
    overlay_desa["luas_ha_desa"] = overlay_desa.geometry.area / 10000.0

    stat_desa = overlay_desa.groupby(["adm4_name", "nama_id", "kategori"])["luas_ha_desa"].sum().reset_index()
    stat_desa["luas_ha_desa"] = stat_desa["luas_ha_desa"].round(2)

    out_csv = os.path.join(ROOT_DIR, "data", "processed", "statistik_tutupan_lahan_desa.csv")
    stat_desa.to_csv(out_csv, index=False)
    logger.info("Tersimpan statistik per desa: %s (%d baris)", out_csv, len(stat_desa))

    # Ringkasan total per kelas di Pasir Sakti
    ringkasan_ps = gdf_ps.groupby(["kelas_val", "nama_id", "kategori"])["luas_ha"].sum().reset_index()
    ringkasan_ps["persen"] = (ringkasan_ps["luas_ha"] / ringkasan_ps["luas_ha"].sum() * 100).round(2)
    ringkasan_ps["luas_ha"] = ringkasan_ps["luas_ha"].round(2)
    print("\n=== RINGKASAN TUTUPAN LAHAN KECAMATAN PASIR SAKTI (ESA WorldCover 2021) ===")
    print(ringkasan_ps.to_string(index=False))

if __name__ == "__main__":
    main()
