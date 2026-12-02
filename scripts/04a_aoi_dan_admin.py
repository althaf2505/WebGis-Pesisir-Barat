"""
Tahap A bagian 1:
Membentuk batas administrasi nyata (Lampung, kabupaten, kecamatan fokus Pasir Sakti,
kecamatan berbatasan, desa unit analisis, dan batas luar AOI non-persegi) dari HDX COD-AB Indonesia.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger

import geopandas as gpd
import pandas as pd
import pyogrio
from shapely.ops import unary_union


def make_valid_gdf(gdf):
    gdf = gdf.copy()
    gdf["geometry"] = gdf["geometry"].make_valid()
    gdf = gdf[~gdf.geometry.is_empty & gdf.geometry.notnull()]
    return gdf


def main():
    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("04a_aoi_dan_admin")
    crs_ana = cfg["proyek"]["crs_analisis"]
    hdx_zip = "/vsizip/" + os.path.join("data", "raw", "idn_admin_boundaries.gdb.zip")

    logger.info("Membaca batas provinsi/kabupaten Lampung dari HDX COD-AB...")
    adm2 = pyogrio.read_dataframe(hdx_zip, layer="idn_admin2")
    adm2_lpg = make_valid_gdf(adm2[adm2["adm1_name"] == "Lampung"]).to_crs(crs_ana)
    adm2_lpg["sumber"] = "HDX COD-AB Indonesia (BPS/BIG)"
    adm2_lpg["tahun_data"] = 2025
    adm2_lpg.to_file(os.path.join("data", "processed", "lampung_kabupaten.gpkg"), layer="kabupaten", driver="GPKG")

    logger.info("Membaca batas kecamatan (ADM3) Lampung...")
    adm3 = pyogrio.read_dataframe(hdx_zip, layer="idn_admin3")
    adm3_lpg = make_valid_gdf(adm3[adm3["adm1_name"] == "Lampung"]).to_crs(crs_ana)

    ps_mask = (adm3_lpg["adm2_name"] == "Lampung Timur") & (adm3_lpg["adm3_name"] == cfg["aoi"]["kecamatan_fokus"])
    pasir_sakti = adm3_lpg[ps_mask].copy()
    assert len(pasir_sakti) == 1, f"Pasir Sakti tidak unik: {len(pasir_sakti)}"
    ps_geom = pasir_sakti.geometry.iloc[0]

    # Kecamatan yang berbatasan langsung (dalam radius 50 m untuk toleransi celah batas)
    touch_mask = adm3_lpg.geometry.intersects(ps_geom.buffer(50.0))
    kec_aoi = adm3_lpg[touch_mask].copy()
    kec_aoi["is_fokus"] = kec_aoi["adm3_name"] == cfg["aoi"]["kecamatan_fokus"]
    kec_aoi["sumber"] = "HDX COD-AB Indonesia (BPS/BIG)"
    kec_aoi["tahun_data"] = 2025
    logger.info("Kecamatan fokus + berbatasan (%d): %s", len(kec_aoi), kec_aoi["adm3_name"].tolist())

    # Bentuk AOI non-persegi:
    # Daratan = Pasir Sakti + kecamatan berbatasan + penyangga darat aoi_buffer_km (dibatasi poligon daratan Lampung)
    # Laut = penyangga buffer_laut_km (3 km) ke arah laut dari batas darat gabungan
    buf_darat_m = float(cfg["aoi"]["aoi_buffer_km"]) * 1000.0
    buf_laut_m = float(cfg["aoi"]["buffer_laut_km"]) * 1000.0

    lampung_daratan = unary_union(adm2_lpg.geometry.tolist())
    gabung_kec = unary_union(kec_aoi.geometry.tolist())
    darat_buffer = ps_geom.buffer(buf_darat_m).intersection(lampung_daratan)
    aoi_daratan = unary_union([gabung_kec, darat_buffer]).buffer(0)

    # Tambahkan penyangga 3 km ke laut di sepanjang pesisir area Pasir Sakti + tetangga
    laut_ekspansi = gabung_kec.buffer(buf_laut_m).difference(lampung_daratan)
    aoi_total = unary_union([aoi_daratan, laut_ekspansi]).buffer(0)

    # Simpan AOI, Pasir Sakti fokus, dan Masking luar Pasir Sakti (di dalam AOI)
    pasir_sakti["sumber"] = "HDX COD-AB Indonesia (BPS/BIG)"
    pasir_sakti["tahun_data"] = 2025
    pasir_sakti.to_file(os.path.join("data", "processed", "batas_pasir_sakti.gpkg"), layer="pasir_sakti", driver="GPKG")

    kec_aoi.to_file(os.path.join("data", "processed", "batas_kecamatan_aoi.gpkg"), layer="kecamatan_aoi", driver="GPKG")

    aoi_gdf = gpd.GeoDataFrame(
        [{"nama": "AOI Pasir Sakti & Sekitar", "sumber": "Turunan HDX COD-AB (non-persegi)", "tahun_data": 2025, "geometry": aoi_total}],
        crs=crs_ana,
    )
    aoi_gdf.to_file(os.path.join("data", "processed", "aoi_analisis.gpkg"), layer="aoi", driver="GPKG")

    mask_luar = aoi_total.difference(ps_geom)
    mask_gdf = gpd.GeoDataFrame(
        [{"nama": "Area Luar Fokus Pasir Sakti", "sumber": "Turunan HDX COD-AB", "tahun_data": 2025, "geometry": mask_luar}],
        crs=crs_ana,
    )
    mask_gdf.to_file(os.path.join("data", "processed", "masking_luar_pasir_sakti.gpkg"), layer="masking", driver="GPKG")

    # Unit analisis = Desa (ADM4) dalam AOI
    logger.info("Membaca batas desa (ADM4) Lampung...")
    adm4 = pyogrio.read_dataframe(hdx_zip, layer="idn_admin4")
    adm4_lpg = make_valid_gdf(adm4[adm4["adm1_name"] == "Lampung"]).to_crs(crs_ana)
    desa_aoi = adm4_lpg[adm4_lpg.geometry.intersects(aoi_total)].copy()
    # Pastikan desa dengan irisan area > 1 ha masuk
    desa_aoi["luas_irisan_ha"] = desa_aoi.geometry.intersection(aoi_total).area / 10000.0
    desa_aoi = desa_aoi[desa_aoi["luas_irisan_ha"] > 1.0].copy()
    desa_aoi["fokus_pasir_sakti"] = (
        (desa_aoi["adm2_name"] == "Lampung Timur") & (desa_aoi["adm3_name"] == cfg["aoi"]["kecamatan_fokus"])
    )
    desa_aoi["luas_ha"] = desa_aoi.geometry.area / 10000.0
    desa_aoi["sumber"] = "HDX COD-AB Indonesia (BPS/BIG)"
    desa_aoi["tahun_data"] = 2025
    desa_aoi.to_file(os.path.join("data", "processed", "batas_desa_aoi.gpkg"), layer="desa_aoi", driver="GPKG")

    ps_desas = desa_aoi[desa_aoi["fokus_pasir_sakti"]]
    logger.info("Total desa dalam AOI: %d (dalam Pasir Sakti: %d -> %s)",
                len(desa_aoi), len(ps_desas), sorted(ps_desas["adm4_name"].tolist()))
    logger.info("AOI bounds EPSG:32748: %s | EPSG:4326: %s",
                aoi_gdf.total_bounds.round(1).tolist(),
                aoi_gdf.to_crs("EPSG:4326").total_bounds.round(4).tolist())


if __name__ == "__main__":
    main()
