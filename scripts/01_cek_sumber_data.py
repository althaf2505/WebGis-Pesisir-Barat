"""
Verifikasi akses HTTP semua kandidat sumber data terbuka tanpa login
untuk proyek Mangrove Kecamatan Pasir Sakti, Lampung Timur.
Mencatat status HTTP, waktu akses, dan kandidat URL unduhan nyata.
"""
import csv
import datetime
import json
import os
import requests

OUT_CSV = os.path.join("logs", "probe_sumber_data.csv")
os.makedirs("logs", exist_ok=True)

HEADERS = {"User-Agent": "SIG-Mangrove-PasirSakti/1.0 (academic-project)"}

CANDIDATES = [
    ("OSM Overpass API (main)", "https://overpass-api.de/api/status", "GET", None),
    ("OSM Overpass API (kumi)", "https://overpass.kumi.systems/api/status", "GET", None),
    ("HDX COD-AB Indonesia Search", "https://data.humdata.org/api/3/action/package_search?q=indonesia+administrative+boundaries+cod-ab", "GET", None),
    ("geoBoundaries IDN ADM3", "https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM3/", "GET", None),
    ("geoBoundaries IDN ADM4", "https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM4/", "GET", None),
    ("GADM 4.1 IDN GPKG", "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_IDN.gpkg", "HEAD", None),
    ("GADM 4.1 IDN Level 3 JSON", "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IDN_3.json.zip", "HEAD", None),
    ("GADM 4.1 IDN Level 4 JSON", "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IDN_4.json.zip", "HEAD", None),
    ("ESA WorldCover S06E105 (2021 v200)", "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S06E105_Map.tif", "HEAD", None),
    ("Global Mangrove Watch Zenodo 6894273", "https://zenodo.org/api/records/6894273", "GET", None),
    ("Earth Search STAC v1", "https://earth-search.aws.element84.com/v1", "GET", None),
    ("Planetary Computer STAC v1", "https://planetarycomputer.microsoft.com/api/stac/v1", "GET", None),
    ("Copernicus DEM S06E105", "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S06_00_E105_00_DEM/Copernicus_DSM_COG_10_S06_00_E105_00_DEM.tif", "HEAD", None),
    ("BPS Kab. Lampung Timur", "https://lampungtimurkab.bps.go.id/", "GET", None),
    ("BPS Prov. Lampung", "https://lampung.bps.go.id/", "GET", None),
]

rows = []
now = datetime.datetime.now().isoformat(timespec="seconds")

for name, url, method, data in CANDIDATES:
    status = "ERR"
    detail = ""
    try:
        if method == "HEAD":
            r = requests.head(url, headers=HEADERS, timeout=20, allow_redirects=True)
        else:
            r = requests.get(url, headers=HEADERS, timeout=25, allow_redirects=True)
        status = str(r.status_code)
        ct = r.headers.get("Content-Type", "")
        cl = r.headers.get("Content-Length", "")
        detail = f"CT={ct}; CL={cl}"
        if r.status_code == 200 and "json" in ct.lower() and len(r.text) < 500000:
            if "geoboundaries" in url:
                j = r.json()
                detail += f" | gjDownloadURL={j.get('gjDownloadURL')} | license={j.get('boundaryLicense')}"
            elif "zenodo" in url:
                j = r.json()
                files = [f.get("key") for f in j.get("files", [])]
                detail += f" | files={files[:8]}"
            elif "humdata" in url:
                j = r.json()
                pkgs = [p.get("name") for p in j.get("result", {}).get("results", [])[:5]]
                detail += f" | pkgs={pkgs}"
    except Exception as e:
        detail = repr(e)
    print(f"[{status}] {name} -> {detail[:180]}")
    rows.append({
        "nama": name,
        "url": url,
        "metode": method,
        "tanggal_akses": now,
        "status_http": status,
        "ringkasan": detail[:300],
    })

with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["nama", "url", "metode", "tanggal_akses", "status_http", "ringkasan"])
    w.writeheader()
    w.writerows(rows)
print("Saved:", OUT_CSV)
