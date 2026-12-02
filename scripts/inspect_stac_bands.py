"""
Inspeksi scale, offset, dan band assets dari logs/stac_s2_2026_by_month.json
"""
import json

with open("logs/stac_s2_2026_by_month.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for ym in ["2026-03", "2026-07", "2026-09"]:
    feats = data[ym]
    f0 = feats[0]
    assets = f0.get("assets", {})
    red_a = assets.get("red", {})
    nir_a = assets.get("nir", {})
    print(f"\n=== Bulan {ym}: Scene {f0.get('id')} ===")
    print(f"Red href: {red_a.get('href')}")
    print(f"Red raster:bands: {red_a.get('raster:bands')}")
    print(f"NIR raster:bands: {nir_a.get('raster:bands')}")
    print(f"Properties: {f0.get('properties', {}).get('s2:processing_baseline')}")
