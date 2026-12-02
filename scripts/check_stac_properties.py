"""
Inspeksi STAC properties untuk audit metadata atmosfer
"""
import json

with open("logs/stac_s2_2026_by_month.json", "r") as f:
    stac_data = json.load(f)

print("Ketersediaan properties pada scene Sentinel-2:")
sample_scene = stac_data["2026-09"][0]
print("Keys in properties:")
for k, v in sample_scene.get("properties", {}).items():
    print(f"  {k}: {v}")

print("\nAssets keys:")
for k in sample_scene.get("assets", {}).keys():
    print(f"  {k}")
