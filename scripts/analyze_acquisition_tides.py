"""
Analisis Waktu Akuisisi Sentinel-2 (Maret-September 2026) dan Hubungannya dengan Pasang Surut di Pasir Sakti
"""
import pandas as pd
import numpy as np

df = pd.read_csv("docs/audit_scenes_metadata.csv")

print("=== DISTRIBUSI WAKTU AKUISISI PER BULAN ===")
summary = df.groupby('bulan_periode').agg(
    n_scene=('scene_id', 'count'),
    jam_min=('waktu_wib', lambda s: min(x.split()[1] for x in s)),
    jam_max=('waktu_wib', lambda s: max(x.split()[1] for x in s)),
    cloud_mean=('cloud_cover_pct', 'mean'),
    platforms=('platform', lambda s: ', '.join(sorted(set(s))))
).reset_index()

print(summary.to_string(index=False))

print("\n=== DETAIL TANGGAL AKUISISI PER BULAN ===")
for bln, group in df.groupby('bulan_periode'):
    print(f"\nBulan {bln} ({len(group)} scene):")
    tgl_list = sorted(set(group['tanggal_akuisisi']))
    for tgl in tgl_list:
        sub = group[group['tanggal_akuisisi'] == tgl]
        wibs = sub['waktu_wib'].tolist()
        platforms = sub['platform'].tolist()
        tiles = sub['tile'].tolist()
        print(f"  - {tgl}: {len(sub)} tile ({', '.join(tiles)}), Platform: {platforms[0]}, Jam: {wibs[0].split()[1]} WIB")
