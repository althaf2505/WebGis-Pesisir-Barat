"""
Tahap B bagian 3:
Membangun dan mengekspor Peta P2 (Kesehatan Mangrove), P5 (Koroplet % Mangrove Sehat,
5 kelas Natural Breaks beku), dan P6 (Simbol Proporsional Luas Mangrove Kritis ha)
ke outputs/ (PNG 300 dpi + PDF) serta memperbarui mangrove_pasir_sakti.qgz.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ensure_dirs, init_qgis, load_config, setup_logger

import geopandas as gpd
import pandas as pd
from qgis.core import (
    Qgis,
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
    QgsMarkerSymbol,
    QgsPalLayerSettings,
    QgsPalettedRasterRenderer,
    QgsPrintLayout,
    QgsProject,
    QgsProperty,
    QgsRasterLayer,
    QgsRectangle,
    QgsRendererRange,
    QgsRuleBasedLabeling,
    QgsRuleBasedRenderer,
    QgsSingleSymbolRenderer,
    QgsSymbolLayer,
    QgsTextBufferSettings,
    QgsTextFormat,
    QgsUnitTypes,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont


BULAN_ID = {
    "01": "Januari", "02": "Februari", "03": "Maret", "04": "April",
    "05": "Mei", "06": "Juni", "07": "Juli", "08": "Agustus",
    "09": "September", "10": "Oktober", "11": "November", "12": "Desember",
}


def fmt_bulan(ym):
    y, m = ym.split("-")
    return f"{BULAN_ID.get(m, m)} {y}"


def set_halo(text_fmt, size_mm=1.0, color="#ffffff"):
    buf = QgsTextBufferSettings()
    buf.setEnabled(True)
    buf.setSize(size_mm)
    buf.setColor(QColor(color))
    text_fmt.setBuffer(buf)


def prepare_joined_layers(cfg, latest_ym):
    desa_gdf = gpd.read_file(os.path.join("data", "processed", "batas_desa_aoi.gpkg"), layer="desa_aoi")
    ind_df = pd.read_csv(os.path.join("data", "processed", "indikator_waktu.csv"))
    sub = ind_df[ind_df["periode"] == latest_ym].copy()
    joined = desa_gdf.merge(
        sub[["adm4_pcode", "periode", "luas_masker_mangrove_ha", "cakupan_data_pct",
             "status_cakupan", "ndvi_rata2", "luas_sehat_ha", "luas_waspada_ha",
             "luas_kritis_ha", "pct_mangrove_sehat", "delta_pct_sehat", "peringatan_dini"]],
        on="adm4_pcode", how="left",
    )
    out_poly = os.path.join("data", "processed", "desa_indikator_terbaru.gpkg")
    joined.to_file(out_poly, layer="desa_indikator", driver="GPKG")

    cent = joined.copy()
    cent["geometry"] = cent.geometry.representative_point()
    out_cent = os.path.join("data", "processed", "desa_centroid_terbaru.gpkg")
    cent.to_file(out_cent, layer="desa_centroid", driver="GPKG")
    return joined, ind_df


def add_common_a4_layout(proj, layout_name, title, subtitle, map_layers, extent_rect,
                         legend_layers, temuan_txt, cara_txt, meta_txt, vl_inset_kab, cfg):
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
    grid.setIntervalX(0.1)
    grid.setIntervalY(0.1)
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

    # Sidebar legenda + Temuan + Cara membaca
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

    add_label(temuan_txt, 204, 120, 85, 39, size_pt=6.9, color="#1a1a1a", bg="#f7fcf5", border=True)
    add_label(cara_txt, 204, 160, 85, 30, size_pt=5.8, color="#1a1a1a", bg="#fffef7", border=True)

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
    sb.setUnitsPerSegment(2.5)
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
    logger = setup_logger("09_peta_b_p2_p5_p6")

    latest_ym = cfg["periode"]["akhir"]
    latest_label = fmt_bulan(latest_ym)
    joined, ind_df = prepare_joined_layers(cfg, latest_ym)

    # Ringkasan temuan dari data nyata bulan terbaru
    ps_sub = joined[joined["fokus_pasir_sakti"] == True]
    ps_mg = ps_sub[ps_sub["luas_masker_mangrove_ha"] > 0]
    tot_sehat = float(ps_mg["luas_sehat_ha"].sum())
    tot_wasp = float(ps_mg["luas_waspada_ha"].sum())
    tot_krit = float(ps_mg["luas_kritis_ha"].sum())
    tot_obs = tot_sehat + tot_wasp + tot_krit
    pct_ps_sehat = (tot_sehat / tot_obs * 100.0) if tot_obs > 0 else 0.0
    cov_ps = float(ps_mg["cakupan_data_pct"].mean()) if len(ps_mg) else 0.0
    worst_ps = ps_mg.sort_values("luas_kritis_ha", ascending=False).iloc[0] if len(ps_mg) else None
    n_warn = int((ind_df[ind_df["periode"] == latest_ym]["peringatan_dini"] == "Ya").sum())

    qgs = init_qgis()
    proj = QgsProject.instance()
    proj.read("mangrove_pasir_sakti.qgz")
    root = proj.layerTreeRoot()
    grp_b = root.findGroup("06_Analisis_Bulanan_Tahap_B")
    if grp_b is None:
        grp_b = root.addGroup("06_Analisis_Bulanan_Tahap_B")

    # Ambil layer referensi yang sudah ada di project
    def find_by_name(substr):
        for lyr in proj.mapLayers().values():
            if substr in lyr.name():
                return lyr
        return None

    vl_ps = find_by_name("Batas Kec. Pasir Sakti")
    vl_desa_base = find_by_name("Batas Desa (Unit Analisis)")
    vl_mask = find_by_name("Area Luar Fokus")
    vl_aoi = find_by_name("Batas Area Analisis")
    vl_sungai = find_by_name("Sungai & Muara")
    rl_sat = find_by_name("Citra Satelit Esri")
    vl_inset_kab = find_by_name("Kabupaten Provinsi Lampung")

    aoi_ext = vl_aoi.extent()
    rect = QgsRectangle(
        aoi_ext.xMinimum() - aoi_ext.width() * 0.05,
        aoi_ext.yMinimum() - aoi_ext.height() * 0.03,
        aoi_ext.xMaximum() + aoi_ext.width() * 0.05,
        aoi_ext.yMaximum() + aoi_ext.height() * 0.03,
    )

    # ====== PETA P2: Kesehatan Mangrove Bulan Terbaru (Nominal, Categorized) ======
    rl_kes = QgsRasterLayer(
        os.path.join("data", "processed", f"s2_kesehatan_{latest_ym}.tif"),
        f"Kesehatan Mangrove {latest_label} (BELUM DIKALIBRASI)",
    )
    proj.addMapLayer(rl_kes, False)
    grp_b.addLayer(rl_kes)
    classes_pal = [
        QgsPalettedRasterRenderer.Class(1, QColor("#d73027"), "Kritis (NDVI rendah / turun tajam)"),
        QgsPalettedRasterRenderer.Class(2, QColor("#fc8d59"), "Waspada (kerapatan sedang)"),
        QgsPalettedRasterRenderer.Class(3, QColor("#1a9850"), "Sehat (kanopi rapat)"),
    ]
    rl_kes.setRenderer(QgsPalettedRasterRenderer(rl_kes.dataProvider(), 1, classes_pal))

    p2_layers = [vl_ps, vl_desa_base, vl_sungai, rl_kes, vl_mask]
    if rl_sat and rl_sat.isValid():
        p2_layers.append(rl_sat)
    p2_temuan = (
        "TEMUAN UTAMA (BELUM DIVALIDASI)\n"
        f"1. Di Kec. Pasir Sakti ({latest_label}): Sehat {tot_sehat:.1f} ha "
        f"({pct_ps_sehat:.1f}%), Waspada {tot_wasp:.1f} ha, Kritis {tot_krit:.1f} ha.\n"
        f"2. Rata-rata cakupan piksel bebas awan Pasir Sakti: {cov_ps:.1f}%.\n"
        "3. Status: AMBANG BELUM DIKALIBRASI (menunggu titik validasi lapangan)."
    )
    p2_cara = (
        "CARA MEMBACA PETA & CATATAN METODOLOGI:\n"
        "• Hijau = Sehat, Jingga = Waspada, Merah = Kritis (masker ESA 2021).\n"
        "• Klasifikasi ini merupakan proksi kerapatan tajuk spektral (canopy "
        "density proxy), bukan diagnosis patologis kematian biologis pohon "
        "mangrove. Nilai indeks dapat dipengaruhi oleh kondisi pengamatan "
        "dan variasi pasang surut."
    )
    p2_meta = (
        f"Satuan: Kelas Nominal (piksel 10 m) | Metode: Categorized Nominal (ITC 7.1) | Periode: {latest_label}\n"
        "Status: BELUM DIVALIDASI / BELUM DIKALIBRASI | Sumber: Sentinel-2 L2A (Earth Search), ESA WorldCover 2021, HDX COD-AB"
    )
    lay_p2 = add_common_a4_layout(
        proj, "P2_Kesehatan_Mangrove",
        f"P2. PETA KESEHATAN MANGROVE BULAN {latest_label.upper()} (BELUM DIVALIDASI)",
        f"Klasifikasi Nominal Berbasis Sentinel-2 L2A & Tren Bulanan (AMBANG BELUM DIKALIBRASI) — Fokus Kec. Pasir Sakti",
        p2_layers, rect, [vl_ps, rl_kes, vl_sungai, vl_desa_base],
        p2_temuan, p2_cara, p2_meta, vl_inset_kab, cfg,
    )
    export_layout(
        lay_p2,
        os.path.join("outputs", "P2_Peta_Kesehatan_Mangrove.png"),
        os.path.join("outputs", "P2_Peta_Kesehatan_Mangrove.pdf"),
        cfg["layout"]["dpi"], logger,
    )

    # ====== PETA P5: % Mangrove Sehat per Desa (Rasio Relatif, Koroplet 5 kelas Natural Breaks beku) ======
    vl_p5 = QgsVectorLayer(
        os.path.join("data", "processed", "desa_indikator_terbaru.gpkg") + "|layername=desa_indikator",
        f"Persentase Mangrove Sehat {latest_label} (%)",
        "ogr",
    )
    proj.addMapLayer(vl_p5, False)
    grp_b.addLayer(vl_p5)

    breaks = cfg["simbologi"]["p5_natural_breaks_5kelas"]
    colors_p5 = cfg["simbologi"]["p5_warna_sequential"]
    root_r5 = QgsRuleBasedRenderer.Rule(None)
    # Desa tanpa mangrove
    sym_nomg = QgsFillSymbol.createSimple({"color": "#eeeeee", "outline_color": "#969696", "outline_width": "0.2"})
    r_nomg = QgsRuleBasedRenderer.Rule(sym_nomg, label="Tidak Ada Mangrove (0 ha)")
    r_nomg.setFilterExpression('"luas_masker_mangrove_ha" = 0 OR "pct_mangrove_sehat" IS NULL')
    root_r5.appendChild(r_nomg)

    for i in range(5):
        lo, hi = breaks[i], breaks[i + 1]
        sym_c = QgsFillSymbol.createSimple({"color": colors_p5[i], "outline_color": "#525252", "outline_width": "0.25"})
        lbl_c = f"{lo:.1f}% – {hi:.1f}%"
        r_c = QgsRuleBasedRenderer.Rule(sym_c, label=lbl_c)
        if i == 0:
            r_c.setFilterExpression(f'"luas_masker_mangrove_ha" > 0 AND "pct_mangrove_sehat" >= {lo} AND "pct_mangrove_sehat" <= {hi}')
        else:
            r_c.setFilterExpression(f'"luas_masker_mangrove_ha" > 0 AND "pct_mangrove_sehat" > {lo} AND "pct_mangrove_sehat" <= {hi}')
        root_r5.appendChild(r_c)
    vl_p5.setRenderer(QgsRuleBasedRenderer(root_r5))

    # Label desa fokus Pasir Sakti di P5
    pal5 = QgsPalLayerSettings()
    pal5.fieldName = "adm4_name || '\n' || coalesce(round(\"pct_mangrove_sehat\", 1) || '%', '-')"
    pal5.isExpression = True
    pal5.enabled = True
    fmt5 = QgsTextFormat()
    f5 = QFont("Arial", 6)
    f5.setPointSizeF(6.2)
    fmt5.setFont(f5)
    fmt5.setSize(6.2)
    fmt5.setColor(QColor("#111111"))
    set_halo(fmt5, 0.9, "#ffffff")
    pal5.setFormat(fmt5)
    rr5 = QgsRuleBasedLabeling.Rule(QgsPalLayerSettings())
    r5_ps = QgsRuleBasedLabeling.Rule(pal5)
    r5_ps.setFilterExpression('"fokus_pasir_sakti" = true AND "luas_masker_mangrove_ha" > 0')
    rr5.appendChild(r5_ps)
    vl_p5.setLabeling(QgsRuleBasedLabeling(rr5))
    vl_p5.setLabelsEnabled(True)

    p5_layers = [vl_ps, vl_p5, vl_mask]
    if rl_sat and rl_sat.isValid():
        p5_layers.append(rl_sat)
    best_ps = ps_mg.sort_values("pct_mangrove_sehat", ascending=False).iloc[0] if len(ps_mg) else None
    p5_temuan = (
        "TEMUAN UTAMA (RASIO RELATIF)\n"
        f"1. Persentase mangrove sehat Pasir Sakti ({latest_label}): {pct_ps_sehat:.1f}%.\n"
        + (f"2. Desa bermangrove tertinggi: {best_ps['adm4_name']} ({best_ps['pct_mangrove_sehat']:.1f}%).\n" if best_ps is not None else "2. -\n")
        + f"3. Peringatan dini bulan ini: {n_warn} desa mengalami penurunan > {cfg['kesehatan']['peringatan_dini_turun_pct']}%."
    )
    p5_cara = (
        "CARA MEMBACA PETA\n"
        "• Warna hijau makin tua menunjukkan persentase mangrove sehat makin tinggi.\n"
        "• Kelas memakai Natural Breaks 5 kelas yang dibekukan dari seluruh bulan.\n"
        "• Abu-abu = desa tanpa tutupan mangrove pada masker ESA 2021."
    )
    p5_meta = (
        f"Satuan: Persen (%) | Metode: Koroplet Natural Breaks 5 Kelas Beku (ITC 7.1) | Periode: {latest_label}\n"
        "Status: BELUM DIVALIDASI | Sumber: Sentinel-2 L2A (Earth Search), ESA WorldCover 2021, HDX COD-AB"
    )
    lay_p5 = add_common_a4_layout(
        proj, "P5_Persentase_Mangrove_Sehat",
        f"P5. PETA PERSENTASE MANGROVE SEHAT PER DESA ({latest_label.upper()})",
        "Rasio Relatif — Koroplet Graduated Sequential 5 Kelas Natural Breaks (Dibekukan Seluruh Bulan)",
        p5_layers, rect, [vl_ps, vl_p5],
        p5_temuan, p5_cara, p5_meta, vl_inset_kab, cfg,
    )
    export_layout(
        lay_p5,
        os.path.join("outputs", "P5_Peta_Persentase_Mangrove_Sehat.png"),
        os.path.join("outputs", "P5_Peta_Persentase_Mangrove_Sehat.pdf"),
        cfg["layout"]["dpi"], logger,
    )

    # ====== PETA P6: Luas Mangrove Kritis per Desa (ha) — Rasio Absolut, Simbol Proporsional ======
    vl_p6 = QgsVectorLayer(
        os.path.join("data", "processed", "desa_centroid_terbaru.gpkg") + "|layername=desa_centroid",
        f"Luas Mangrove Kritis {latest_label} (ha)",
        "ogr",
    )
    proj.addMapLayer(vl_p6, False)
    grp_b.addLayer(vl_p6)

    sym_p6 = QgsMarkerSymbol.createSimple({
        "name": "circle",
        "color": "217,95,14,195",
        "outline_color": "#7f2704",
        "outline_width": "0.35",
        "size": "4.0",
    })
    # Ukuran proporsional berbasis akar luas_kritis_ha (area lingkaran sebanding luas)
    sym_p6.symbolLayer(0).setDataDefinedProperty(
        QgsSymbolLayer.PropertySize,
        QgsProperty.fromExpression('if("luas_kritis_ha" > 0, 2.2 + 2.8 * sqrt("luas_kritis_ha"), 0)'),
    )
    vl_p6.setRenderer(QgsSingleSymbolRenderer(sym_p6))

    pal6 = QgsPalLayerSettings()
    pal6.fieldName = "adm4_name || ' (' || round(\"luas_kritis_ha\", 1) || ' ha)'"
    pal6.isExpression = True
    pal6.enabled = True
    fmt6 = QgsTextFormat()
    f6 = QFont("Arial", 6)
    f6.setPointSizeF(6.2)
    fmt6.setFont(f6)
    fmt6.setSize(6.2)
    fmt6.setColor(QColor("#111111"))
    set_halo(fmt6, 0.9, "#ffffff")
    pal6.setFormat(fmt6)
    pal6.placement = Qgis.LabelPlacement.AroundPoint
    rr6 = QgsRuleBasedLabeling.Rule(QgsPalLayerSettings())
    r6_ps = QgsRuleBasedLabeling.Rule(pal6)
    r6_ps.setFilterExpression('"luas_kritis_ha" > 0.5')
    rr6.appendChild(r6_ps)
    vl_p6.setLabeling(QgsRuleBasedLabeling(rr6))
    vl_p6.setLabelsEnabled(True)

    p6_layers = [vl_p6, vl_ps, vl_desa_base, vl_sungai, vl_mask]
    if rl_sat and rl_sat.isValid():
        p6_layers.append(rl_sat)
    tot_krit_aoi = float(joined["luas_kritis_ha"].sum())
    p6_temuan = (
        "TEMUAN UTAMA (RASIO ABSOLUT)\n"
        f"1. Total luas mangrove kritis di Kec. Pasir Sakti ({latest_label}): {tot_krit:.1f} ha "
        f"(seluruh AOI: {tot_krit_aoi:.1f} ha).\n"
        + (f"2. Desa dengan luas kritis terbesar di Pasir Sakti: {worst_ps['adm4_name']} ({worst_ps['luas_kritis_ha']:.1f} ha).\n" if worst_ps is not None else "2. -\n")
        + "3. Status: BELUM DIVALIDASI (menunggu verifikasi lapangan)."
    )
    p6_cara = (
        "CARA MEMBACA PETA\n"
        "• Ukuran lingkaran sebanding dengan luas absolut mangrove kritis (ha) tiap desa.\n"
        "• Desa dengan lingkaran terbesar memerlukan prioritas rehabilitasi fisik.\n"
        "• Data absolut ini melengkapi rasio persentase pada Peta P5."
    )
    p6_meta = (
        f"Satuan: Hektar (ha) | Metode: Simbol Proporsional di Centroid (ITC 7.1) | Periode: {latest_label}\n"
        "Status: BELUM DIVALIDASI | Sumber: Sentinel-2 L2A (Earth Search), ESA WorldCover 2021, HDX COD-AB"
    )
    lay_p6 = add_common_a4_layout(
        proj, "P6_Luas_Mangrove_Kritis",
        f"P6. PETA LUAS MANGROVE KRITIS PER DESA — {latest_label.upper()} (HA)",
        "Rasio Absolut — Simbol Proporsional di Centroid Desa (Semakin Besar Lingkaran = Semakin Luas Kritis)",
        p6_layers, rect, [vl_ps, vl_p6, vl_desa_base, vl_sungai],
        p6_temuan, p6_cara, p6_meta, vl_inset_kab, cfg,
    )
    export_layout(
        lay_p6,
        os.path.join("outputs", "P6_Peta_Luas_Mangrove_Kritis_Ha.png"),
        os.path.join("outputs", "P6_Peta_Luas_Mangrove_Kritis_Ha.pdf"),
        cfg["layout"]["dpi"], logger,
    )

    proj.write("mangrove_pasir_sakti.qgz")
    qgs.exitQgis()
    logger.info("Tahap B Peta P2, P5, P6 selesai.")


if __name__ == "__main__":
    main()
