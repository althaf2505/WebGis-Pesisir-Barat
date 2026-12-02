import zipfile
import xml.etree.ElementTree as ET

with zipfile.ZipFile("mangrove_pasir_sakti.qgz", "r") as z:
    qgs_name = [n for n in z.namelist() if n.endswith(".qgs")][0]
    root = ET.fromstring(z.read(qgs_name))

print("=== STRUKTUR LAYER TREE QGIS SAAT INI ===")
tree = root.find(".//layer-tree-group")
def print_tree(node, depth=0):
    indent = "  " * depth
    if node.tag == "layer-tree-group":
        gname = node.get("name")
        print(f"{indent}[Grup] {gname}")
        for c in node:
            print_tree(c, depth + 1)
    elif node.tag == "layer-tree-layer":
        lname = node.get("name")
        lid = node.get("id")
        print(f"{indent}* [Layer] {lname}")

if tree is not None:
    print_tree(tree)

print("\n=== DAFTAR MAP LAYER (TOTAL: %d) ===" % len(root.findall(".//maplayer")))
for lyr in root.findall(".//maplayer"):
    lname = lyr.findtext("layername")
    ltype = lyr.get("type")
    srs = lyr.findtext(".//srs/spatialrefsys/authid")
    ds = lyr.findtext("datasource")
    print(f"- {lname:<45s} | Type: {ltype:<7s} | CRS: {srs} | Source: {ds[:60] if ds else 'None'}")
