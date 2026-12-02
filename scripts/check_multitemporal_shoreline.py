import os
import geopandas as gpd

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
gp_path = os.path.join(ROOT_DIR, "data", "processed", "garis_pantai_multitemporal.gpkg")

if os.path.exists(gp_path):
    print("=== CEK GARIS PANTAI MULTITEMPORAL GPKG ===")
    import pyogrio
    layers = pyogrio.list_layers(gp_path)
    print("Layers:", layers)
    for l in layers:
        gdf = gpd.read_file(gp_path, layer=l[0])
        print(f"Layer '{l[0]}': {len(gdf)} fitur, CRS: {gdf.crs}")
        print("  Bounds:", gdf.total_bounds)
else:
    print("Garis pantai multitemporal tidak ditemukan di:", gp_path)
