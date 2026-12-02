"""
Audit Mendalam Metadata COG dan Verifikasi Potensi Double-Offset
"""
import os
import json
from osgeo import gdal

gdal.UseExceptions()

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r") as f:
    stac_data = json.load(f)

# Ambil satu scene sampel dari Juli 2026 (S2C_48MWU_20260727_0_L2A)
feat = None
for s in stac_data["2026-07"]:
    if "20260727" in s["id"] and "48MWU" in s["id"]:
        feat = s
        break
if not feat:
    feat = stac_data["2026-07"][0]

print(f"=== AUDIT METADATA STAC ITEM: {feat['id']} ===")
print("Properties STAC:")
props = feat.get("properties", {})
for k in ["datetime", "platform", "instruments", "constellation", "s2:processing_baseline", "s2:product_uri", "grid:code"]:
    print(f"  {k}: {props.get(k)}")

assets = feat["assets"]
for band_name in ["red", "nir", "scl"]:
    asset = assets.get(band_name, {})
    print(f"\nAset [{band_name}]:")
    print(f"  href: {asset.get('href')}")
    print(f"  type: {asset.get('type')}")
    print(f"  raster:bands: {asset.get('raster:bands')}")
    
    # Buka langsung file COG via GDAL vsicurl
    url = f"/vsicurl/{asset.get('href')}"
    ds = gdal.Open(url)
    band = ds.GetRasterBand(1)
    
    dt = gdal.GetDataTypeName(band.DataType)
    nodata = band.GetNoDataValue()
    scale = band.GetScale()
    offset = band.GetOffset()
    unit = band.GetUnitType()
    meta = ds.GetMetadata()
    band_meta = band.GetMetadata()
    
    print(f"  [GDAL Info]")
    print(f"    Raster Size: {ds.RasterXSize} x {ds.RasterYSize}")
    print(f"    Data Type: {dt}")
    print(f"    NoData Value: {nodata}")
    print(f"    Band.GetScale(): {scale}")
    print(f"    Band.GetOffset(): {offset}")
    print(f"    Band.GetUnitType(): {unit}")
    print(f"    Dataset Metadata keys: {list(meta.keys())[:10]}")
    print(f"    Band Metadata keys: {list(band_meta.keys())[:10]}")
    for k, v in band_meta.items():
        print(f"      {k} = {v}")
