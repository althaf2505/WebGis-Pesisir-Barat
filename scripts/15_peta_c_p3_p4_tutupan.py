"""
Tahap Pematangan Layout Kartografi:
Membangun dan mengekspor:
1. P3: Peta Dinamika Garis Pantai (EPR 7 Kelas DSAS, Angelina et al., 2025)
2. P4: Peta Prioritas Lokasi Rehabilitasi Mangrove KTH (Grid DSS AHP Saaty)
3. P_Tutupan_Lahan: Peta Tutupan Lahan Multikelas ESA WorldCover 2021
ke outputs/ (PNG 300 dpi + PDF) serta memperbarui mangrove_pasir_sakti.qgz.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, init_qgis, load_config, setup_logger, ROOT_DIR

import geopandas as gpd
import pandas as pd
from qgis.core import (
    Qgis,
    QgsCategorizedSymbolRenderer,
    QgsClassificationRange,
    QgsCoordinateReferenceSystem,
    QgsFillSymbol,
    QgsGraduatedSymbolRenderer,
    QgsLayoutExporter,
    QgsLayoutItemLabel,
    QgsLayoutItemLegend,
    QgsLayoutItemMap,
    QgsLayoutItemPage,
    QgsLayoutItemPicture,
    QgsLayoutItemScaleBar,
    QgsLayoutMeasurement,
    QgsLayoutPoint,
    QgsLayoutSize,
    QgsLegendStyle,
    QgsLineSymbol,
    QgsMarkerSymbol,
    QgsPalLayerSettings,
    QgsPrintLayout,
    QgsProject,
    QgsProperty,
    QgsRectangle,
    QgsRendererCategory,
    QgsRuleBasedLabeling,
    QgsRuleBasedRenderer,
    QgsSimpleFillSymbolLayer,
    QgsSimpleLineSymbolLayer,
    QgsSimpleMarkerSymbolLayer,
    QgsSingleSymbolRenderer,
    QgsSymbolLayer,
    QgsTextBufferSettings,
    QgsTextFormat,
    QgsUnitTypes,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont


def add_common_a4_layout(proj, layout_name, title, subtitle, map_layers, extent_rect,
                         legend_layers, temuan_txt, cara_txt, meta_txt, cfg):
    mgr = proj.layoutManager()
    for ex in mgr.layouts():
        if ex.name() == layout_name:
            mgr.removeLayout(ex)

    layout = QgsPrintLayout(proj)
    layout.initializeDefaults()
    layout.setName(layout_name)
    layout.pageCollection().page(0).setPageSize("A4", QgsLayoutItemPage.Orientation.Landscape)
    mgr.addLayout(layout)

    crs_32748 = QgsCoordinateReferenceSystem("EPSG:32748")

    def add_label(text, x, y, w, h, size_pt=9, bold=False, color="#1a1a1a", bg=None, border=False,
                  align_h=Qt.AlignLeft, align_v=Qt.AlignTop):
        lbl = QgsLayoutItemLabel(layout)
        lbl.setText(text)
        font = QFont("Arial")
        font.setPointSizeF(float(size_pt))
        if bold:
            font.setBold(True)
        lbl.setFont(font)
        lbl.setFontColor(QColor(color))
        lbl.setHAlign(align_h)
        lbl.setVAlign(align_v)
        lbl.setMarginX(2.0)
        lbl.setMarginY(1.5)
        if bg:
            lbl.setBackgroundEnabled(True)
            lbl.setBackgroundColor(QColor(bg))
        if border:
            lbl.setFrameEnabled(True)
            lbl.setFrameStrokeWidth(QgsLayoutMeasurement(0.25, QgsUnitTypes.LayoutMillimeters))
            lbl.setFrameStrokeColor(QColor("#bdbdbd"))
        lbl.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
        lbl.attemptResize(QgsLayoutSize(w, h, QgsUnitTypes.LayoutMillimeters))
        layout.addLayoutItem(lbl)
        return lbl

    add_label(title, 8, 5, 281, 8, size_pt=12.5, bold=True, color="#ffffff", bg="#005a32", align_v=Qt.AlignVCenter)
    add_label(subtitle, 8, 13, 281, 6, size_pt=8.2, color="#252525", bg="#edf8e9", border=True, align_v=Qt.AlignVCenter)

    map_item = QgsLayoutItemMap(layout)
    map_item.attemptMove(QgsLayoutPoint(12, 22, QgsUnitTypes.LayoutMillimeters))
    map_item.attemptResize(QgsLayoutSize(188, 165, QgsUnitTypes.LayoutMillimeters))
    map_item.setCrs(crs_32748)
    map_item.setLayers(map_layers)
    map_item.setKeepLayerSet(True)
    map_item.zoomToExtent(extent_rect)
    map_item.setFrameEnabled(True)
    map_item.setFrameStrokeWidth(QgsLayoutMeasurement(0.35, QgsUnitTypes.LayoutMillimeters))
    map_item.setBackgroundEnabled(True)
    map_item.setBackgroundColor(QColor("#eef5fb"))

    grid = map_item.grid()
    grid.setEnabled(True)
    grid.setName("Grid Geografis")
    grid.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
    grid.setIntervalX(0.05)
    grid.setIntervalY(0.05)
    grid.setStyle(1)
    grid.setFrameStyle(3)
    grid.setFrameWidth(1.2)
    grid.setAnnotationEnabled(True)
    grid.setAnnotationPrecision(2)
    grid.setAnnotationPosition(1, 0)
    grid.setAnnotationPosition(1, 2)
    grid.setAnnotationDisplay(0, 0)
    grid.setAnnotationDisplay(3, 1)
    grid.setAnnotationDisplay(0, 2)
    grid.setAnnotationDisplay(3, 3)
    grid.setAnnotationDirection(1, 0)
    f_grid = QFont("Arial")
    f_grid.setPointSizeF(6.5)
    grid.setAnnotationFont(f_grid)
    layout.addLayoutItem(map_item)

    # Sidebar legenda + Temuan + Metodologi
    legend = QgsLayoutItemLegend(layout)
    legend.setTitle("LEGENDA")
    legend.setLinkedMap(map_item)
    legend.setAutoUpdateModel(False)
    root_leg = legend.model().rootGroup()
    root_leg.clear()
    for lyr in legend_layers:
        root_leg.addLayer(lyr)
    legend.setStyleFont(QgsLegendStyle.Title, QFont("Arial", 8, QFont.Bold))
    f_leg = QFont("Arial")
    f_leg.setPointSizeF(7.0)
    legend.setStyleFont(QgsLegendStyle.SymbolLabel, f_leg)
    legend.setSymbolWidth(4.5)
    legend.setSymbolHeight(3.0)
    legend.setBoxSpace(1.5)
    legend.setResizeToContents(False)
    legend.setFrameEnabled(True)
    legend.setFrameStrokeWidth(QgsLayoutMeasurement(0.25, QgsUnitTypes.LayoutMillimeters))
    legend.setFrameStrokeColor(QColor("#bdbdbd"))
    legend.setBackgroundEnabled(True)
    legend.setBackgroundColor(QColor("#ffffff"))
    legend.attemptMove(QgsLayoutPoint(204, 22, QgsUnitTypes.LayoutMillimeters))
    legend.attemptResize(QgsLayoutSize(85, 96, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(legend)

    add_label(temuan_txt, 204, 118, 85, 41, size_pt=6.1, color="#1a1a1a", bg="#f7fcf5", border=True)
    add_label(cara_txt, 204, 160, 85, 30, size_pt=5.6, color="#1a1a1a", bg="#fffef7", border=True)

    north = QgsLayoutItemPicture(layout)
    north_candidates = [
        r"D:\QGISsig\apps\qgis-ltr\svg\arrows\NorthArrow_02.svg",
        r"C:\Program Files\QGIS 3.44.13\apps\qgis-ltr\svg\arrows\NorthArrow_02.svg",
    ]
    north_svg = next((p for p in north_candidates if os.path.exists(p)), None)
    if north_svg:
        north.setPicturePath(north_svg)
    north.attemptMove(QgsLayoutPoint(12, 191, QgsUnitTypes.LayoutMillimeters))
    north.attemptResize(QgsLayoutSize(10, 12, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(north)

    sb = QgsLayoutItemScaleBar(layout)
    sb.setStyle("Single Box")
    sb.setLinkedMap(map_item)
    sb.setUnits(QgsUnitTypes.DistanceKilometers)
    sb.setUnitLabel("km")
    sb.setNumberOfSegments(4)
    sb.setNumberOfSegmentsLeft(0)
    sb.setUnitsPerSegment(2.0)
    f_sb = QFont("Arial")
    f_sb.setPointSizeF(7.5)
    sb.setFont(f_sb)
    sb.setHeight(2.5)
    sb.attemptMove(QgsLayoutPoint(25, 191, QgsUnitTypes.LayoutMillimeters))
    sb.attemptResize(QgsLayoutSize(65, 12, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(sb)

    add_label(meta_txt, 95, 192, 194, 13, size_pt=6.6, color="#333333", bg="#f7f7f7", border=True, align_v=Qt.AlignVCenter)
    return layout


def export_layout(layout, png_path, pdf_path, dpi, logger):
    exp = QgsLayoutExporter(layout)
    img_s = QgsLayoutExporter.ImageExportSettings()
    img_s.dpi = int(dpi)
    r1 = exp.exportToImage(png_path, img_s)
    r2 = exp.exportToPdf(pdf_path, QgsLayoutExporter.PdfExportSettings())
    logger.info("Ekspor %s -> PNG=%s, PDF=%s", layout.name(), r1, r2)


def main():
    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("15_peta_c_p3_p4_tutupan")
    logger.info("Memulai pembuatan layout kartografi P3, P4, dan Tutupan Lahan...")

    qgs = init_qgis()
    proj = QgsProject.instance()
    proj.read("mangrove_pasir_sakti.qgz")

    # Ambil layer dasar dari project
    def find_by_name(substr):
        for lyr in proj.mapLayers().values():
            if substr.lower() in lyr.name().lower():
                return lyr
        return None

    vl_desa_base = find_by_name("Batas Desa (Unit Analisis)")
    vl_ps = find_by_name("Batas Kec. Pasir Sakti")
    vl_aoi = find_by_name("Batas Area Analisis")
    vl_sungai = find_by_name("Sungai & Muara")
    vl_jalan = find_by_name("Jaringan Jalan")

    # Siapkan layer pesisir fokus extent
    desa_pesisir_ext = None
    if vl_desa_base:
        # Filter ke desa pesisir: Labuhan Ratu, Purworejo, Mulyo Sari
        feats = [f for f in vl_desa_base.getFeatures() if f["adm4_name"] in ["Labuhan Ratu", "Purworejo", "Mulyo Sari"]]
        if feats:
            desa_pesisir_ext = feats[0].geometry().boundingBox()
            for f in feats[1:]:
                desa_pesisir_ext.combineExtentWith(f.geometry().boundingBox())

    if desa_pesisir_ext is None and vl_aoi:
        desa_pesisir_ext = vl_aoi.extent()

    pesisir_rect = QgsRectangle(
        desa_pesisir_ext.xMinimum() - desa_pesisir_ext.width() * 0.1,
        desa_pesisir_ext.yMinimum() - desa_pesisir_ext.height() * 0.05,
        desa_pesisir_ext.xMaximum() + desa_pesisir_ext.width() * 0.15,
        desa_pesisir_ext.yMaximum() + desa_pesisir_ext.height() * 0.05,
    )

    full_aoi_ext = vl_aoi.extent() if vl_aoi else pesisir_rect
    full_rect = QgsRectangle(
        full_aoi_ext.xMinimum() - full_aoi_ext.width() * 0.05,
        full_aoi_ext.yMinimum() - full_aoi_ext.height() * 0.03,
        full_aoi_ext.xMaximum() + full_aoi_ext.width() * 0.05,
        full_aoi_ext.yMaximum() + full_aoi_ext.height() * 0.03,
    )

    # =========================================================================
    # 1. PETA P3: DINAMIKA GARIS PANTAI (DSAS EPR 7 KELAS)
    # =========================================================================
    logger.info("Membangun Peta P3: Dinamika Garis Pantai (EPR 7 Kelas)...")
    transek_path = os.path.join(ROOT_DIR, "data", "processed", "transek_garis_pantai_epr.gpkg")
    vl_transek = QgsVectorLayer(f"{transek_path}|layername=transek_epr", "Transek EPR Garis Pantai (DSAS)", "ogr")

    # Simbologi Categorized 7 Kelas EPR
    epr_classes = [
        ("Abrasi Berat", "#b2182b", "Abrasi Berat (< -5.0 m/thn)"),
        ("Abrasi Sedang", "#ef8a62", "Abrasi Sedang (-5.0 s.d. -1.5 m/thn)"),
        ("Abrasi Ringan", "#fddbc7", "Abrasi Ringan (-1.5 s.d. -0.3 m/thn)"),
        ("Stabil", "#999999", "Stabil (-0.3 s.d. +0.3 m/thn)"),
        ("Akresi Ringan", "#d1e5f0", "Akresi Ringan (+0.3 s.d. +1.5 m/thn)"),
        ("Akresi Sedang", "#67a9cf", "Akresi Sedang (+1.5 s.d. +5.0 m/thn)"),
        ("Akresi Berat", "#2166ac", "Akresi Berat (> +5.0 m/thn)"),
    ]
    categories_p3 = []
    for val, color_hex, lbl in epr_classes:
        sym = QgsLineSymbol.createSimple({"color": color_hex, "width": "0.9"})
        cat = QgsRendererCategory(val, sym, lbl)
        categories_p3.append(cat)
    renderer_p3 = QgsCategorizedSymbolRenderer("kelas_dinamika", categories_p3)
    vl_transek.setRenderer(renderer_p3)
    vl_transek.triggerRepaint()

    # Shorelines & Baseline
    coast_multi_path = os.path.join(ROOT_DIR, "data", "processed", "garis_pantai_multitemporal.gpkg")
    vl_coast26 = QgsVectorLayer(f"{coast_multi_path}|layername=shoreline_2026", "Garis Pantai 2026 (Sentinel-2)", "ogr")
    sym_c26 = QgsLineSymbol.createSimple({"color": "#02818a", "width": "0.6"})
    vl_coast26.setRenderer(QgsSingleSymbolRenderer(sym_c26))

    vl_coast21 = QgsVectorLayer(f"{coast_multi_path}|layername=shoreline_2021", "Garis Pantai 2021 (Baseline Ref)", "ogr")
    sym_c21 = QgsLineSymbol.createSimple({"color": "#74a9cf", "width": "0.4", "line_style": "dash"})
    vl_coast21.setRenderer(QgsSingleSymbolRenderer(sym_c21))

    vl_base = QgsVectorLayer(f"{coast_multi_path}|layername=baseline", "Offshore Baseline DSAS", "ogr")
    sym_b = QgsLineSymbol.createSimple({"color": "#08519c", "width": "0.4", "line_style": "dot"})
    vl_base.setRenderer(QgsSingleSymbolRenderer(sym_b))

    map_layers_p3 = [vl_transek, vl_coast26, vl_coast21, vl_base, vl_sungai, vl_desa_base]
    map_layers_p3 = [lyr for lyr in map_layers_p3 if lyr is not None]

    temuan_p3 = (
        "RINGKASAN TEMUAN DINAMIKA PANTAI (DSAS 2021-2026):\n"
        "1. Total Garis Pantai Terkaji: 10,24 km (102 transek @100m).\n"
        "2. Desa Labuhan Ratu (Selatan): Teridentifikasi AKRESI SEDIMEN\n"
        "   (+3,59 m/thn; 25 transek) dipicu delta muara Way Sekampung.\n"
        "3. Desa Mulyo Sari (Utara): Teridentifikasi ABRASI AKTIF\n"
        "   (-3,23 m/thn; 19 transek) kemunduran garis pantai s.d. 16,15 m.\n"
        "4. Segmen Tengah (58 transek): Status Belum Terverifikasi Lapangan\n"
        "   (-0,50 m/thn; batas desa berjarak 300-600m dari garis pantai OSM)."
    )
    cara_p3 = (
        "METODE & CARA MEMBACA:\n"
        "- EPR (End Point Rate): Laju perubahan garis pantai m/tahun.\n"
        "- Merah/Oranye: Kemunduran pantai (Abrasi) | Biru: Akresi sedimen.\n"
        "- Standar DSAS USGS diadopsi dari studi Angelina et al. (2025).\n"
        "- Catatan: 58 transek tengah berstatus indikatif/belum terverifikasi "
        "menunggu delineasi garis pantai multitemporal terkoreksi pasut."
    )
    meta_p3 = (
        "Sistem Proyeksi: WGS 84 / UTM Zone 48S (EPSG:32748) | Citra Sumber: Sentinel-2 MSI L2A (MNDWI) 2021-2026 | "
        "Metodologi: DSAS EPR & NSM 100m Transect | Penulis: SIG Mangrove Pasir Sakti Project (2026)"
    )

    layout_p3 = add_common_a4_layout(
        proj, "P3_Dinamika_Garis_Pantai_DSAS",
        "PETA DINAMIKA GARIS PANTAI DAN LAJU ABRASI/AKRESI (DSAS EPR)",
        "Pesisir Kecamatan Pasir Sakti, Kabupaten Lampung Timur | Periode Analisis 2021 - 2026",
        map_layers_p3, pesisir_rect, [vl_transek, vl_coast26, vl_coast21, vl_base],
        temuan_p3, cara_p3, meta_p3, cfg
    )
    p3_png = os.path.join(ROOT_DIR, "outputs", "P3_Peta_Dinamika_Garis_Pantai_DSAS.png")
    p3_pdf = os.path.join(ROOT_DIR, "outputs", "P3_Peta_Dinamika_Garis_Pantai_DSAS.pdf")
    export_layout(layout_p3, p3_png, p3_pdf, cfg.get("dpi", 300), logger)

    # =========================================================================
    # 2. PETA P4: PRIORITAS REHABILITASI MANGROVE KTH (GRID DSS AHP)
    # =========================================================================
    logger.info("Membangun Peta P4: Prioritas Lokasi Rehabilitasi KTH (DSS AHP)...")
    prioritas_path = os.path.join(ROOT_DIR, "data", "processed", "prioritas_rehabilitasi_kth.gpkg")
    vl_prioritas = QgsVectorLayer(f"{prioritas_path}|layername=prioritas_grid", "Zonasi Prioritas Rehabilitasi AHP (1 ha)", "ogr")

    ahp_classes = [
        ("Tinggi", "#d7301f", "#7f0000", "Prioritas Tinggi (Skor >= 0.65; 4.444 bibit/ha)"),
        ("Sedang", "#fdcc8a", "#d95f0e", "Prioritas Sedang (0.40 <= Skor < 0.65; 2.222 bibit/ha)"),
        ("Rendah", "#fef0d9", "#bdbdbd", "Prioritas Rendah (Skor < 0.40; Monitoring Alami)"),
    ]
    categories_p4 = []
    for val, fill_hex, border_hex, lbl in ahp_classes:
        sym = QgsFillSymbol.createSimple({
            "color": fill_hex,
            "outline_color": border_hex,
            "outline_width": "0.15",
        })
        cat = QgsRendererCategory(val, sym, lbl)
        categories_p4.append(cat)
    renderer_p4 = QgsCategorizedSymbolRenderer("kelas_prioritas", categories_p4)
    vl_prioritas.setRenderer(renderer_p4)
    vl_prioritas.triggerRepaint()

    # Template Posko KTH (Titik Indikatif)
    kth_pt_path = os.path.join(ROOT_DIR, "data", "processed", "template_digitasi_lapangan.gpkg")
    vl_kth = None
    if os.path.exists(kth_pt_path):
        vl_kth = QgsVectorLayer(f"{kth_pt_path}|layername=titik_posko_kth", "Posko KTH (Indikatif Literatur)", "ogr")
        sym_kth = QgsMarkerSymbol.createSimple({
            "name": "diamond",
            "color": "#ffff00",
            "outline_color": "#000000",
            "outline_width": "0.3",
            "size": "3.5",
        })
        vl_kth.setRenderer(QgsSingleSymbolRenderer(sym_kth))

    map_layers_p4 = [vl_kth, vl_prioritas, vl_sungai, vl_jalan, vl_desa_base]
    map_layers_p4 = [lyr for lyr in map_layers_p4 if lyr is not None]

    temuan_p4 = (
        "HASIL DSS MULTI-CRITERIA EVALUATION (AHP SAATY):\n"
        "1. Rasio Konsistensi: CR = 0,0065 <= 0,10 (Sangat Konsisten/Valid).\n"
        "2. Alokasi Zona Prioritas (964 Grid Sel / 964 ha):\n"
        "   - Prioritas TINGGI: 269 ha (Bibit: 1.195.436 batang).\n"
        "     Lokasi dominan: Pesisir Mulyo Sari (abrasi tinggi & vegetasi kritis).\n"
        "   - Prioritas SEDANG: 676 ha (Bibit: 1.502.072 batang).\n"
        "     Lokasi: Pematang tambak Purworejo & penyangga Labuhan Ratu.\n"
        "   - Prioritas RENDAH: 19 ha (Bibit: 0 batang / monitoring alami).\n"
        "   Total kebutuhan bibit: 2.697.508 batang."
    )
    cara_p4 = (
        "BOBOT KRITERIA AHP (6 Parameter Spasial):\n"
        "- K1 Tajuk (25%) | K2 Abrasi (25%) | K3 Pantai (15%)\n"
        "- K4 Muara (15%) | K5 DEM (10%) | K6 Akses Jalan/KTH (10%)\n"
        "Catatan Kebutuhan Bibit: Kebutuhan bibit merupakan estimasi berbasis "
        "luasan dan asumsi kerapatan tanam (4.444 btg/ha), bukan jumlah bibit "
        "yang telah divalidasi di lapangan. Pada tambak aktif, penanaman "
        "perlu mempertimbangkan sistem silvofishery dan ketersediaan pematang."
    )
    meta_p4 = (
        "Sistem Proyeksi: EPSG:32748 | Metode: Spatial Multi-Criteria Evaluation (SMCE) AHP Saaty (1980) | "
        "Ukuran Grid: 100m x 100m (1 ha/grid) | Validasi: CR=0.0065 | Rujukan: Safe'i et al. (2020) & Kusuma et al. (2022)"
    )

    legend_p4 = [vl_prioritas]
    if vl_kth:
        legend_p4.append(vl_kth)

    layout_p4 = add_common_a4_layout(
        proj, "P4_Prioritas_Rehabilitasi_Mangrove_AHP",
        "PETA PRIORITAS LOKASI REHABILITASI MANGROVE KTH (DSS AHP)",
        "Kawasan Pesisir Kecamatan Pasir Sakti, Kabupaten Lampung Timur | Grid Analisis Spasial 1 Hektar",
        map_layers_p4, pesisir_rect, legend_p4,
        temuan_p4, cara_p4, meta_p4, cfg
    )
    p4_png = os.path.join(ROOT_DIR, "outputs", "P4_Peta_Prioritas_Rehabilitasi_AHP.png")
    p4_pdf = os.path.join(ROOT_DIR, "outputs", "P4_Peta_Prioritas_Rehabilitasi_AHP.pdf")
    export_layout(layout_p4, p4_png, p4_pdf, cfg.get("dpi", 300), logger)

    # =========================================================================
    # 3. PETA TUTUPAN LAHAN: ESA WORLDCOVER 2021 MULTIKELAS
    # =========================================================================
    logger.info("Membangun Peta Tutupan Lahan Multikelas ESA WorldCover 2021...")
    lc_path = os.path.join(ROOT_DIR, "data", "processed", "tutupan_lahan_pasir_sakti.gpkg")
    vl_lc = QgsVectorLayer(f"{lc_path}|layername=tutupan_lahan_pasir_sakti", "Tutupan Lahan ESA 2021", "ogr")

    esa_classes_sym = [
        ("10", "#006400", "Hutan Darat / Pepohonan (2.731,70 ha / 22,38%)"),
        ("20", "#ffbb22", "Semak Belukar (0,64 ha / 0,01%)"),
        ("30", "#ffff4c", "Padang Rumput (834,78 ha / 6,84%)"),
        ("40", "#f096ff", "Lahan Pertanian / Tegalan (3.974,48 ha / 32,56%)"),
        ("50", "#fa0000", "Permukiman & Bangunan (616,34 ha / 5,05%)"),
        ("60", "#b4b4b4", "Lahan Terbuka (18,19 ha / 0,15%)"),
        ("80", "#0064c8", "Perairan & Tambak (2.249,37 ha / 18,43%)"),
        ("90", "#0096a0", "Rawa / Lahan Basah (1.668,75 ha / 13,67%)"),
        ("95", "#00cf75", "Hutan Mangrove (111,82 ha / 0,92%)"),
    ]
    categories_lc = []
    for val, fill_hex, lbl in esa_classes_sym:
        sym = QgsFillSymbol.createSimple({
            "color": fill_hex,
            "outline_color": fill_hex,
            "outline_width": "0.05",
        })
        cat = QgsRendererCategory(val, sym, lbl)
        categories_lc.append(cat)
    renderer_lc = QgsCategorizedSymbolRenderer("kelas_id", categories_lc)
    vl_lc.setRenderer(renderer_lc)
    vl_lc.triggerRepaint()

    map_layers_lc = [vl_lc, vl_sungai, vl_jalan, vl_desa_base]
    map_layers_lc = [lyr for lyr in map_layers_lc if lyr is not None]

    temuan_lc = (
        "NERACA TUTUPAN LAHAN KECAMATAN PASIR SAKTI (12.206,08 HA):\n"
        "1. Lahan Pertanian mendominasi: 3.974,48 ha (32,56%).\n"
        "2. Hutan Darat / Kebun Campuran: 2.731,70 ha (22,38%).\n"
        "3. Badan Air & Tambak Pesisir: 2.249,37 ha (18,43%).\n"
        "4. Rawa / Lahan Basah: 1.668,75 ha (13,67%).\n"
        "5. Permukiman Terkonsentrasi: 616,34 ha (5,05%).\n"
        "6. Hutan Mangrove Alami: 111,82 ha (0,92%). Kanopi padat di Labuhan Ratu (53,9 ha), "
        "Purworejo (30,7 ha), dan Mulyo Sari (27,3 ha)."
    )
    cara_lc = (
        "METODE & SPESIFIKASI DATA:\n"
        "- Sumber: ESA WorldCover 2021 v200 (Resolusi 10 meter).\n"
        "- Vektorisasi Poligon: 11.217 poligon tervalidasi geometri.\n"
        "- Catatan Kelas: Kelas 80 (Permanent Water) mencakup perairan pesisir dan tambak budidaya aktif."
    )
    meta_lc = (
        "Sistem Proyeksi: EPSG:32748 | Dataset: ESA WorldCover 2021 10m v200 (Zanaga et al., 2022) | "
        "Batas Administrasi: BPS / BIG Kemendagri 2024 | Lisensi: CC-BY 4.0 | Penulis: SIG Mangrove Pasir Sakti Project"
    )

    layout_lc = add_common_a4_layout(
        proj, "P_Tutupan_Lahan_Pasir_Sakti",
        "PETA TUTUPAN LAHAN KECAMATAN PASIR SAKTI (ESA WORLDCOVER 2021)",
        "Kabupaten Lampung Timur, Provinsi Lampung | Klasifikasi 9 Kelas Resolusi Spasial 10 Meter",
        map_layers_lc, full_rect, [vl_lc],
        temuan_lc, cara_lc, meta_lc, cfg
    )
    lc_png = os.path.join(ROOT_DIR, "outputs", "P_Tutupan_Lahan_Pasir_Sakti.png")
    lc_pdf = os.path.join(ROOT_DIR, "outputs", "P_Tutupan_Lahan_Pasir_Sakti.pdf")
    export_layout(layout_lc, lc_png, lc_pdf, cfg.get("dpi", 300), logger)

    # Simpan project QGIS master dengan layout baru terdaftar
    proj.write()
    logger.info("Project mangrove_pasir_sakti.qgz berhasil diperbarui dengan seluruh layout cetak P1-P6!")


if __name__ == "__main__":
    main()
