import json
import os

with open("logs/layout_full_dump.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for lname, linfo in data.items():
    print("="*60)
    print(f"LAYOUT: {lname}")
    print("="*60)
    print(f"Maps count: {len(linfo['maps'])}")
    for i, m in enumerate(linfo['maps']):
        print(f"  Map {i+1}: Scale 1:{m['scale']:.1f}, CRS {m['crs']}")
    print(f"Legends count: {len(linfo['legends'])}")
    for leg in linfo['legends']:
        print(f"  Legend title: '{leg['title']}', layers: {leg['layers']}")
    print(f"Scalebars: {len(linfo['scalebars'])}")
    for sb in linfo['scalebars']:
        print(f"  Scalebar: {sb['units']}, {sb['num_units_per_segment']} units/seg, {sb['num_segments']} segs")
    print(f"Labels ({len(linfo['labels'])}):")
    for lbl in linfo['labels']:
        txt = lbl['text'].strip()
        first_line = txt.split('\n')[0]
        print(f"  [{lbl['pos'][0]},{lbl['pos'][1]} - {lbl['size'][0]}x{lbl['size'][1]}] (bold={lbl['font_bold']}, sz={lbl['font_size']}):")
        print(f"    -> {first_line[:90]} (total len {len(txt)})")
        if len(txt) > len(first_line):
            # print snippet of remaining text
            remaining = txt[len(first_line)+1:len(first_line)+200].replace('\n', ' | ')
            print(f"       snippet: {remaining[:150]}")
