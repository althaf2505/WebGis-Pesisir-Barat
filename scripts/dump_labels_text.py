import json

with open("logs/layout_full_dump.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for lname, linfo in data.items():
    print("="*80)
    print(f"LAYOUT: {lname}")
    print("="*80)
    for i, lbl in enumerate(linfo['labels']):
        print(f"\n--- LABEL #{i+1} [pos: {lbl['pos']}, size: {lbl['size']}, font_sz: {lbl['font_size']}] ---")
        print(lbl['text'])
