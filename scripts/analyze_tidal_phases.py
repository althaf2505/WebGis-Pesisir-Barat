"""
Analisis Fase Bulan dan Siklus Pasang Surut pada Tanggal Citra Sentinel-2 (Maret - September 2026)
"""
import datetime
import math
import pandas as pd

def moon_phase(date):
    """
    Menghitung fase bulan kasar (0: Baru, 0.25: Kuartal Awal, 0.5: Purnama, 0.75: Kuartal Akhir)
    """
    # Referensi Bulan Baru yang diketahui: 2000-01-06 18:14 UTC
    diff = date - datetime.datetime(2000, 1, 6, 18, 14)
    days = diff.total_seconds() / 86400.0
    lunations = days / 29.53058867
    phase = lunations - math.floor(lunations)
    return phase

def phase_name(phase):
    if phase < 0.05 or phase > 0.95:
        return "Bulan Baru (Spring Tide - Pasang Tinggi)"
    elif 0.20 <= phase <= 0.30:
        return "Kuartal Pertama (Neap Tide - Pasang Perbani)"
    elif 0.45 <= phase <= 0.55:
        return "Bulan Purnama (Spring Tide - Pasang Tinggi)"
    elif 0.70 <= phase <= 0.80:
        return "Kuartal Akhir (Neap Tide - Pasang Perbani)"
    elif phase < 0.25:
        return "Bulan Sabit Awal (Menuju Perbani)"
    elif phase < 0.50:
        return "Bulan Cembung Awal (Menuju Purnama)"
    elif phase < 0.75:
        return "Bulan Cembung Akhir (Menuju Perbani)"
    else:
        return "Bulan Sabit Akhir (Menuju Bulan Baru)"

df = pd.read_csv("docs/audit_scenes_metadata.csv")
unique_dates = df[['bulan_periode', 'tanggal_akuisisi', 'waktu_wib', 'platform']].drop_duplicates().sort_values('tanggal_akuisisi')

print("=== FASE BULAN DAN ESTIMASI SIKLUS PASANG PADA AKUISISI SENTINEL-2 ===")
results = []
for idx, row in unique_dates.iterrows():
    dt = datetime.datetime.strptime(row['waktu_wib'], "%Y-%m-%d %H:%M:%S")
    ph = moon_phase(dt)
    p_name = phase_name(ph)
    results.append({
        'bulan': row['bulan_periode'],
        'tanggal': row['tanggal_akuisisi'],
        'jam_wib': row['waktu_wib'].split()[1],
        'satelit': row['platform'],
        'fase_angka': round(ph, 3),
        'tipe_fase': p_name
    })

res_df = pd.DataFrame(results)
print(res_df.to_string(index=False))
res_df.to_csv("docs/analisis_pasut_fase_bulan.csv", index=False)
