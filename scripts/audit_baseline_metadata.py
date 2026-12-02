"""
Audit Investigasi Mendalam Bagian A: Processing Baseline dan Metadata Radiometrik
Memeriksa seluruh 56 scene Sentinel-2 L2A yang digunakan dalam komposit bulanan Maret-September 2026
dari logs/stac_s2_2026_by_month.json dan docs/katalog_citra.csv.
"""
import os
import json
import pandas as pd

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"

with open(os.path.join(ROOT_DIR, "logs", "stac_s2_2026_by_month.json"), "r", encoding="utf-8") as f:
    stac_data = json.load(f)

df_kat = pd.read_csv(os.path.join(ROOT_DIR, "docs", "katalog_citra.csv"))

months = ["2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"]

scene_records = []

for ym in months:
    scenes_in_month = stac_data.get(ym, [])
    # Cari scene yang terdaftar di katalog_citra.csv untuk bulan ini
    used_ids = set(df_kat[df_kat["bulan_periode"] == ym]["scene_id"])
    
    for feat in scenes_in_month:
        sid = feat.get("id")
        if sid not in used_ids:
            continue
            
        props = feat.get("properties", {})
        dt = props.get("datetime", "")
        pb = props.get("s2:processing_baseline", "N/A")
        cloud = props.get("eo:cloud_cover", None)
        tile = props.get("grid:code", "")
        platform = props.get("platform", "")
        
        assets = feat.get("assets", {})
        red_asset = assets.get("red", {})
        nir_asset = assets.get("nir", {})
        
        red_rb = red_asset.get("raster:bands", [{}])[0]
        nir_rb = nir_asset.get("raster:bands", [{}])[0]
        
        red_scale = red_rb.get("scale", None)
        red_offset = red_rb.get("offset", None)
        red_nodata = red_rb.get("nodata", None)
        
        nir_scale = nir_rb.get("scale", None)
        nir_offset = nir_rb.get("offset", None)
        nir_nodata = nir_rb.get("nodata", None)
        
        scene_records.append({
            "bulan_periode": ym,
            "scene_id": sid,
            "platform": platform,
            "tanggal_akuisisi": dt[:10],
            "waktu_utc": dt[11:19] if len(dt) > 19 else "",
            "tile": tile,
            "processing_baseline": pb,
            "cloud_cover_pct": cloud,
            "red_scale": red_scale,
            "red_offset": red_offset,
            "red_nodata": red_nodata,
            "nir_scale": nir_scale,
            "nir_offset": nir_offset,
            "nir_nodata": nir_nodata
        })

df_scenes = pd.DataFrame(scene_records)
print(f"Total Scene Terekstraksi: {len(df_scenes)}")
print("\nRingkasan Processing Baseline per Bulan:")
print(df_scenes.groupby(["bulan_periode", "processing_baseline"]).size().unstack(fill_value=0))

print("\nNilai Unik Scale & Offset Band 4 (Red):")
print(df_scenes[["red_scale", "red_offset", "red_nodata"]].drop_duplicates())

print("\nNilai Unik Scale & Offset Band 8 (NIR):")
print(df_scenes[["nir_scale", "nir_offset", "nir_nodata"]].drop_duplicates())

print("\nContoh Waktu Akuisisi Citra (UTC & Perkiraan Waktu Indonesia Barat WIB = UTC+7):")
df_scenes["waktu_wib"] = pd.to_datetime(df_scenes["tanggal_akuisisi"] + " " + df_scenes["waktu_utc"]) + pd.Timedelta(hours=7)
print(df_scenes[["bulan_periode", "tanggal_akuisisi", "waktu_utc", "waktu_wib", "platform", "processing_baseline"]].head(10))

df_scenes.to_csv(os.path.join(ROOT_DIR, "docs", "audit_scenes_metadata.csv"), index=False)
print("\nTersimpan: docs/audit_scenes_metadata.csv")
