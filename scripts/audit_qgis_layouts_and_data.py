import os
import sys
import json

sys.path.insert(0, os.path.dirname(__file__))
from common import init_qgis, ROOT_DIR
from qgis.core import (
    QgsProject,
    QgsLayoutItemMap,
    QgsLayoutItemLegend,
    QgsLayoutItemScaleBar,
    QgsLayoutItemPicture,
    QgsLayoutItemLabel,
)

def audit_qgis():
    qgs = init_qgis()
    proj = QgsProject.instance()
    qgz_path = os.path.join(ROOT_DIR, "mangrove_pasir_sakti.qgz")
    
    if not proj.read(qgz_path):
        print(f"FAILED to read project: {qgz_path}")
        return

    print("=== PROYEK QGIS MASTER ===")
    print(f"Path: {qgz_path}")
    print(f"CRS Proyek: {proj.crs().authid()} ({proj.crs().description()})")
    print(f"Jumlah Layer: {len(proj.mapLayers())}")

    print("\n--- DAFTAR LAYER ---")
    layer_info = []
    for lid, lyr in proj.mapLayers().items():
        is_valid = lyr.isValid()
        info = {
            "id": lid,
            "name": lyr.name(),
            "type": "raster" if lyr.type() == 1 else "vector" if lyr.type() == 0 else "other",
            "crs": lyr.crs().authid() if is_valid else "INVALID",
            "source": lyr.source(),
            "valid": is_valid,
            "count": lyr.featureCount() if lyr.type() == 0 and is_valid else None
        }
        layer_info.append(info)
        print(f"[{info['type'].upper()}] {info['name']} | CRS: {info['crs']} | Valid: {info['valid']} | Count: {info['count']}")
        print(f"      Source: {info['source']}")

    mgr = proj.layoutManager()
    layouts = mgr.layouts()
    print(f"\n--- DAFTAR LAYOUT ({len(layouts)} layout) ---")
    
    layout_details = []
    for l in layouts:
        lname = l.name()
        page = l.pageCollection().page(0)
        page_size = page.pageSize()
        w_mm = page_size.width()
        h_mm = page_size.height()
        
        # Cek item-item penting
        items = l.items()
        item_types = [type(item).__name__ for item in items]
        
        # Peta
        maps = [item for item in items if isinstance(item, QgsLayoutItemMap)]
        # Legenda
        legends = [item for item in items if isinstance(item, QgsLayoutItemLegend)]
        # Scalebar
        scalebars = [item for item in items if isinstance(item, QgsLayoutItemScaleBar)]
        # North arrow / pictures
        pictures = [item for item in items if isinstance(item, QgsLayoutItemPicture)]
        # Labels
        labels = [item for item in items if isinstance(item, QgsLayoutItemLabel)]
        
        map_info = []
        for m in maps:
            map_info.append({
                "scale": round(m.scale(), 2),
                "crs": m.crs().authid(),
                "extent": [round(m.extent().xMinimum(), 2), round(m.extent().yMinimum(), 2),
                           round(m.extent().xMaximum(), 2), round(m.extent().yMaximum(), 2)]
            })

        label_texts = [lbl.text() for lbl in labels]
        title_cand = [t for t in label_texts if len(t) < 150 and any(w in t.lower() for w in ["peta", "lokasi", "kesehatan", "pantai", "prioritas", "tutupan"])]
        
        ldetail = {
            "name": lname,
            "dimensions_mm": f"{w_mm} x {h_mm}",
            "maps_count": len(maps),
            "maps": map_info,
            "legends_count": len(legends),
            "scalebars_count": len(scalebars),
            "pictures_count": len(pictures),
            "labels_count": len(labels),
            "titles": title_cand,
            "all_labels_sample": label_texts[:5]
        }
        layout_details.append(ldetail)
        print(f"\nLayout: {lname} | Dimensi: {w_mm} x {h_mm} mm")
        print(f"  Maps: {len(maps)}, Legends: {len(legends)}, Scalebars: {len(scalebars)}, Pictures/North: {len(pictures)}, Labels: {len(labels)}")
        for i, mi in enumerate(map_info):
            print(f"  Map #{i+1}: Skala 1:{mi['scale']}, CRS: {mi['crs']}, Extent: {mi['extent']}")
        for t in title_cand:
            print(f"  Title: {t[:80]}")

    # Simpan hasil audit json untuk analisis mendalam
    audit_data = {
        "project_crs": proj.crs().authid(),
        "layers": layer_info,
        "layouts": layout_details
    }
    with open(os.path.join(ROOT_DIR, "logs", "qgis_cartography_audit.json"), "w", encoding="utf-8") as f:
        json.dump(audit_data, f, indent=2, ensure_ascii=False)
    print("\nSaved layout audit to logs/qgis_cartography_audit.json")

if __name__ == "__main__":
    audit_qgis()
