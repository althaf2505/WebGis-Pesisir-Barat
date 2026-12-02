"""
Skrip optimasi tutupan lahan GeoJSON untuk performa Leaflet WebGIS:
Dissolve 11.217 poligon menjadi 9 kelas MultiPolygon ESA.
Menghasilkan tutupan_lahan_pasir_sakti_dissolved.geojson yang ultra-ringan (~300-600 KB)
dan memuat instan di browser.
"""
import os
import sys
import geopandas as gpd

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT_DIR

def main():
    in_gpkg = os.path.join(ROOT_DIR, "data", "processed", "tutupan_lahan_pasir_sakti.gpkg")
    out_geojson = os.path.join(ROOT_DIR, "webgis", "data", "tutupan_lahan_pasir_sakti_fast.geojson")
    
    print("Membaca tutupan lahan GPKG...")
    gdf = gpd.read_file(in_gpkg, layer="tutupan_lahan_pasir_sakti")
    
    # Dissolve berdasarkan kelas
    print("Melakukan dissolve 9 kelas ESA...")
    dissolved = gdf.dissolve(by=["kelas_val", "nama_id", "kategori", "warna_hex"], aggfunc={"luas_ha": "sum"}).reset_index()
    dissolved["luas_ha"] = dissolved["luas_ha"].round(2)
    
    # Simplifikasi geometri sedikit (0.5 meter toleransi ~ 0.000005 derajat)
    dissolved["geometry"] = dissolved.geometry.simplify(tolerance=2.0, preserve_topology=True)
    
    # Transformasi ke 4326
    dissolved_4326 = dissolved.to_crs("EPSG:4326")
    
    print(f"Menyimpan ke {out_geojson}...")
    dissolved_4326.to_file(out_geojson, driver="GeoJSON")
    print(f"Selesai! Ukuran file: {os.path.getsize(out_geojson) / 1024:.1f} KB")

if __name__ == "__main__":
    main()
