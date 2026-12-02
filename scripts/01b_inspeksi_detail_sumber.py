"""
Inspeksi detail sumber data: HDX cod-ab-idn, GMW Zenodo 6894273, mirror Overpass / Geofabrik Sumatra,
serta pencarian halaman statistik mangrove BPS Lampung / Lampung Timur.
"""
import json
import requests

HEADERS = {"User-Agent": "SIG-Mangrove-PasirSakti/1.0 (academic-project)"}

print("=== 1. HDX cod-ab-idn ===")
try:
    r = requests.get("https://data.humdata.org/api/3/action/package_show?id=cod-ab-idn", headers=HEADERS, timeout=30)
    print("Status:", r.status_code)
    if r.status_code == 200:
        res = r.json()["result"]
        print("Title:", res.get("title"), "| License:", res.get("license_title"), "| Dataset Date:", res.get("dataset_date"))
        for item in res.get("resources", []):
            print(f"  - {item.get('name')} | {item.get('format')} | {item.get('size')} | {item.get('url')}")
except Exception as e:
    print("HDX err:", e)

print("\n=== 2. Zenodo GMW 6894273 ===")
try:
    r = requests.get("https://zenodo.org/api/records/6894273", headers=HEADERS, timeout=30)
    print("Status:", r.status_code)
    if r.status_code == 200:
        j = r.json()
        print("Title:", j.get("metadata", {}).get("title"), "| License:", j.get("metadata", {}).get("license", {}).get("id"))
        for f in j.get("files", []):
            if "2020" in f.get("key", ""):
                print(f"  - {f.get('key')} | size={f.get('size')} | {f.get('links', {}).get('self')}")
except Exception as e:
    print("Zenodo err:", e)

print("\n=== 3. OSM Overpass mirrors & Geofabrik Sumatra ===")
for label, url, method in [
    ("Overpass private.coffee", "https://overpass.private.coffee/api/status", "GET"),
    ("Overpass mail.ru", "https://maps.mail.ru/osm/tools/overpass/api/status", "GET"),
    ("Overpass main small query", "https://overpass-api.de/api/interpreter?data=[out:json][timeout:15];node(-5.58,105.78,-5.57,105.79);out%201;", "GET"),
    ("Geofabrik Sumatra SHP", "https://download.geofabrik.de/asia/indonesia/sumatra-latest-free.shp.zip", "HEAD"),
    ("Geofabrik Sumatra PBF", "https://download.geofabrik.de/asia/indonesia/sumatra-latest.osm.pbf", "HEAD"),
]:
    try:
        r = requests.head(url, headers=HEADERS, timeout=20, allow_redirects=True) if method == "HEAD" else requests.get(url, headers=HEADERS, timeout=20)
        print(f"  [{r.status_code}] {label} -> CL={r.headers.get('Content-Length')} | {r.text[:120] if method=='GET' else ''}")
    except Exception as e:
        print(f"  [ERR] {label} -> {e}")

print("\n=== 4. BPS Lampung Timur / Lampung ===")
for label, url in [
    ("BPS Lamtim API/Web", "https://lampungtimurkab.bps.go.id/id/statistics-table"),
    ("BPS Lampung Web", "https://lampung.bps.go.id/id/statistics-table"),
]:
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        print(f"  [{r.status_code}] {label} -> len={len(r.text)}")
    except Exception as e:
        print(f"  [ERR] {label} -> {e}")
