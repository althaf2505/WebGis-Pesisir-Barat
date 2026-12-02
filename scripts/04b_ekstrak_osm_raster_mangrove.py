"""
Tahap A bagian 2:
1. Ekstrak OSM (jalan, sungai, permukiman, garis pantai, landuse, dermaga) dari sumatra-latest.osm.pbf ke AOI.
2. Klip & proyeksi ulang ESA WorldCover 2021 (kelas 95) dan Global Mangrove Watch v3 (2020) ke EPSG:32748.
3. Bandingkan luas masker mangrove ESA vs GMW (di Pasir Sakti & seluruh AOI) dan pilih masker utama.
4. Klip Copernicus DEM GLO-30 ke AOI (EPSG:32748).
"""
import csv
import os
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger

import geopandas as gpd
import numpy as np
import pandas as pd
from osgeo import gdal, ogr, osr
from shapely.ops import unary_union

gdal.UseExceptions()

_qgis_bin_candidates = [
    r"D:\QGISsig\bin",
    r"C:\Program Files\QGIS 3.44.13\bin",
]
_qgis_bin = next((p for p in _qgis_bin_candidates if os.path.isdir(p)), _qgis_bin_candidates[0])
OGR2OGR = os.path.join(_qgis_bin, "ogr2ogr.exe")
GDALWARP = os.path.join(_qgis_bin, "gdalwarp.exe")


def run_cmd(cmd, logger):
    logger.info("CMD: %s", " ".join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        logger.error("CMD failed (%d): %s", res.returncode, res.stderr)
        raise RuntimeError(res.stderr)
    return res.stdout


def extract_osm(aoi_gdf, logger):
    pbf = os.path.join("data", "raw", "sumatra-latest.osm.pbf")
    aoi_4326 = aoi_gdf.to_crs("EPSG:4326")
    minx, miny, maxx, maxy = aoi_4326.total_bounds
    spat = [str(minx - 0.02), str(miny - 0.02), str(maxx + 0.02), str(maxy + 0.02)]
    aoi_geom = aoi_gdf.geometry.iloc[0]

    tmp_gpkg = os.path.join("data", "processed", "_osm_aoi_raw.gpkg")
    if os.path.exists(tmp_gpkg):
        os.remove(tmp_gpkg)

    for osm_lyr in ["lines", "multipolygons", "points"]:
        cmd = [
            OGR2OGR,
            "-f", "GPKG",
            "-append" if os.path.exists(tmp_gpkg) else "-overwrite",
            tmp_gpkg,
            pbf,
            osm_lyr,
            "-spat", *spat,
            "-t_srs", "EPSG:32748",
            "-nln", osm_lyr,
        ]
        run_cmd(cmd, logger)

    def clip_save(gdf, out_name):
        if len(gdf) > 0:
            gdf = gdf.copy()
            gdf["geometry"] = gdf["geometry"].make_valid()
            gdf = gdf[gdf.geometry.intersects(aoi_geom)].copy()
            gdf["geometry"] = gdf.geometry.intersection(aoi_geom)
            gdf = gdf[~gdf.geometry.is_empty & gdf.geometry.notnull()].copy()
        gdf["sumber"] = "OpenStreetMap (Geofabrik Sumatra)"
        gdf["tahun_data"] = 2026
        out_path = os.path.join("data", "processed", f"{out_name}.gpkg")
        if len(gdf) == 0:
            gdf = gpd.GeoDataFrame({"sumber": pd.Series(dtype="str"), "tahun_data": pd.Series(dtype="int64")}, geometry=[], crs="EPSG:32748")
        gdf.to_file(out_path, layer=out_name, driver="GPKG")
        logger.info("OSM %s: %d fitur dalam AOI", out_name, len(gdf))
        return gdf

    lines = gpd.read_file(tmp_gpkg, layer="lines")
    mpoly = gpd.read_file(tmp_gpkg, layer="multipolygons")
    pts = gpd.read_file(tmp_gpkg, layer="points")

    def has_tag(df, key, vals=None):
        mask = pd.Series(False, index=df.index)
        if key in df.columns:
            col = df[key].fillna("").astype(str)
            if vals is None:
                mask |= col.str.len() > 0
            else:
                mask |= col.isin(vals)
        if "other_tags" in df.columns:
            ot = df["other_tags"].fillna("").astype(str)
            if vals is None:
                mask |= ot.map(lambda s: f'"{key}"=>' in s)
            else:
                mask |= ot.map(lambda s: any(f'"{key}"=>"{v}"' in s for v in vals))
        return mask

    clip_save(lines[has_tag(lines, "highway")], "osm_jalan")
    clip_save(lines[has_tag(lines, "waterway")], "osm_sungai")
    clip_save(lines[has_tag(lines, "natural", ["coastline"])], "osm_garis_pantai")
    clip_save(mpoly[has_tag(mpoly, "building") | has_tag(mpoly, "landuse", ["residential"])], "osm_permukiman")
    clip_save(
        mpoly[has_tag(mpoly, "landuse") | has_tag(mpoly, "natural", ["wetland", "water", "wood", "scrub", "sand", "beach", "mud"])],
        "osm_landuse",
    )

    derm_pts = pts[has_tag(pts, "man_made", ["pier"]) | has_tag(pts, "amenity", ["ferry_terminal"]) | has_tag(pts, "harbour")].copy()
    derm_lines = lines[has_tag(lines, "man_made", ["pier"]) | has_tag(lines, "harbour")].copy()
    derm_parts = []
    for df_d in (derm_pts, derm_lines):
        if len(df_d) > 0:
            d = df_d.copy()
            d["geometry"] = d.geometry.centroid
            cols = [c for c in ["name"] if c in d.columns]
            derm_parts.append(d[cols + ["geometry"]])
    if derm_parts:
        derm_all = gpd.GeoDataFrame(pd.concat(derm_parts, ignore_index=True), crs="EPSG:32748")
    else:
        derm_all = gpd.GeoDataFrame({"name": pd.Series(dtype="str")}, geometry=[], crs="EPSG:32748")
    clip_save(derm_all, "osm_dermaga")

    if os.path.exists(tmp_gpkg):
        os.remove(tmp_gpkg)


def warp_to_aoi(src_path, dst_path, aoi_gpkg, res_m, resampling, nodata, logger):
    cmd = [
        GDALWARP,
        "-overwrite",
        "-t_srs", "EPSG:32748",
        "-tr", str(res_m), str(res_m),
        "-tap",
        "-r", resampling,
        "-cutline", aoi_gpkg,
        "-crop_to_cutline",
        "-dstnodata", str(nodata),
        "-co", "COMPRESS=LZW",
        src_path,
        dst_path,
    ]
    run_cmd(cmd, logger)


def polygonize_mask(tif_path, gpkg_path, layer_name, sumber_label, tahun_data, logger):
    ds = gdal.Open(tif_path)
    band = ds.GetRasterBand(1)
    arr = band.ReadAsArray()
    n_pix = int(np.sum(arr == 1))
    if n_pix == 0:
        ds = None
        empty = gpd.GeoDataFrame(
            {"kelas_val": pd.Series(dtype="int64"), "luas_ha": pd.Series(dtype="float64"),
             "sumber": pd.Series(dtype="str"), "tahun_data": pd.Series(dtype="int64")},
            geometry=[], crs="EPSG:32748",
        )
        empty.to_file(gpkg_path, layer=layer_name, driver="GPKG")
        logger.info("Polygonize %s: 0 piksel mangrove", layer_name)
        return empty

    drv = ogr.GetDriverByName("GPKG")
    if os.path.exists(gpkg_path):
        os.remove(gpkg_path)
    out_ds = drv.CreateDataSource(gpkg_path)
    srs = osr.SpatialReference()
    srs.ImportFromWkt(ds.GetProjection())
    out_lyr = out_ds.CreateLayer(layer_name, srs=srs, geom_type=ogr.wkbPolygon)
    out_lyr.CreateField(ogr.FieldDefn("kelas_val", ogr.OFTInteger))
    gdal.Polygonize(band, band, out_lyr, 0, [], callback=None)
    out_ds.FlushCache()
    out_lyr = None
    out_ds = None
    ds = None

    gdf = gpd.read_file(gpkg_path, layer=layer_name)
    gdf = gdf[gdf["kelas_val"] == 1].copy()
    if len(gdf) > 0:
        gdf["geometry"] = gdf["geometry"].make_valid()
        gdf["luas_ha"] = gdf.geometry.area / 10000.0
    else:
        gdf["luas_ha"] = pd.Series(dtype="float64")
    gdf["sumber"] = sumber_label
    gdf["tahun_data"] = tahun_data
    gdf.to_file(gpkg_path, layer=layer_name, driver="GPKG")
    logger.info("Polygonize %s: %d poligon, total %.2f ha", layer_name, len(gdf), gdf["luas_ha"].sum() if len(gdf) else 0.0)
    return gdf


def build_mangrove_masks_and_dem(aoi_gpkg, ps_gdf, logger):
    # 1. ESA WorldCover 2021 (10m, class 95 = Mangroves)
    esa_raw = os.path.join("data", "raw", "ESA_WorldCover_10m_2021_v200_S06E105_Map.tif")
    esa_aoi = os.path.join("data", "processed", "esa_worldcover_aoi.tif")
    warp_to_aoi(esa_raw, esa_aoi, aoi_gpkg, 10, "near", 0, logger)

    ds = gdal.Open(esa_aoi)
    arr = ds.GetRasterBand(1).ReadAsArray()
    mask_esa = (arr == 95).astype(np.uint8)
    esa_mask_tif = os.path.join("data", "processed", "masker_mangrove_esa.tif")
    drv = gdal.GetDriverByName("GTiff")
    out = drv.Create(esa_mask_tif, ds.RasterXSize, ds.RasterYSize, 1, gdal.GDT_Byte, ["COMPRESS=LZW"])
    out.SetGeoTransform(ds.GetGeoTransform())
    out.SetProjection(ds.GetProjection())
    b = out.GetRasterBand(1)
    b.SetNoDataValue(0)
    b.WriteArray(mask_esa)
    out = None
    ds = None

    gdf_esa = polygonize_mask(
        esa_mask_tif,
        os.path.join("data", "processed", "masker_mangrove_esa.gpkg"),
        "masker_mangrove_esa",
        "ESA WorldCover 10m 2021 v200 (Kelas 95 Mangroves)",
        2021,
        logger,
    )

    # 2. Global Mangrove Watch v3 (2020) — GMW menamai tile dari sudut kiri-atas, sehingga -5..-6 S ada di S05E105
    gmw_zip = os.path.join("data", "raw", "gmw_v3_2020_gtiff.zip")
    gmw_tmp_dir = os.path.join("data", "processed", "_gmw_tmp")
    os.makedirs(gmw_tmp_dir, exist_ok=True)
    with zipfile.ZipFile(gmw_zip) as z:
        tile_name = "gmw_v3_2020/GMW_S05E105_2020_v3.tif"
        z.extract(tile_name, gmw_tmp_dir)
    gmw_raw = os.path.join(gmw_tmp_dir, tile_name)
    gmw_mask_tif = os.path.join("data", "processed", "masker_mangrove_gmw.tif")
    warp_to_aoi(gmw_raw, gmw_mask_tif, aoi_gpkg, 25, "near", 0, logger)
    # Normalisasi ke 1/0
    ds_g = gdal.Open(gmw_mask_tif, gdal.GA_Update)
    arr_g = ds_g.GetRasterBand(1).ReadAsArray()
    arr_g_bin = (arr_g == 1).astype(np.uint8)
    ds_g.GetRasterBand(1).SetNoDataValue(0)
    ds_g.GetRasterBand(1).WriteArray(arr_g_bin)
    ds_g.FlushCache()
    ds_g = None

    gdf_gmw = polygonize_mask(
        gmw_mask_tif,
        os.path.join("data", "processed", "masker_mangrove_gmw.gpkg"),
        "masker_mangrove_gmw",
        "Global Mangrove Watch v3.0 (Tahun 2020)",
        2020,
        logger,
    )

    # 3. Bandingkan luas ESA vs GMW (di AOI dan di Pasir Sakti)
    ps_geom = ps_gdf.geometry.iloc[0]
    esa_aoi_ha = float(gdf_esa["luas_ha"].sum())
    gmw_aoi_ha = float(gdf_gmw["luas_ha"].sum())
    esa_ps_ha = float(gdf_esa.geometry.intersection(ps_geom).area.sum() / 10000.0) if len(gdf_esa) else 0.0
    gmw_ps_ha = float(gdf_gmw.geometry.intersection(ps_geom).area.sum() / 10000.0) if len(gdf_gmw) else 0.0

    esa_u = unary_union(gdf_esa.geometry.tolist()) if len(gdf_esa) else None
    gmw_u = unary_union(gdf_gmw.geometry.tolist()) if len(gdf_gmw) else None
    irisan_aoi_ha = float(esa_u.intersection(gmw_u).area / 10000.0) if (esa_u and gmw_u) else 0.0
    irisan_ps_ha = float(esa_u.intersection(gmw_u).intersection(ps_geom).area / 10000.0) if (esa_u and gmw_u) else 0.0

    comp_rows = [
        {"wilayah": "Kec. Pasir Sakti", "esa_worldcover_2021_ha": round(esa_ps_ha, 2), "gmw_v3_2020_ha": round(gmw_ps_ha, 2),
         "selisih_esa_minus_gmw_ha": round(esa_ps_ha - gmw_ps_ha, 2), "irisan_ha": round(irisan_ps_ha, 2)},
        {"wilayah": "Seluruh AOI", "esa_worldcover_2021_ha": round(esa_aoi_ha, 2), "gmw_v3_2020_ha": round(gmw_aoi_ha, 2),
         "selisih_esa_minus_gmw_ha": round(esa_aoi_ha - gmw_aoi_ha, 2), "irisan_ha": round(irisan_aoi_ha, 2)},
    ]
    comp_csv = os.path.join("data", "processed", "perbandingan_masker_mangrove.csv")
    pd.DataFrame(comp_rows).to_csv(comp_csv, index=False)
    logger.info("Perbandingan masker mangrove:\n%s", pd.DataFrame(comp_rows).to_string(index=False))

    # Gunakan ESA WorldCover 2021 (10 m) sebagai masker utama karena resolusi 10 m sama dengan Sentinel-2
    # dan tetap simpan GMW v3 sebagai pembanding.
    import shutil
    shutil.copyfile(esa_mask_tif, os.path.join("data", "processed", "masker_mangrove.tif"))
    gdf_esa.to_file(os.path.join("data", "processed", "masker_mangrove.gpkg"), layer="masker_mangrove", driver="GPKG")

    # 4. Copernicus DEM GLO-30 (30m)
    dem_raw = os.path.join("data", "raw", "Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif")
    dem_aoi = os.path.join("data", "processed", "dem_copernicus_30m.tif")
    warp_to_aoi(dem_raw, dem_aoi, aoi_gpkg, 30, "bilinear", -9999.0, logger)
    logger.info("DEM Copernicus GLO-30 tersimpan: %s", dem_aoi)


def main():
    ensure_dirs()
    load_config()
    logger = setup_logger("04b_ekstrak_osm_raster_mangrove")
    aoi_gpkg = os.path.join("data", "processed", "aoi_analisis.gpkg")
    ps_gpkg = os.path.join("data", "processed", "batas_pasir_sakti.gpkg")
    aoi_gdf = gpd.read_file(aoi_gpkg)
    ps_gdf = gpd.read_file(ps_gpkg)

    if not os.path.exists(os.path.join("data", "processed", "osm_jalan.gpkg")) or "--force-osm" in sys.argv:
        extract_osm(aoi_gdf, logger)
    else:
        logger.info("Layer OSM sudah ada di data/processed/; lewati ekstraksi OSM (pakai --force-osm untuk ulang).")
    build_mangrove_masks_and_dem(aoi_gpkg, ps_gdf, logger)
    logger.info("Ekstraksi OSM, masker mangrove, dan DEM selesai.")


if __name__ == "__main__":
    main()
