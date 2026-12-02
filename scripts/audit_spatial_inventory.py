"""
Audit Inventarisasi Data Spasial Proyek SIG Mangrove Pasir Sakti
"""
import os
import glob
from osgeo import gdal, ogr

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

datasets_to_check = [
    # 1. Batas Kecamatan Pasir Sakti
    ("Batas Kecamatan Pasir Sakti (GPKG)", os.path.join(ROOT_DIR, "data", "processed", "batas_pasir_sakti.gpkg"), "vector"),
    ("Batas Kecamatan Pasir Sakti (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "batas_pasir_sakti.geojson"), "vector"),
    ("Batas Kecamatan AOI Sekitar (GPKG)", os.path.join(ROOT_DIR, "data", "processed", "batas_kecamatan_aoi.gpkg"), "vector"),
    
    # 2. Batas Desa
    ("Batas Desa AOI (GPKG)", os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg"), "vector"),
    ("Batas Desa Pasir Sakti (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "batas_desa_pasir_sakti.geojson"), "vector"),
    
    # 3. Batas Kawasan Mangrove
    ("Masker Mangrove Utama (GPKG)", os.path.join(ROOT_DIR, "data", "processed", "masker_mangrove.gpkg"), "vector"),
    ("Masker Mangrove Raster (TIFF)", os.path.join(ROOT_DIR, "data", "processed", "masker_mangrove.tif"), "raster"),
    ("Mangrove ESA 2021 (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "mangrove_esa_2021.geojson"), "vector"),
    ("Mangrove GMW 2020 (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "mangrove_gmw_2020.geojson"), "vector"),
    
    # 4. Garis Pantai & DSAS
    ("Garis Pantai Multitemporal (GPKG)", os.path.join(ROOT_DIR, "data", "processed", "coastline", "garis_pantai_multitemporal.gpkg"), "vector"),
    ("Transek DSAS EPR (GPKG)", os.path.join(ROOT_DIR, "data", "processed", "coastline", "transek_dsas_epr.gpkg"), "vector"),
    ("Transek Garis Pantai EPR (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "transek_garis_pantai_epr.geojson"), "vector"),
    
    # 5. Sungai dan Muara
    ("OSM Sungai (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "osm_sungai.geojson"), "vector"),
    
    # 6. Jalan
    ("OSM Jalan (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "osm_jalan.geojson"), "vector"),
    
    # 7. DEM
    ("DEM Copernicus 30m (TIFF Processed)", os.path.join(ROOT_DIR, "data", "processed", "dem_copernicus_30m.tif"), "raster"),
    ("DEM Copernicus COG (TIFF Raw)", os.path.join(ROOT_DIR, "data", "raw", "Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif"), "raster"),
    
    # 8. Penggunaan Lahan / Tutupan Lahan
    ("Tutupan Lahan Pasir Sakti (GPKG)", os.path.join(ROOT_DIR, "data", "processed", "tutupan_lahan_pasir_sakti.gpkg"), "vector"),
    ("Tutupan Lahan ESA AOI (TIFF)", os.path.join(ROOT_DIR, "data", "processed", "esa_worldcover_aoi.tif"), "raster"),
    ("Tutupan Lahan Fast (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "tutupan_lahan_pasir_sakti_fast.geojson"), "vector"),
    ("Tutupan Lahan Full (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "tutupan_lahan_pasir_sakti.geojson"), "vector"),
    
    # 9. Prioritas Rehabilitasi KTH / Lokasi Tanam
    ("Prioritas Rehabilitasi KTH (GPKG)", os.path.join(ROOT_DIR, "data", "processed", "prioritas_rehabilitasi_kth.gpkg"), "vector"),
    ("Prioritas Rehabilitasi KTH (GeoJSON WebGIS)", os.path.join(ROOT_DIR, "webgis", "data", "prioritas_rehabilitasi_kth.geojson"), "vector"),
    
    # 10. Titik KTH / Template Digitasi
    ("Template Digitasi (GPKG)", os.path.join(ROOT_DIR, "data", "templates", "template_digitasi.gpkg"), "vector"),
]

# Tambahkan 7 raster NDVI standardized
for m in ["03", "04", "05", "06", "07", "08", "09"]:
    datasets_to_check.append((
        f"NDVI Standardized 2026-{m} (TIFF)",
        os.path.join(ROOT_DIR, "data", "processed", "ndvi_standardized", f"NDVI_2026_{m}.tif"),
        "raster"
    ))

print(f"{'No':<3} | {'Nama Data':<40} | {'Format':<8} | {'CRS':<15} | {'Ukuran / Fitur':<20} | {'File Exists'}")
print("-" * 105)

for i, (name, path, dtype) in enumerate(datasets_to_check, 1):
    exists = os.path.exists(path)
    if not exists:
        print(f"{i:<3} | {name:<40} | {'-':<8} | {'-':<15} | {'-':<20} | TIDAK ADA")
        continue
    
    size_mb = os.path.getsize(path) / (1024 * 1024)
    fmt = os.path.splitext(path)[1].upper().replace(".", "")
    crs_str = "Unknown"
    detail_str = ""
    
    try:
        if dtype == "vector":
            ds = ogr.Open(path)
            if ds:
                layer_count = ds.GetLayerCount()
                total_feat = 0
                layers_info = []
                for l_idx in range(layer_count):
                    lyr = ds.GetLayer(l_idx)
                    srs = lyr.GetSpatialRef()
                    if srs:
                        auth_name = srs.GetAuthorityName(None)
                        auth_code = srs.GetAuthorityCode(None)
                        crs_str = f"{auth_name}:{auth_code}" if auth_code else srs.GetName()[:12]
                    feat_cnt = lyr.GetFeatureCount()
                    total_feat += feat_cnt
                    layers_info.append(f"{lyr.GetName()}({feat_cnt})")
                detail_str = f"{total_feat} feat ({size_mb:.2f}MB)"
                ds = None
        else: # raster
            ds = gdal.Open(path)
            if ds:
                proj = ds.GetProjection()
                srs = gdal.osr.SpatialReference(wkt=proj)
                auth_code = srs.GetAuthorityCode(None)
                auth_name = srs.GetAuthorityName(None)
                crs_str = f"{auth_name}:{auth_code}" if auth_code else "Unknown"
                w = ds.RasterXSize
                h = ds.RasterYSize
                gt = ds.GetGeoTransform()
                res_x = abs(gt[1])
                res_y = abs(gt[5])
                detail_str = f"{w}x{h} ({res_x:.1f}m, {size_mb:.2f}MB)"
                ds = None
    except Exception as e:
        detail_str = f"Error: {str(e)[:15]}"
        
    print(f"{i:<3} | {name:<40} | {fmt:<8} | {crs_str:<15} | {detail_str:<20} | ADA")
