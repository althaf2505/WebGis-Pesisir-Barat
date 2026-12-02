"""
Mengekspor layer poligon vektor Kesehatan Mangrove September 2026 (P2)
secara read-only dari raster data/processed/s2_kesehatan_2026-09.tif
yang dipotong ke batas Kecamatan Pasir Sakti ke webgis/data/kesehatan_mangrove_2026_09.geojson.
Raster asli tidak diubah sama sekali.
"""
import os
import json
import numpy as np
import geopandas as gpd
from osgeo import gdal, ogr, osr
from shapely.ops import unary_union

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
RASTER_PATH = os.path.join(ROOT_DIR, "data", "processed", "s2_kesehatan_2026-09.tif")
BATAS_PS_PATH = os.path.join(ROOT_DIR, "data", "processed", "batas_pasir_sakti.gpkg")
DESA_PATH = os.path.join(ROOT_DIR, "data", "processed", "batas_desa_aoi.gpkg")
OUT_GEOJSON = os.path.join(ROOT_DIR, "webgis", "data", "kesehatan_mangrove_2026_09.geojson")


def main():
    # Baca raster secara read-only
    ds = gdal.Open(RASTER_PATH, gdal.GA_ReadOnly)
    band = ds.GetRasterBand(1)
    srs = osr.SpatialReference(wkt=ds.GetProjection())

    mem_drv = ogr.GetDriverByName("Memory")
    vds = mem_drv.CreateDataSource("mem_poly")
    vlyr = vds.CreateLayer("kesehatan", srs=srs, geom_type=ogr.wkbPolygon)
    vlyr.CreateField(ogr.FieldDefn("kelas_kode", ogr.OFTInteger))

    gdal.Polygonize(band, None, vlyr, 0, [], callback=None)

    # Convert OGR layer to GeoDataFrame
    from shapely import wkb
    records = []
    for feat in vlyr:
        kode = feat.GetField("kelas_kode")
        if kode not in (1, 2, 3):
            continue
        geom = wkb.loads(bytes(feat.GetGeometryRef().ExportToWkb()))
        records.append({"kelas_kode": int(kode), "geometry": geom})

    ds = None
    vds = None

    gdf = gpd.GeoDataFrame(records, crs="EPSG:32748")
    ps_gdf = gpd.read_file(BATAS_PS_PATH, layer="pasir_sakti")
    gdf_ps = gpd.overlay(gdf, ps_gdf[["adm3_name", "geometry"]], how="intersection")

    # Dissolve per kelas_kode & desa agar ringan (< 300 KB) tapi tetap akurat per kelas
    desa_gdf = gpd.read_file(DESA_PATH, layer="desa_aoi")
    desa_ps = desa_gdf[desa_gdf["fokus_pasir_sakti"] == 1][["adm4_name", "geometry"]]
    gdf_desa = gpd.overlay(gdf_ps, desa_ps, how="intersection")

    # Dissolve by adm4_name + kelas_kode (menghasilkan MultiPolygon per desa & kelas)
    dissolved = gdf_desa.dissolve(by=["adm4_name", "kelas_kode"], as_index=False)
    dissolved["luas_ha"] = (dissolved.geometry.area / 10000.0).round(2)

    label_map = {
        1: ("Kritis", "#d73027", "NDVI < 0,35 atau turun tajam <= -0,15"),
        2: ("Waspada", "#fc8d59", "0,35 <= NDVI < 0,55 atau turun dari Sehat"),
        3: ("Sehat", "#1a9850", "NDVI >= 0,55 dan stabil"),
    }
    dissolved["kelas_nama"] = dissolved["kelas_kode"].map(lambda k: label_map[k][0])
    dissolved["warna_hex"] = dissolved["kelas_kode"].map(lambda k: label_map[k][1])
    dissolved["kriteria"] = dissolved["kelas_kode"].map(lambda k: label_map[k][2])
    dissolved["periode"] = "2026-09"
    dissolved["catatan"] = "Proksi kerapatan tajuk spektral (canopy density proxy), belum dikalibrasi/divalidasi lapangan."

    # Pastikan hanya area positif
    dissolved = dissolved[dissolved["luas_ha"] > 0].copy()
    dissolved_4326 = dissolved.to_crs("EPSG:4326")
    dissolved_4326.to_file(OUT_GEOJSON, driver="GeoJSON")

    # Cek ringkasan luas
    print("Berhasil ekspor:", OUT_GEOJSON)
    print("Ukuran file:", os.path.getsize(OUT_GEOJSON), "bytes")
    print(dissolved.groupby("kelas_nama")["luas_ha"].sum())
    print("Total luas:", dissolved["luas_ha"].sum().round(2), "ha")


if __name__ == "__main__":
    main()
