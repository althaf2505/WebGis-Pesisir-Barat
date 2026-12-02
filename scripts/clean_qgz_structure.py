"""
Pembersihan dan Restrukturisasi Grup Layer QGIS Master mangrove_pasir_sakti.qgz
Memastikan kelompok grup hierarki bersih, penamaan konsisten, dan CRS EPSG:32748.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import init_qgis, ROOT_DIR, setup_logger

from qgis.core import (
    QgsProject,
    QgsCoordinateReferenceSystem,
    QgsVectorLayer,
    QgsRasterLayer,
)

def main():
    logger = setup_logger("clean_qgz_structure")
    logger.info("Memulai pembersihan struktur grup QGIS...")

    qgs = init_qgis()
    proj = QgsProject.instance()

    qgz_path = os.path.join(ROOT_DIR, "mangrove_pasir_sakti.qgz")
    proj.read(qgz_path)
    crs_32748 = QgsCoordinateReferenceSystem("EPSG:32748")
    proj.setCrs(crs_32748)
    proj.setTitle("SIG Mangrove Pasir Sakti - Pemantauan Kesehatan & Prioritas Rehabilitasi KTH")

    root = proj.layerTreeRoot()

    # Dapatkan semua layer saat ini berdasarkan nama
    all_layers = {lyr.name(): lyr for lyr in proj.mapLayers().values()}

    # Hapus seluruh grup dan layer dari layer tree
    root.clear()

    # Definisikan struktur grup dan layer yang diinginkan
    groups_def = [
        {
            "name": "01_Batas_Administrasi",
            "layers": [
                "Batas Kec. Pasir Sakti (Fokus)",
                "Batas Desa (Unit Analisis)",
                "Batas Kecamatan Sekitar",
                "Area Luar Fokus (Diredupkan)",
                "Batas Area Analisis (AOI)",
            ]
        },
        {
            "name": "02_Data_Dasar_OSM",
            "layers": [
                "Jaringan Jalan (OSM)",
                "Sungai & Muara (OSM)",
                "Garis Pantai (OSM)",
                "Permukiman & Bangunan (OSM)",
            ]
        },
        {
            "name": "03_Mangrove_&_Elevasi",
            "layers": [
                "Mangrove (ESA WorldCover 2021)",
                "Pembanding Mangrove (GMW v3)",
                "Tutupan Lahan Pasir Sakti (ESA 2021)",
                "Digital Elevation Model 30m (Copernicus DEM)",
            ]
        },
        {
            "name": "04_Data_Primer_Digitasi",
            "layers": [
                "Titik KTH (BELUM TERSEDIA)",
                "Titik Penanaman (BELUM DIDIGITASI)",
                "Titik Abrasi (BELUM DIDIGITASI)",
                "Area Rehabilitasi (BELUM DIDIGITASI)",
                "Titik Validasi Lapangan (BELUM DIDIGITASI)",
            ]
        },
        {
            "name": "05_Analisis_Kesehatan_Mangrove",
            "layers": [
                "Kesehatan Mangrove September 2026",
                "Persentase Mangrove Sehat per Desa (%)",
                "Luas Mangrove Kritis per Desa (ha)",
            ]
        },
        {
            "name": "06_Analisis_Dinamika_Garis_Pantai",
            "layers": [
                "Transek Laju Garis Pantai (EPR m/tahun)",
            ]
        },
        {
            "name": "07_Prioritas_Rehabilitasi_DSS_AHP",
            "layers": [
                "Prioritas Lokasi Rehabilitasi KTH (DSS AHP)",
            ]
        },
        {
            "name": "08_Basemap_&_Inset",
            "layers": [
                "Kabupaten Provinsi Lampung (Inset)",
                "Citra Satelit Esri (Diredupkan)",
                "GOOGLE SATELIT",
            ]
        },
    ]

    # Bangun kembali layer tree
    added_layer_ids = set()
    for gdef in groups_def:
        grp = root.addGroup(gdef["name"])
        for lname in gdef["layers"]:
            if lname in all_layers:
                lyr = all_layers[lname]
                grp.addLayer(lyr)
                added_layer_ids.add(lyr.id())
                logger.info("  [%s] -> %s", gdef["name"], lname)
            else:
                logger.warning("Layer '%s' tidak ditemukan di project mapLayers!", lname)

    # Bersihkan maplayer yang tidak terpakai (orphan layers)
    for lid, lyr in list(proj.mapLayers().items()):
        if lid not in added_layer_ids:
            logger.info("Menghapus orphan layer: %s (id: %s)", lyr.name(), lid)
            proj.removeMapLayer(lid)

    proj.write(qgz_path)
    logger.info("Pembersihan dan restrukturisasi selesai: %s", qgz_path)
    print("RESTRUKTURISASI QGIS BERHASIL!")
    print("Jumlah layer tersisa di proyek:", len(proj.mapLayers()))

if __name__ == "__main__":
    main()
