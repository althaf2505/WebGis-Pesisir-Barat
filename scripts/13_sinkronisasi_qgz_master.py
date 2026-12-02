"""
Tahap Pematangan 4:
Sinkronisasi Proyek QGIS Master (mangrove_pasir_sakti.qgz)
Menyusun seluruh layer yang telah tervalidasi dan diolah ke dalam kelompok terstruktur:
- 01_Batas_Administrasi
- 02_Data_Dasar_OSM
- 03_Tutupan_Lahan_&_Elevasi
- 04_Analisis_Dinamika_Garis_Pantai
- 05_Analisis_Kesehatan_Mangrove
- 06_Prioritas_Rehabilitasi_DSS_AHP
- 07_Data_Primer_Digitasi_KTH
- 08_Basemap_&_Inset

Membersihkan duplikasi basemap Google Satelit dan menerapkan simbologi profesional.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, init_qgis, load_config, setup_logger, ROOT_DIR

from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsFillSymbol,
    QgsLineSymbol,
    QgsMarkerSymbol,
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
    QgsSingleSymbolRenderer,
    QgsCategorizedSymbolRenderer,
    QgsClassificationRange,
    QgsRendererCategory,
    QgsPalLayerSettings,
    QgsVectorLayerSimpleLabeling,
    QgsTextFormat,
    QgsTextBufferSettings,
)
from qgis.PyQt.QtGui import QColor, QFont

def main():
    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("13_sinkronisasi_qgz_master")
    logger.info("Memulai sinkronisasi QGIS master project...")

    qgs = init_qgis()
    proj = QgsProject.instance()

    qgz_path = os.path.join(ROOT_DIR, "mangrove_pasir_sakti.qgz")
    if os.path.exists(qgz_path):
        proj.read(qgz_path)
        logger.info("Membaca project awal: %s", qgz_path)
    else:
        proj.clear()
        
    crs_32748 = QgsCoordinateReferenceSystem("EPSG:32748")
    proj.setCrs(crs_32748)
    proj.setTitle("SIG Mangrove Pasir Sakti - Pemantauan Kesehatan & Prioritas Rehabilitasi KTH")

    root = proj.layerTreeRoot()

    # Bersihkan layer duplikat GOOGLE SATELIT jika ada
    google_layers = [l for l in proj.mapLayers().values() if "GOOGLE SATELIT" in l.name()]
    if len(google_layers) > 1:
        for extra_l in google_layers[1:]:
            logger.info("Menghapus duplikat layer: %s (id: %s)", extra_l.name(), extra_l.id())
            proj.removeMapLayer(extra_l.id())

    def get_or_add_group(name):
        grp = root.findGroup(name)
        if grp is None:
            grp = root.addGroup(name)
        return grp

    grp_admin = get_or_add_group("01_Batas_Administrasi")
    grp_osm = get_or_add_group("02_Data_Dasar_OSM")
    grp_landuse = get_or_add_group("03_Tutupan_Lahan_&_Elevasi")
    grp_shoreline = get_or_add_group("04_Analisis_Dinamika_Garis_Pantai")
    grp_health = get_or_add_group("05_Analisis_Kesehatan_Mangrove")
    grp_dss = get_or_add_group("06_Prioritas_Rehabilitasi_DSS_AHP")
    grp_kth = get_or_add_group("07_Data_Primer_Digitasi_KTH")
    grp_base = get_or_add_group("08_Basemap_&_Inset")

    def add_vector_layer(rel_path, layer_name, display_name, target_group):
        uri = f"{os.path.join(ROOT_DIR, rel_path)}|layername={layer_name}"
        # Cek apakah layer sudah ada di project
        for lyr in proj.mapLayers().values():
            if lyr.name() == display_name:
                # Pindahkan ke grup jika belum
                node = root.findLayer(lyr.id())
                if node and node.parent() != target_group:
                    node_clone = node.clone()
                    target_group.addChildNode(node_clone)
                    node.parent().removeChildNode(node)
                return lyr
                
        vl = QgsVectorLayer(uri, display_name, "ogr")
        if not vl.isValid():
            logger.warning("Gagal memuat vector: %s", uri)
            return None
        proj.addMapLayer(vl, False)
        target_group.addLayer(vl)
        logger.info("Ditambahkan layer vektor: %s", display_name)
        return vl

    def add_raster_layer(rel_path, display_name, target_group):
        path = os.path.join(ROOT_DIR, rel_path)
        for lyr in proj.mapLayers().values():
            if lyr.name() == display_name:
                return lyr
        if not os.path.exists(path):
            logger.warning("Raster tidak ditemukan: %s", path)
            return None
        rl = QgsRasterLayer(path, display_name)
        if not rl.isValid():
            logger.warning("Gagal memuat raster: %s", path)
            return None
        proj.addMapLayer(rl, False)
        target_group.addLayer(rl)
        logger.info("Ditambahkan layer raster: %s", display_name)
        return rl

    # 1. Administrasi
    add_vector_layer("data/processed/batas_pasir_sakti.gpkg", "pasir_sakti", "Batas Kec. Pasir Sakti (Fokus)", grp_admin)
    add_vector_layer("data/processed/batas_desa_aoi.gpkg", "desa_aoi", "Batas Desa (Unit Analisis)", grp_admin)
    add_vector_layer("data/processed/batas_kecamatan_aoi.gpkg", "kecamatan_aoi", "Batas Kecamatan Sekitar", grp_admin)
    add_vector_layer("data/processed/masking_luar_pasir_sakti.gpkg", "masking", "Area Luar Fokus (Diredupkan)", grp_admin)
    add_vector_layer("data/processed/aoi_analisis.gpkg", "aoi", "Batas Area Analisis (AOI)", grp_admin)

    # 2. OSM
    add_vector_layer("data/processed/osm_jalan.gpkg", "osm_jalan", "Jaringan Jalan (OSM)", grp_osm)
    add_vector_layer("data/processed/osm_sungai.gpkg", "osm_sungai", "Sungai & Muara (OSM)", grp_osm)
    add_vector_layer("data/processed/osm_garis_pantai.gpkg", "osm_garis_pantai", "Garis Pantai (OSM)", grp_osm)
    add_vector_layer("data/processed/osm_permukiman.gpkg", "osm_permukiman", "Permukiman & Bangunan (OSM)", grp_osm)

    # 3. Tutupan Lahan & Elevasi
    add_vector_layer("data/processed/tutupan_lahan_pasir_sakti.gpkg", "tutupan_lahan_pasir_sakti", "Tutupan Lahan Pasir Sakti (ESA 2021)", grp_landuse)
    add_vector_layer("data/processed/masker_mangrove.gpkg", "masker_mangrove", "Mangrove (ESA WorldCover 2021)", grp_landuse)
    add_vector_layer("data/processed/masker_mangrove_gmw.gpkg", "masker_mangrove_gmw", "Pembanding Mangrove (GMW v3)", grp_landuse)
    add_raster_layer("data/processed/dem_copernicus_30m.tif", "Digital Elevation Model 30m (Copernicus DEM)", grp_landuse)

    # 4. Dinamika Garis Pantai (DSAS EPR)
    vl_transek = add_vector_layer("data/processed/transek_garis_pantai_epr.gpkg", "transek_epr", "Transek Laju Garis Pantai (EPR m/tahun)", grp_shoreline)
    if vl_transek and vl_transek.isValid():
        # Simbologi Kategoris Dinamika Garis Pantai
        cat_epr = [
            QgsRendererCategory("Abrasi Berat", QgsLineSymbol.createSimple({"color": "#b2182b", "width": "0.7"}), "Abrasi Berat (< -5.0 m/thn)"),
            QgsRendererCategory("Abrasi Sedang", QgsLineSymbol.createSimple({"color": "#ef8a62", "width": "0.6"}), "Abrasi Sedang (-5.0 s.d. -1.5 m/thn)"),
            QgsRendererCategory("Abrasi Ringan", QgsLineSymbol.createSimple({"color": "#fddbc7", "width": "0.5"}), "Abrasi Ringan (-1.5 s.d. -0.3 m/thn)"),
            QgsRendererCategory("Stabil", QgsLineSymbol.createSimple({"color": "#999999", "width": "0.4"}), "Stabil (-0.3 s.d. +0.3 m/thn)"),
            QgsRendererCategory("Akresi Ringan", QgsLineSymbol.createSimple({"color": "#d1e5f0", "width": "0.5"}), "Akresi Ringan (+0.3 s.d. +1.5 m/thn)"),
            QgsRendererCategory("Akresi Sedang", QgsLineSymbol.createSimple({"color": "#67a9cf", "width": "0.6"}), "Akresi Sedang (+1.5 s.d. +5.0 m/thn)"),
            QgsRendererCategory("Akresi Berat", QgsLineSymbol.createSimple({"color": "#2166ac", "width": "0.7"}), "Akresi Berat (> +5.0 m/thn)"),
        ]
        vl_transek.setRenderer(QgsCategorizedSymbolRenderer("kelas_dinamika", cat_epr))
        vl_transek.triggerRepaint()

    # 5. Kesehatan Mangrove
    add_raster_layer("data/processed/s2_kesehatan_2026-09.tif", "Kesehatan Mangrove September 2026", grp_health)
    add_vector_layer("data/processed/desa_indikator_terbaru.gpkg", "desa_indikator", "Persentase Mangrove Sehat per Desa (%)", grp_health)
    add_vector_layer("data/processed/desa_centroid_terbaru.gpkg", "desa_centroid", "Luas Mangrove Kritis per Desa (ha)", grp_health)

    # 6. DSS AHP Prioritas Rehabilitasi KTH
    vl_dss = add_vector_layer("data/processed/prioritas_rehabilitasi_kth.gpkg", "prioritas_grid", "Prioritas Lokasi Rehabilitasi KTH (DSS AHP)", grp_dss)
    if vl_dss and vl_dss.isValid():
        cat_dss = [
            QgsRendererCategory("Tinggi", QgsFillSymbol.createSimple({"color": "#d7301f", "outline_color": "#990000", "outline_width": "0.2"}), "Prioritas Tinggi (Skor >= 0.65)"),
            QgsRendererCategory("Sedang", QgsFillSymbol.createSimple({"color": "#fdcc8a", "outline_color": "#d7301f", "outline_width": "0.15"}), "Prioritas Sedang (0.40 - 0.65)"),
            QgsRendererCategory("Rendah", QgsFillSymbol.createSimple({"color": "#fef0d9", "outline_color": "#bdbdbd", "outline_width": "0.1"}), "Prioritas Rendah (< 0.40)"),
        ]
        vl_dss.setRenderer(QgsCategorizedSymbolRenderer("kelas_prioritas", cat_dss))
        vl_dss.setOpacity(0.75)
        vl_dss.triggerRepaint()

    # 7. Template Digitasi Primer KTH
    add_vector_layer("data/templates/template_digitasi.gpkg", "pembibitan_basecamp_kth", "Titik KTH (BELUM TERSEDIA)", grp_kth)
    add_vector_layer("data/templates/template_digitasi.gpkg", "titik_penanaman", "Titik Penanaman (BELUM DIDIGITASI)", grp_kth)
    add_vector_layer("data/templates/template_digitasi.gpkg", "titik_abrasi", "Titik Abrasi (BELUM DIDIGITASI)", grp_kth)
    add_vector_layer("data/templates/template_digitasi.gpkg", "area_rehabilitasi", "Area Rehabilitasi (BELUM DIDIGITASI)", grp_kth)
    add_vector_layer("data/templates/template_digitasi.gpkg", "titik_validasi", "Titik Validasi Lapangan (BELUM DIDIGITASI)", grp_kth)

    # 8. Inset & Basemap
    add_vector_layer("data/processed/lampung_kabupaten.gpkg", "kabupaten", "Kabupaten Provinsi Lampung (Inset)", grp_base)

    # Simpan kembali proyek QGIS
    proj.write(qgz_path)
    logger.info("Sinkronisasi selesai! Berkas proyek tersimpan: %s", qgz_path)
    print("\nPROYEK QGIS BERHASIL DISINKRONISASI:", qgz_path)
    print("Total layer aktif di project:", len(proj.mapLayers()))

if __name__ == "__main__":
    main()
