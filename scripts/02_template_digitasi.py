"""
Membuat template GeoPackage digitasi mandiri dan validasi lapangan (0 objek / kosong)
beserta konfigurasi form atribut QGIS dan file gaya QML.
"""
import os
import sys
from osgeo import ogr, osr

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, load_config, setup_logger, init_qgis


def create_gpkg_templates(logger):
    out_gpkg = os.path.join("data", "templates", "template_digitasi.gpkg")
    if os.path.exists(out_gpkg):
        os.remove(out_gpkg)

    drv = ogr.GetDriverByName("GPKG")
    ds = drv.CreateDataSource(out_gpkg)
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32748)

    schemas = {
        "titik_penanaman": (
            ogr.wkbPoint,
            [
                ("id_objek", ogr.OFTString, 32),
                ("desa", ogr.OFTString, 80),
                ("jenis_mangrove", ogr.OFTString, 100),
                ("jumlah_bibit", ogr.OFTInteger, 0),
                ("tanggal", ogr.OFTString, 20),
                ("tahun_data", ogr.OFTInteger, 0),
                ("sumber_digitasi", ogr.OFTString, 254),
                ("keterangan", ogr.OFTString, 254),
            ],
        ),
        "titik_abrasi": (
            ogr.wkbPoint,
            [
                ("id_objek", ogr.OFTString, 32),
                ("desa", ogr.OFTString, 80),
                ("tingkat_abrasi", ogr.OFTString, 40),
                ("estimasi_mundur_m", ogr.OFTReal, 0),
                ("tanggal", ogr.OFTString, 20),
                ("tahun_data", ogr.OFTInteger, 0),
                ("sumber_digitasi", ogr.OFTString, 254),
                ("keterangan", ogr.OFTString, 254),
            ],
        ),
        "area_rehabilitasi": (
            ogr.wkbMultiPolygon,
            [
                ("id_objek", ogr.OFTString, 32),
                ("desa", ogr.OFTString, 80),
                ("status_tumbuh", ogr.OFTString, 60),
                ("luas_ha", ogr.OFTReal, 0),
                ("tahun_tanam", ogr.OFTInteger, 0),
                ("tahun_data", ogr.OFTInteger, 0),
                ("sumber_digitasi", ogr.OFTString, 254),
                ("keterangan", ogr.OFTString, 254),
            ],
        ),
        "pembibitan_basecamp_kth": (
            ogr.wkbPoint,
            [
                ("id_kth", ogr.OFTString, 32),
                ("nama_kelompok", ogr.OFTString, 120),
                ("desa", ogr.OFTString, 80),
                ("kapasitas_bibit", ogr.OFTInteger, 0),
                ("jenis_bibit", ogr.OFTString, 120),
                ("tahun_data", ogr.OFTInteger, 0),
                ("sumber_digitasi", ogr.OFTString, 254),
                ("keterangan", ogr.OFTString, 254),
            ],
        ),
        "titik_validasi": (
            ogr.wkbPoint,
            [
                ("id_titik", ogr.OFTString, 32),
                ("desa", ogr.OFTString, 80),
                ("kelas_lapangan", ogr.OFTString, 40),
                ("persen_kanopi", ogr.OFTReal, 0),
                ("tanggal_survei", ogr.OFTString, 20),
                ("kode_foto_vegetasi", ogr.OFTString, 120),
                ("tahun_data", ogr.OFTInteger, 0),
                ("sumber", ogr.OFTString, 254),
                ("catatan", ogr.OFTString, 254),
            ],
        ),
    }

    for lyr_name, (geom_type, fields) in schemas.items():
        lyr = ds.CreateLayer(lyr_name, srs=srs, geom_type=geom_type)
        for fname, ftype, fwidth in fields:
            fd = ogr.FieldDefn(fname, ftype)
            if fwidth > 0:
                fd.SetWidth(fwidth)
            lyr.CreateField(fd)
        logger.info("Template layer dibuat (0 objek): %s", lyr_name)

    ds = None
    return out_gpkg


def apply_qgis_forms(gpkg_path, logger):
    """Simpan template_digitasi.qgz dengan widget dropdown/validasi form atribut di QGIS."""
    qgs = init_qgis()
    from qgis.core import QgsProject, QgsVectorLayer, QgsEditorWidgetSetup

    proj = QgsProject.instance()
    proj.clear()

    value_maps = {
        "titik_abrasi": {
            "tingkat_abrasi": {"Ringan": "Ringan", "Sedang": "Sedang", "Berat": "Berat"}
        },
        "area_rehabilitasi": {
            "status_tumbuh": {
                "Berhasil Tumbuh": "Berhasil Tumbuh",
                "Sebagian Gagal": "Sebagian Gagal",
                "Gagal Tumbuh": "Gagal Tumbuh",
                "Belum Ditanam": "Belum Ditanam",
            }
        },
        "titik_validasi": {
            "kelas_lapangan": {
                "Sehat": "Sehat",
                "Waspada": "Waspada",
                "Kritis": "Kritis",
                "Non-Mangrove": "Non-Mangrove",
            }
        },
    }

    layer_names = [
        "titik_penanaman",
        "titik_abrasi",
        "area_rehabilitasi",
        "pembibitan_basecamp_kth",
        "titik_validasi",
    ]

    for lname in layer_names:
        uri = f"{gpkg_path}|layername={lname}"
        vl = QgsVectorLayer(uri, lname, "ogr")
        if not vl.isValid():
            logger.warning("Layer template invalid: %s", lname)
            continue
        if lname in value_maps:
            for field_name, mapping in value_maps[lname].items():
                idx = vl.fields().indexOf(field_name)
                if idx >= 0:
                    vl.setEditorWidgetSetup(idx, QgsEditorWidgetSetup("ValueMap", {"map": mapping}))
        qml_path = os.path.join("data", "templates", f"{lname}.qml")
        vl.saveNamedStyle(qml_path)
        proj.addMapLayer(vl)

    qgz_path = os.path.join("data", "templates", "template_digitasi.qgz")
    proj.write(qgz_path)
    qgs.exitQgis()
    logger.info("Template QGIS form disimpan: %s", qgz_path)


if __name__ == "__main__":
    ensure_dirs()
    load_config()
    log = setup_logger("02_template_digitasi")
    gpkg = create_gpkg_templates(log)
    apply_qgis_forms(gpkg, log)
