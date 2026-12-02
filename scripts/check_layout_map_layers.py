import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import init_qgis, ROOT_DIR
from qgis.core import QgsProject, QgsLayoutItemMap

def check_map_layers():
    qgs = init_qgis()
    proj = QgsProject.instance()
    qgz_path = os.path.join(ROOT_DIR, "mangrove_pasir_sakti.qgz")
    proj.read(qgz_path)

    mgr = proj.layoutManager()
    print("=== LAYER YANG DITAMPILKAN DI SETIAP LAYOUT MAP ITEM ===")
    for l in mgr.layouts():
        lname = l.name()
        print(f"\nLayout: {lname}")
        maps = [i for i in l.items() if isinstance(i, QgsLayoutItemMap)]
        for idx, m in enumerate(maps):
            layers_mode = m.layers()
            keep_layers = m.keepLayerSet()
            if keep_layers and layers_mode:
                lyr_names = [lyr.name() for lyr in layers_mode]
                print(f"  Map #{idx+1} (Locked Layers, count={len(lyr_names)}): {lyr_names}")
            else:
                print(f"  Map #{idx+1} (Follows project canvas visible layers)")

if __name__ == "__main__":
    check_map_layers()
