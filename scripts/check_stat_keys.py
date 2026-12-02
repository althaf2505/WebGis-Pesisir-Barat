import json

with open("webgis/data/statistik_dashboard.json", "r", encoding="utf-8") as f:
    d = json.load(f)

print("Keys in statistik_dashboard.json:", list(d.keys()))
for k in d.keys():
    if k != "tren_bulanan":
        print(f"\n--- KEY: {k} ---")
        print(json.dumps(d[k], indent=2)[:300])
