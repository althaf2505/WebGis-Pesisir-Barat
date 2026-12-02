"""
Tahap A bagian 3:
Membangun proyek QGIS (mangrove_pasir_sakti.qgz) dengan data nyata Tahap A
dan mengekspor Peta P1 (Lokasi & Referensi) ke PNG 300 dpi dan PDF di outputs/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, init_qgis, load_config, setup_logger

import geopandas as gpd
import pandas as pd
from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsFillSymbol,
    QgsLayoutExporter,
    QgsLayoutItemLabel,
    QgsLayoutItemLegend,
    QgsLayoutItemMap,
    QgsLayoutItemPage,
    QgsLayoutItemPicture,
    QgsLayoutItemScaleBar,
    QgsLayoutItemShape,
    QgsLayoutMeasurement,
    QgsLayoutPoint,
    QgsLayoutSize,
    QgsLegendStyle,
    QgsLineSymbol,
    QgsMarkerSymbol,
    QgsPalLayerSettings,
    QgsPrintLayout,
    QgsProject,
    QgsRasterLayer,
    QgsRectangle,
    QgsRuleBasedLabeling,
    QgsSimpleFillSymbolLayer,
    QgsSimpleLineSymbolLayer,
    QgsSingleSymbolRenderer,
    QgsTextBufferSettings,
    QgsTextFormat,
    QgsUnitTypes,
    QgsVectorLayer,
    QgsVectorLayerSimpleLabeling,
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont


def set_halo(text_fmt, size_mm=1.0, color="#ffffff"):
    buf = QgsTextBufferSettings()
    buf.setEnabled(True)
    buf.setSize(size_mm)
    buf.setColor(QColor(color))
    text_fmt.setBuffer(buf)


def build_p1_and_qgz():
    ensure_dirs()
    cfg = load_config()
    logger = setup_logger("05_bangun_qgz_dan_p1")

    # Baca ringkasan angka nyata untuk kotak Temuan Utama
    desa_gdf = gpd.read_file(os.path.join("data", "processed", "batas_desa_aoi.gpkg"), layer="desa_aoi")
    kec_gdf = gpd.read_file(os.path.join("data", "processed", "batas_kecamatan_aoi.gpkg"), layer="kecamatan_aoi")
    comp_df = pd.read_csv(os.path.join("data", "processed", "perbandingan_masker_mangrove.csv"))
    row_ps = comp_df[comp_df["wilayah"] == "Kec. Pasir Sakti"].iloc[0]
    n_desa_ps = int(desa_gdf["fokus_pasir_sakti"].sum())
    n_desa_total = len(desa_gdf)
    n_kec = len(kec_gdf)

    # Hitung objek digitasi nyata pada template_digitasi.gpkg
    gpkg_tpl = os.path.join("data", "templates", "template_digitasi.gpkg")
    kth_gdf = gpd.read_file(gpkg_tpl, layer="pembibitan_basecamp_kth")
    n_kth = len(kth_gdf)
    kth_status = f"{n_kth} titik (BELUM TERSEDIA)" if n_kth == 0 else f"{n_kth} titik terverifikasi"

    qgs = init_qgis()
    proj = QgsProject.instance()
    proj.clear()
    crs_32748 = QgsCoordinateReferenceSystem("EPSG:32748")
    proj.setCrs(crs_32748)
    proj.setFilePathStorage(Qgis.FilePathType.Relative)

    root = proj.layerTreeRoot()
    grp_admin = root.addGroup("01_Batas_Administrasi")
    grp_osm = root.addGroup("02_Data_Dasar_OSM")
    grp_env = root.addGroup("03_Mangrove_&_Elevasi")
    grp_tpl = root.addGroup("04_Data_Primer_Digitasi")
    grp_bg = root.addGroup("05_Basemap_&_Inset")

    def add_vec(path, layer_name, display_name, group):
        uri = f"{path}|layername={layer_name}"
        vl = QgsVectorLayer(uri, display_name, "ogr")
        if not vl.isValid():
            raise RuntimeError(f"Layer gagal dimuat: {uri}")
        proj.addMapLayer(vl, False)
        group.addLayer(vl)
        return vl

    # 1. Layer Fokus & Referensi P1
    vl_ps = add_vec(os.path.join("data", "processed", "batas_pasir_sakti.gpkg"), "pasir_sakti", "Batas Kec. Pasir Sakti (Fokus)", grp_admin)
    vl_desa = add_vec(os.path.join("data", "processed", "batas_desa_aoi.gpkg"), "desa_aoi", "Batas Desa (Unit Analisis)", grp_admin)
    vl_kec = add_vec(os.path.join("data", "processed", "batas_kecamatan_aoi.gpkg"), "kecamatan_aoi", "Batas Kecamatan Sekitar", grp_admin)
    vl_mask = add_vec(os.path.join("data", "processed", "masking_luar_pasir_sakti.gpkg"), "masking", "Area Luar Fokus (Diredupkan)", grp_admin)
    vl_aoi = add_vec(os.path.join("data", "processed", "aoi_analisis.gpkg"), "aoi", "Batas Area Analisis (AOI)", grp_admin)

    # 2. OSM
    vl_jalan = add_vec(os.path.join("data", "processed", "osm_jalan.gpkg"), "osm_jalan", "Jaringan Jalan (OSM)", grp_osm)
    vl_sungai = add_vec(os.path.join("data", "processed", "osm_sungai.gpkg"), "osm_sungai", "Sungai & Muara (OSM)", grp_osm)
    vl_pantai = add_vec(os.path.join("data", "processed", "osm_garis_pantai.gpkg"), "osm_garis_pantai", "Garis Pantai (OSM)", grp_osm)

    # 3. Masker Mangrove (ESA & GMW pembanding)
    vl_mg_esa = add_vec(os.path.join("data", "processed", "masker_mangrove.gpkg"), "masker_mangrove", "Mangrove (ESA WorldCover 2021)", grp_env)
    vl_mg_gmw = add_vec(os.path.join("data", "processed", "masker_mangrove_gmw.gpkg"), "masker_mangrove_gmw", "Pembanding Mangrove (GMW v3)", grp_env)

    # 4. Template data primer kosong
    vl_kth = add_vec(gpkg_tpl, "pembibitan_basecamp_kth", "Titik KTH (BELUM TERSEDIA)", grp_tpl)

    # 5. Inset Lampung & Basemap Satelit (diredupkan)
    vl_inset_kab = add_vec(os.path.join("data", "processed", "lampung_kabupaten.gpkg"), "kabupaten", "Kabupaten Provinsi Lampung (Inset)", grp_bg)
    xyz_uri = "type=xyz&url=https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}&zmax=18&zmin=0"
    rl_sat = QgsRasterLayer(xyz_uri, "Citra Satelit Esri (Diredupkan)", "wms")
    if rl_sat.isValid():
        rl_sat.setOpacity(float(cfg["layout"]["alpha_basemap_satelit"]))
        proj.addMapLayer(rl_sat, False)
        grp_bg.addLayer(rl_sat)
    else:
        logger.warning("XYZ Esri layer invalid.")

    # --- Simbologi P1 (Referensi / Nominal ITC 7.1) ---
    # Pasir Sakti: tanpa isi, outline tebal hijau tua
    sym_ps = QgsFillSymbol.createSimple({
        "color": "0,0,0,0",
        "outline_color": "#005a32",
        "outline_width": "1.0",
        "outline_style": "solid",
    })
    vl_ps.setRenderer(QgsSingleSymbolRenderer(sym_ps))

    # Desa: batas tipis abu gelap
    sym_desa = QgsFillSymbol.createSimple({
        "color": "0,0,0,0",
        "outline_color": "#636363",
        "outline_width": "0.28",
        "outline_style": "dash",
    })
    vl_desa.setRenderer(QgsSingleSymbolRenderer(sym_desa))

    # Kecamatan: garis putus sedang
    sym_kec = QgsFillSymbol.createSimple({
        "color": "0,0,0,0",
        "outline_color": "#404040",
        "outline_width": "0.55",
        "outline_style": "dash dot",
    })
    vl_kec.setRenderer(QgsSingleSymbolRenderer(sym_kec))

    # Masking luar Pasir Sakti: putih semi-transparan untuk meredupkan area sekitar
    sym_mask = QgsFillSymbol.createSimple({
        "color": "248,248,248,155",
        "outline_color": "0,0,0,0",
    })
    vl_mask.setRenderer(QgsSingleSymbolRenderer(sym_mask))

    # AOI boundary: garis biru tua putus
    sym_aoi = QgsFillSymbol.createSimple({
        "color": "0,0,0,0",
        "outline_color": "#08519c",
        "outline_width": "0.6",
        "outline_style": "dot",
    })
    vl_aoi.setRenderer(QgsSingleSymbolRenderer(sym_aoi))

    # Jalan: abu-coklat tipis
    sym_jalan = QgsLineSymbol.createSimple({"color": "#b25928", "width": "0.35"})
    vl_jalan.setRenderer(QgsSingleSymbolRenderer(sym_jalan))

    # Sungai: biru muda
    sym_sungai = QgsLineSymbol.createSimple({"color": "#2b8cbe", "width": "0.45"})
    vl_sungai.setRenderer(QgsSingleSymbolRenderer(sym_sungai))

    # Garis pantai: biru gelap tipis
    sym_pantai = QgsLineSymbol.createSimple({"color": "#08519c", "width": "0.35"})
    vl_pantai.setRenderer(QgsSingleSymbolRenderer(sym_pantai))

    # Mangrove ESA: hijau mangrove solid
    sym_mg = QgsFillSymbol.createSimple({
        "color": "#238b45",
        "outline_color": "#00441b",
        "outline_width": "0.15",
    })
    vl_mg_esa.setRenderer(QgsSingleSymbolRenderer(sym_mg))

    # GMW pembanding: nonaktifkan di P1 (tetap ada di project)
    node_gmw = root.findLayer(vl_mg_gmw.id())
    if node_gmw:
        node_gmw.setItemVisibilityChecked(False)

    # KTH kosong: simbol marker segitiga oranye (0 objek saat ini)
    sym_kth = QgsMarkerSymbol.createSimple({"name": "triangle", "color": "#e6550d", "outline_color": "#000000", "size": "3.0"})
    vl_kth.setRenderer(QgsSingleSymbolRenderer(sym_kth))

    # Inset kabupaten Lampung: highlight Lampung Timur
    from qgis.core import QgsRuleBasedRenderer
    sym_kab_other = QgsFillSymbol.createSimple({"color": "#e5e5e5", "outline_color": "#8c8c8c", "outline_width": "0.2"})
    sym_kab_lt = QgsFillSymbol.createSimple({"color": "#bae4b3", "outline_color": "#238b45", "outline_width": "0.35"})
    r_root = QgsRuleBasedRenderer.Rule(None)
    r_lt = QgsRuleBasedRenderer.Rule(sym_kab_lt)
    r_lt.setFilterExpression('"adm2_name" = \'Lampung Timur\'')
    r_ot = QgsRuleBasedRenderer.Rule(sym_kab_other)
    r_ot.setFilterExpression('"adm2_name" != \'Lampung Timur\'')
    r_root.appendChild(r_ot)
    r_root.appendChild(r_lt)
    vl_inset_kab.setRenderer(QgsRuleBasedRenderer(r_root))
    node_kab = root.findLayer(vl_inset_kab.id())
    if node_kab:
        node_kab.setItemVisibilityChecked(False)

    # --- Pelabelan (tanpa tumpang tindih + halo putih) ---
    # 1. Label Desa HANYA untuk 8 desa di Pasir Sakti
    pal_desa = QgsPalLayerSettings()
    pal_desa.fieldName = "adm4_name"
    pal_desa.enabled = True
    fmt_desa = QgsTextFormat()
    f_desa = QFont("Arial", 6)
    f_desa.setPointSizeF(6.3)
    fmt_desa.setFont(f_desa)
    fmt_desa.setSize(6.3)
    fmt_desa.setColor(QColor("#111111"))
    set_halo(fmt_desa, 0.9, "#ffffff")
    pal_desa.setFormat(fmt_desa)
    pal_desa.placement = Qgis.LabelPlacement.AroundPoint
    pal_desa.priority = 8
    root_rule = QgsRuleBasedLabeling.Rule(QgsPalLayerSettings())
    rule_ps_desa = QgsRuleBasedLabeling.Rule(pal_desa)
    rule_ps_desa.setFilterExpression('"fokus_pasir_sakti" = true')
    root_rule.appendChild(rule_ps_desa)
    vl_desa.setLabeling(QgsRuleBasedLabeling(root_rule))
    vl_desa.setLabelsEnabled(True)

    # 2. Label Kecamatan sekitar (bukan Pasir Sakti) huruf miring redup, Pasir Sakti geser ke tepi laut agar tidak menimpa desa
    pal_kec_other = QgsPalLayerSettings()
    pal_kec_other.fieldName = "upper(\"adm3_name\")"
    pal_kec_other.isExpression = True
    pal_kec_other.enabled = True
    fmt_ko = QgsTextFormat()
    f_ko = QFont("Arial", 7)
    f_ko.setItalic(True)
    fmt_ko.setFont(f_ko)
    fmt_ko.setSize(7.2)
    fmt_ko.setColor(QColor("#525252"))
    set_halo(fmt_ko, 1.0, "#ffffff")
    pal_kec_other.setFormat(fmt_ko)
    pal_kec_other.priority = 4

    pal_kec_ps = QgsPalLayerSettings()
    pal_kec_ps.fieldName = "'KEC. ' || upper(\"adm3_name\")"
    pal_kec_ps.isExpression = True
    pal_kec_ps.enabled = True
    pal_kec_ps.xOffset = 18.0
    pal_kec_ps.yOffset = 0.0
    pal_kec_ps.placement = Qgis.LabelPlacement.OverPoint
    fmt_kps = QgsTextFormat()
    f_kps = QFont("Arial", 9, QFont.Bold)
    fmt_kps.setFont(f_kps)
    fmt_kps.setSize(9.5)
    fmt_kps.setColor(QColor("#00441b"))
    set_halo(fmt_kps, 1.3, "#ffffff")
    pal_kec_ps.setFormat(fmt_kps)
    pal_kec_ps.priority = 10

    rk = QgsRuleBasedLabeling.Rule(QgsPalLayerSettings())
    r_other = QgsRuleBasedLabeling.Rule(pal_kec_other)
    r_other.setFilterExpression('"is_fokus" = false')
    r_focus = QgsRuleBasedLabeling.Rule(pal_kec_ps)
    r_focus.setFilterExpression('"is_fokus" = true')
    rk.appendChild(r_other)
    rk.appendChild(r_focus)
    vl_kec.setLabeling(QgsRuleBasedLabeling(rk))
    vl_kec.setLabelsEnabled(True)

    # --- Layout A4 Landscape (297 x 210 mm) ---
    layout_name = "P1_Lokasi_Referensi"
    mgr = proj.layoutManager()
    for ex in mgr.layouts():
        if ex.name() == layout_name:
            mgr.removeLayout(ex)

    layout = QgsPrintLayout(proj)
    layout.initializeDefaults()
    layout.setName(layout_name)
    pc = layout.pageCollection()
    pc.page(0).setPageSize("A4", QgsLayoutItemPage.Orientation.Landscape)
    mgr.addLayout(layout)

    # Helper tambah label teks
    def add_label(text, x, y, w, h, size_pt=9, bold=False, color="#1a1a1a", bg=None, border=False, align_h=Qt.AlignLeft, align_v=Qt.AlignTop):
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

    # Header bar
    add_label(
        "P1. PETA LOKASI DAN REFERENSI WILAYAH KAJIAN MANGROVE",
        8, 5, 281, 8, size_pt=13, bold=True, color="#ffffff", bg="#005a32", align_v=Qt.AlignVCenter
    )
    add_label(
        "Fokus: Kecamatan Pasir Sakti (8 Desa), Kecamatan Berbatasan & Penyangga Pesisir, Kabupaten Lampung Timur",
        8, 13, 281, 6, size_pt=8.5, bold=False, color="#252525", bg="#edf8e9", border=True, align_v=Qt.AlignVCenter
    )

    # Peta Utama (resize dulu sebelum zoomToExtent agar rasio aspek tepat)
    map_item = QgsLayoutItemMap(layout)
    map_item.attemptMove(QgsLayoutPoint(12, 22, QgsUnitTypes.LayoutMillimeters))
    map_item.attemptResize(QgsLayoutSize(188, 165, QgsUnitTypes.LayoutMillimeters))
    map_item.setCrs(crs_32748)
    p1_layers = [vl_ps, vl_desa, vl_kec, vl_aoi, vl_kth, vl_sungai, vl_jalan, vl_pantai, vl_mg_esa, vl_mask]
    if rl_sat.isValid():
        p1_layers.append(rl_sat)
    map_item.setLayers(p1_layers)
    map_item.setKeepLayerSet(True)

    aoi_ext = vl_aoi.extent()
    pad_x = aoi_ext.width() * 0.05
    pad_y = aoi_ext.height() * 0.03
    rect = QgsRectangle(aoi_ext.xMinimum() - pad_x, aoi_ext.yMinimum() - pad_y,
                        aoi_ext.xMaximum() + pad_x, aoi_ext.yMaximum() + pad_y)
    map_item.zoomToExtent(rect)
    map_item.setFrameEnabled(True)
    map_item.setFrameStrokeWidth(QgsLayoutMeasurement(0.35, QgsUnitTypes.LayoutMillimeters))
    map_item.setBackgroundEnabled(True)
    map_item.setBackgroundColor(QColor("#eef5fb"))

    # Grid koordinat geografis bersih di tepi kiri & bawah (sembunyikan kanan & atas)
    grid = map_item.grid()
    grid.setEnabled(True)
    grid.setName("Grid Geografis")
    grid.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
    grid.setIntervalX(0.1)
    grid.setIntervalY(0.1)
    grid.setStyle(1)  # Cross
    grid.setFrameStyle(3)  # LineBorder
    grid.setFrameWidth(1.2)
    grid.setAnnotationEnabled(True)
    grid.setAnnotationPrecision(2)
    grid.setAnnotationPosition(1, 0)  # Left outside
    grid.setAnnotationPosition(1, 2)  # Bottom outside
    grid.setAnnotationDisplay(0, 0)   # ShowAll Left
    grid.setAnnotationDisplay(3, 1)   # HideAll Right
    grid.setAnnotationDisplay(0, 2)   # ShowAll Bottom
    grid.setAnnotationDisplay(3, 3)   # HideAll Top (hindari tabrakan dengan subjudul)
    grid.setAnnotationDirection(1, 0) # Vertical on left
    f_grid = QFont("Arial")
    f_grid.setPointSizeF(6.5)
    grid.setAnnotationFont(f_grid)

    layout.addLayoutItem(map_item)

    # Sidebar kanan (x=204, w=85)
    # 1. Inset Peta Provinsi Lampung
    add_label("INSET: PROVINSI LAMPUNG", 204, 21, 85, 5, size_pt=7.5, bold=True, color="#005a32", bg="#f7f7f7", border=True, align_h=Qt.AlignCenter, align_v=Qt.AlignVCenter)
    inset = QgsLayoutItemMap(layout)
    inset.attemptMove(QgsLayoutPoint(204, 26, QgsUnitTypes.LayoutMillimeters))
    inset.attemptResize(QgsLayoutSize(85, 42, QgsUnitTypes.LayoutMillimeters))
    inset.setCrs(crs_32748)
    inset.setLayers([vl_inset_kab])
    inset.setKeepLayerSet(True)
    inset.setBackgroundEnabled(True)
    inset.setBackgroundColor(QColor("#e8f2fa"))
    kab_ext = vl_inset_kab.extent()
    inset.zoomToExtent(QgsRectangle(kab_ext.xMinimum() - 15000, kab_ext.yMinimum() - 15000,
                                    kab_ext.xMaximum() + 15000, kab_ext.yMaximum() + 15000))
    from qgis.core import QgsLayoutItemMapItem
    ov = inset.overview()
    ov.setEnabled(True)
    ov.setStackingPosition(QgsLayoutItemMapItem.StackAboveMapLabels)
    ov.setLinkedMap(map_item)
    ov_sym = QgsFillSymbol.createSimple({"color": "227,26,28,80", "outline_color": "#e31a1c", "outline_width": "0.65"})
    ov.setFrameSymbol(ov_sym)
    inset.setFrameEnabled(True)
    inset.setFrameStrokeWidth(QgsLayoutMeasurement(0.25, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(inset)

    # 2. Legenda (hanya 8 layer aktif P1, bahasa awam)
    legend = QgsLayoutItemLegend(layout)
    legend.setTitle("LEGENDA (REFERENSI / NOMINAL)")
    legend.setLinkedMap(map_item)
    legend.setAutoUpdateModel(False)
    model = legend.model()
    root_leg = model.rootGroup()
    root_leg.clear()
    for lyr in [vl_ps, vl_desa, vl_kec, vl_aoi, vl_mg_esa, vl_sungai, vl_jalan, vl_kth]:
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
    legend.attemptMove(QgsLayoutPoint(204, 70, QgsUnitTypes.LayoutMillimeters))
    legend.attemptResize(QgsLayoutSize(85, 57, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(legend)

    # 3. Kotak Temuan Utama (3 poin otomatis dari data nyata)
    temuan_txt = (
        "TEMUAN UTAMA\n"
        f"1. Area kajian meliputi {n_kec} kecamatan & {n_desa_total} desa "
        f"(fokus: {n_desa_ps} desa di Kec. Pasir Sakti; batas non-persegi + 3 km laut).\n"
        f"2. Luas mangrove Pasir Sakti: {row_ps['esa_worldcover_2021_ha']:.1f} ha (ESA 2021) "
        f"vs {row_ps['gmw_v3_2020_ha']:.1f} ha (GMW 2020); dipilih ESA 10 m.\n"
        f"3. Titik KTH & digitasi mandiri: {kth_status}; menunggu data primer."
    )
    add_label(temuan_txt, 204, 129, 85, 34, size_pt=7.0, bold=False, color="#1a1a1a", bg="#f7fcf5", border=True)

    # 4. Kotak Cara Membaca Peta
    cara_txt = (
        "CARA MEMBACA PETA\n"
        "• Garis hijau tebal: batas Kec. Pasir Sakti (8 desa berlabel).\n"
        "• Area luar Pasir Sakti diredupkan agar fokus lokasi jelas.\n"
        "• Kotak merah di inset: posisi area kajian di Prov. Lampung."
    )
    add_label(cara_txt, 204, 165, 85, 25, size_pt=7.0, bold=False, color="#1a1a1a", bg="#fffef7", border=True)

    # Footer: Arah Utara + Skala Batang + Metadata wajib
    # Arah utara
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

    # Skala batang
    sb = QgsLayoutItemScaleBar(layout)
    sb.setStyle("Single Box")
    sb.setLinkedMap(map_item)
    sb.setUnits(QgsUnitTypes.DistanceKilometers)
    sb.setUnitLabel("km")
    sb.setNumberOfSegments(4)
    sb.setNumberOfSegmentsLeft(0)
    sb.setUnitsPerSegment(2.5)
    f_sb = QFont("Arial")
    f_sb.setPointSizeF(7.5)
    sb.setFont(f_sb)
    sb.setHeight(2.5)
    sb.attemptMove(QgsLayoutPoint(25, 191, QgsUnitTypes.LayoutMillimeters))
    sb.attemptResize(QgsLayoutSize(65, 12, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(sb)

    # Metadata wajib
    meta_txt = (
        "Satuan: Meter & Hektar (EPSG:32748) | Metode: Referensi / Nominal (ITC 7.1) | Periode Data: 2021–2026\n"
        "Sumber: HDX COD-AB Indonesia (BPS/BIG), OpenStreetMap (Geofabrik), ESA WorldCover 2021, GMW v3 2020, Esri World Imagery"
    )
    add_label(meta_txt, 95, 192, 194, 13, size_pt=6.8, bold=False, color="#333333", bg="#f7f7f7", border=True, align_v=Qt.AlignVCenter)

    # Simpan QGZ
    qgz_path = "mangrove_pasir_sakti.qgz"
    proj.write(qgz_path)
    logger.info("Proyek QGIS tersimpan: %s", qgz_path)

    # Ekspor PNG 300 dpi & PDF
    exporter = QgsLayoutExporter(layout)
    img_settings = QgsLayoutExporter.ImageExportSettings()
    img_settings.dpi = int(cfg["layout"]["dpi"])
    out_png = os.path.join("outputs", "P1_Peta_Lokasi_Referensi.png")
    res_png = exporter.exportToImage(out_png, img_settings)
    logger.info("Ekspor P1 PNG (%s): code=%s", out_png, res_png)

    pdf_settings = QgsLayoutExporter.PdfExportSettings()
    out_pdf = os.path.join("outputs", "P1_Peta_Lokasi_Referensi.pdf")
    res_pdf = exporter.exportToPdf(out_pdf, pdf_settings)
    logger.info("Ekspor P1 PDF (%s): code=%s", out_pdf, res_pdf)

    qgs.exitQgis()


if __name__ == "__main__":
    build_p1_and_qgz()
