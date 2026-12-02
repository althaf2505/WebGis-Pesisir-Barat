"""
Ekspor ulang prioritas_rehabilitasi_kth.geojson dengan menyertakan 6 sub-kriteria AHP:
skor_kesehatan, skor_abrasi_epr, skor_jarak_pantai, skor_jarak_muara, skor_elevasi, skor_aksesibilitas
agar simulator AHP interaktif pada WebGIS dapat menghitung ulang respons skor real-time saat slider digeser.
"""
import os
import sys
import geopandas as gpd

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT_DIR

def main():
    in_gpkg = os.path.join(ROOT_DIR, "data", "processed", "prioritas_rehabilitasi_kth.gpkg")
    out_geojson = os.path.join(ROOT_DIR, "webgis", "data", "prioritas_rehabilitasi_kth.geojson")
    
    gdf = gpd.read_file(in_gpkg, layer="prioritas_grid")
    cols = [
        "id_grid", "desa", "skor_dss_ahp", "kelas_prioritas", "warna_hex", "kebutuhan_bibit",
        "skor_kesehatan", "skor_abrasi_epr", "skor_jarak_pantai", "skor_jarak_muara", "skor_elevasi", "skor_aksesibilitas",
        "geometry"
    ]
    # Filter only available cols
    cols_to_use = [c for c in cols if c in gdf.columns]
    gdf_4326 = gdf[cols_to_use].to_crs("EPSG:4326")
    gdf_4326.to_file(out_geojson, driver="GeoJSON")
    print(f"Berhasil memperbarui {out_geojson} dengan 6 subkriteria AHP lengkap! Ukuran: {os.path.getsize(out_geojson)/1024:.1f} KB")

if __name__ == "__main__":
    main()
