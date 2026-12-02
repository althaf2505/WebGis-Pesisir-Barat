import json

with open("logs/layout_full_dump.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for target in ["P2_Kesehatan_Mangrove", "P3_Dinamika_Garis_Pantai_DSAS", "P4_Prioritas_Rehabilitasi_Mangrove_AHP"]:
    print("="*60)
    print(f"LAYOUT: {target}")
    print("="*60)
    linfo = data[target]
    for i, lbl in enumerate(linfo["labels"]):
        print(f"\n[Label #{i+1}] (size={lbl['size']}):")
        print(lbl["text"])
