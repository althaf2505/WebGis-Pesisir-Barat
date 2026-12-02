import os
import sys
import json

sys.path.insert(0, os.path.dirname(__file__))
from common import init_qgis, ROOT_DIR
from qgis.core import (
    QgsProject,
    QgsLayoutItemLabel,
    QgsLayoutItemLegend,
    QgsLayoutItemMap,
    QgsLayoutItemScaleBar,
    QgsLayoutItemPicture,
)

def dump_layout_details():
    qgs = init_qgis()
    proj = QgsProject.instance()
    qgz_path = os.path.join(ROOT_DIR, "mangrove_pasir_sakti.qgz")
    proj.read(qgz_path)

    mgr = proj.layoutManager()
    all_details = {}

    for l in mgr.layouts():
        lname = l.name()
        items = l.items()
        
        labels = [i for i in items if isinstance(i, QgsLayoutItemLabel)]
        legends = [i for i in items if isinstance(i, QgsLayoutItemLegend)]
        maps = [i for i in items if isinstance(i, QgsLayoutItemMap)]
        scalebars = [i for i in items if isinstance(i, QgsLayoutItemScaleBar)]
        pictures = [i for i in items if isinstance(i, QgsLayoutItemPicture)]
        
        lbl_data = []
        for lbl in labels:
            lbl_data.append({
                "text": lbl.text(),
                "pos": [round(lbl.pos().x(), 1), round(lbl.pos().y(), 1)],
                "size": [round(lbl.sizeWithUnits().width(), 1), round(lbl.sizeWithUnits().height(), 1)],
                "font_size": lbl.font().pointSizeF(),
                "font_bold": lbl.font().bold()
            })
            
        leg_data = []
        for leg in legends:
            leg_data.append({
                "title": leg.title(),
                "layers": [node.name() for node in leg.model().rootGroup().children() if hasattr(node, "name")]
            })
            
        map_data = []
        for m in maps:
            map_data.append({
                "scale": m.scale(),
                "crs": m.crs().authid(),
                "extent": [m.extent().xMinimum(), m.extent().yMinimum(), m.extent().xMaximum(), m.extent().yMaximum()]
            })

        sb_data = []
        for sb in scalebars:
            sb_data.append({
                "units": sb.unitLabel(),
                "num_units_per_segment": sb.unitsPerSegment(),
                "num_segments": sb.numberOfSegments()
            })

        all_details[lname] = {
            "labels": lbl_data,
            "legends": leg_data,
            "maps": map_data,
            "scalebars": sb_data,
            "pictures_count": len(pictures)
        }

    with open(os.path.join(ROOT_DIR, "logs", "layout_full_dump.json"), "w", encoding="utf-8") as f:
        json.dump(all_details, f, indent=2, ensure_ascii=False)
    print("Full layout details written to logs/layout_full_dump.json")

if __name__ == "__main__":
    dump_layout_details()
