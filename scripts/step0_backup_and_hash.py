import os
import hashlib
import shutil
import json

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
BACKUP_DIR = os.path.join(ROOT_DIR, "backup_tahap4")
os.makedirs(BACKUP_DIR, exist_ok=True)

files_to_backup = [
    os.path.join("scripts", "15_peta_c_p3_p4_tutupan.py"),
    os.path.join("scripts", "11_analisis_garis_pantai_dsas.py"),
    os.path.join("scripts", "09_peta_b_p2_p5_p6.py"),
    "mangrove_pasir_sakti.qgz",
    os.path.join("webgis", "data", "statistik_dashboard.json"),
    os.path.join("webgis", "data", "transek_garis_pantai_epr.geojson"),
    os.path.join("webgis", "data", "prioritas_rehabilitasi_kth.geojson"),
    os.path.join("data", "processed", "transek_garis_pantai_epr.gpkg"),
    os.path.join("data", "processed", "statistik_abrasi_akresi.csv"),
    os.path.join("webgis", "assets", "peta_cetak", "P2_Peta_Kesehatan_Mangrove.pdf"),
    os.path.join("webgis", "assets", "peta_cetak", "P2_Peta_Kesehatan_Mangrove.png"),
    os.path.join("webgis", "assets", "peta_cetak", "P3_Peta_Dinamika_Garis_Pantai_DSAS.pdf"),
    os.path.join("webgis", "assets", "peta_cetak", "P3_Peta_Dinamika_Garis_Pantai_DSAS.png"),
    os.path.join("webgis", "assets", "peta_cetak", "P4_Peta_Prioritas_Rehabilitasi_AHP.pdf"),
    os.path.join("webgis", "assets", "peta_cetak", "P4_Peta_Prioritas_Rehabilitasi_AHP.png"),
]

backup_log = []
for rel_path in files_to_backup:
    src = os.path.join(ROOT_DIR, rel_path)
    if os.path.exists(src):
        dst = os.path.join(BACKUP_DIR, rel_path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        backup_log.append({"src": rel_path, "dst": os.path.relpath(dst, ROOT_DIR), "size": os.path.getsize(src)})
        print(f"Backed up: {rel_path} -> {dst}")
    else:
        print(f"Warning: File not found: {src}")

# Hitung hash seluruh raster NDVI & SAVI
raster_hashes = {}
def hash_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

raster_paths = []
# 1. data/processed/s2_ndvi_*.tif & s2_kesehatan_*.tif
for fname in sorted(os.listdir(os.path.join(ROOT_DIR, "data", "processed"))):
    if fname.endswith(".tif") and (fname.startswith("s2_ndvi_") or fname.startswith("s2_kesehatan_") or "savi" in fname.lower()):
        raster_paths.append(os.path.join("data", "processed", fname))

# 2. data/processed/ndvi_standardized/*.tif
std_dir = os.path.join(ROOT_DIR, "data", "processed", "ndvi_standardized")
if os.path.exists(std_dir):
    for fname in sorted(os.listdir(std_dir)):
        if fname.endswith(".tif"):
            raster_paths.append(os.path.join("data", "processed", "ndvi_standardized", fname))

print("\n=== HASH RASTER SEBELUM PERBAIKAN (BASELINE HASH) ===")
for rpath in raster_paths:
    full = os.path.join(ROOT_DIR, rpath)
    if os.path.exists(full):
        hval = hash_file(full)
        raster_hashes[rpath] = {
            "size": os.path.getsize(full),
            "sha256": hval
        }
        print(f"{rpath} ({os.path.getsize(full):,} bytes): {hval[:16]}...{hval[-8:]}")

with open(os.path.join(BACKUP_DIR, "raster_hashes_before.json"), "w", encoding="utf-8") as f:
    json.dump(raster_hashes, f, indent=2)

with open(os.path.join(BACKUP_DIR, "backup_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(backup_log, f, indent=2)

print(f"\nManifest backup dan hash raster tersimpan di: {BACKUP_DIR}")
