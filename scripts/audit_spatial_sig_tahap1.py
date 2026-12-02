"""
Tahap 1: Audit Validasi Data Spasial (12 GeoJSON vs Master GPKG + Audit Point-in-Polygon KTH).
Read-only: tidak mengubah raster, GPKG, maupun GeoJSON.
"""
import os
import json
import glob
import geopandas as gpd
from shapely.geometry import Point

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
WEBGIS_DATA = os.path.join(ROOT_DIR, "webgis", "data")
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")

print("=== 1. AUDIT 12 GEOJSON DI webgis/data/ ===")
for path in sorted(glob.glob(os.path.join(WEBGIS_DATA, "*.geojson"))):
    fname = os.path.basename(path)
    gdf = gpd.read_file(path)
    n = len(gdf)
    gtypes = sorted(gdf.geometry.geom_type.dropna().unique().tolist())
    n_null = int(gdf.geometry.isna().sum())
    n_empty = int(gdf.geometry.is_empty.sum())
    n_invalid = int((~gdf.geometry.is_valid).sum())
    bounds = gdf.total_bounds  # minx, miny, maxx, maxy
    crs_str = str(gdf.crs)
    attrs = [c for c in gdf.columns if c != "geometry"]
    # Cek area di EPSG:32748
    gdf_m = gdf.to_crs("EPSG:32748")
    tot_ha = round(float(gdf_m.geometry.area.sum()) / 10000.0, 2) if any("Polygon" in t for t in gtypes) else 0.0
    tot_km = round(float(gdf_m.geometry.length.sum()) / 1000.0, 2) if any("LineString" in t for t in gtypes) else 0.0
    print(f"{fname} | feats={n} | crs={crs_str} | types={gtypes} | null={n_null} | empty={n_empty} | invalid={n_invalid} | bbox=[{bounds[0]:.4f},{bounds[1]:.4f},{bounds[2]:.4f},{bounds[3]:.4f}] | area_ha={tot_ha} | len_km={tot_km} | cols={len(attrs)}")

print("\n=== 2. PERBANDINGAN KONSISTENSI GPKG MASTER VS GEOJSON ===")
pairs = [
    ("batas_pasir_sakti.gpkg", "pasir_sakti", "batas_pasir_sakti.geojson"),
    ("batas_desa_aoi.gpkg", "desa_aoi", "batas_desa_pasir_sakti.geojson"),
    ("masker_mangrove.gpkg", "masker_mangrove", "mangrove_esa_2021.geojson"),
    ("transek_garis_pantai_epr.gpkg", "transek_epr", "transek_garis_pantai_epr.geojson"),
    ("prioritas_rehabilitasi_kth.gpkg", "prioritas_grid", "prioritas_rehabilitasi_kth.geojson"),
    ("tutupan_lahan_pasir_sakti.gpkg", "tutupan_lahan_pasir_sakti", "tutupan_lahan_pasir_sakti.geojson"),
]
for gpkg_file, layer_name, gj_file in pairs:
    gp = os.path.join(PROC_DIR, gpkg_file)
    gj = os.path.join(WEBGIS_DATA, gj_file)
    gdf_g = gpd.read_file(gp, layer=layer_name)
    gdf_j = gpd.read_file(gj)
    print(f"{gpkg_file} ({layer_name}) [{len(gdf_g)} feats, {gdf_g.crs}] vs {gj_file} [{len(gdf_j)} feats, {gdf_j.crs}]")

print("\n=== 3. AUDIT KHUSUS POINT-IN-POLYGON TITIK KTH ===")
desa_gj = gpd.read_file(os.path.join(WEBGIS_DATA, "batas_desa_pasir_sakti.geojson"))
aoi_gj = gpd.read_file(os.path.join(WEBGIS_DATA, "batas_kecamatan_aoi.geojson"))
desa_m = desa_gj.to_crs("EPSG:32748")

kth_points = [
    ("KTH Muara Jaya (Indikatif)", -5.5725, 105.8115, "Labuhan Ratu"),
    ("KTH Purworejo Asri (Indikatif)", -5.5840, 105.8142, "Purworejo"),
    ("KTH Pesisir Mulyo (Indikatif)", -5.6020, 105.8170, "Mulyo Sari"),
]

for nama, lat, lon, claimed in kth_points:
    pt = Point(lon, lat)
    pt_m = gpd.GeoSeries([pt], crs="EPSG:4326").to_crs("EPSG:32748").iloc[0]
    inside_desa = desa_gj[desa_gj.contains(pt)]["adm4_name"].tolist()
    inside_kec = aoi_gj[aoi_gj.contains(pt)]["adm3_name"].tolist()
    
    # Jarak ke poligon desa yang diklaim (dalam meter EPSG:32748)
    claimed_row = desa_m[desa_m["adm4_name"] == claimed]
    dist_claimed_m = float(claimed_row.geometry.distance(pt_m).iloc[0]) if len(claimed_row) else -1.0
    
    # Desa terdekat
    desa_m["dist_pt"] = desa_m.geometry.distance(pt_m)
    nearest_row = desa_m.sort_values("dist_pt").iloc[0]
    print(f"{nama} | ({lat}, {lon}) | diklaim={claimed} | dalam_desa_pasir_sakti={inside_desa} | dalam_kec_aoi={inside_kec} | jarak_ke_desa_diklaim={dist_claimed_m:.1f} m | desa_terdekat={nearest_row['adm4_name']} ({nearest_row['dist_pt']:.1f} m)")
