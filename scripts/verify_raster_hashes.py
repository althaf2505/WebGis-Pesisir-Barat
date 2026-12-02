import os
import json
import hashlib

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
before_json = os.path.join(ROOT_DIR, "backup_tahap4", "raster_hashes_before.json")

with open(before_json, "r", encoding="utf-8") as f:
    before_hashes = json.load(f)

def hash_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

print("=== VERIFIKASI INTEGRITAS HASH RASTER (BEFORE VS AFTER) ===")
all_match = True
results = []

for rpath, bdata in before_hashes.items():
    full = os.path.join(ROOT_DIR, rpath)
    if not os.path.exists(full):
        print(f"[MISSING] {rpath}")
        all_match = False
        continue
    
    cur_size = os.path.getsize(full)
    cur_hash = hash_file(full)
    match_size = cur_size == bdata["size"]
    match_hash = cur_hash == bdata["sha256"]
    
    status = "IDENTIK (100%)" if match_size and match_hash else "MODIFIKASI TERDETEKSI!"
    if not (match_size and match_hash):
        all_match = False
    
    print(f"[{status}] {rpath}")
    print(f"  Size: {cur_size:,} bytes (Before: {bdata['size']:,} bytes)")
    print(f"  Hash: {cur_hash[:20]}... (Before: {bdata['sha256'][:20]}...)")
    results.append({
        "path": rpath,
        "size_before": bdata["size"],
        "size_after": cur_size,
        "hash_before": bdata["sha256"],
        "hash_after": cur_hash,
        "match": match_size and match_hash
    })

print(f"\nKesimpulan Integritas Raster: {'SEMUA RASTER 100% IDENTIK DAN TIDAK BERUBAH' if all_match else 'PERINGATAN: ADA RASTER YANG BERUBAH!'}")

with open(os.path.join(ROOT_DIR, "backup_tahap4", "raster_hash_verification.json"), "w", encoding="utf-8") as f:
    json.dump({"all_match": all_match, "results": results}, f, indent=2)
