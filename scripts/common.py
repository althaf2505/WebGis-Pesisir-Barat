"""
Utilitas bersama proyek SIG Mangrove Kecamatan Pasir Sakti.
Memuat config.yaml, logging terstruktur, checksum SHA-256, dan inisialisasi PyQGIS.
"""
import csv
import datetime
import hashlib
import logging
import os
import sys
import yaml

_qgis_candidates = [
    r"D:\QGISsig",
    r"C:\Program Files\QGIS 3.44.13",
]
_qgis_root = next((p for p in _qgis_candidates if os.path.isdir(p)), _qgis_candidates[0])

for _sub in (r"bin", r"apps\qgis-ltr\bin", r"apps\qt5\bin"):
    _dll_dir = os.path.join(_qgis_root, _sub)
    if os.path.isdir(_dll_dir):
        os.add_dll_directory(_dll_dir)

os.environ.setdefault("GDAL_DATA", os.path.join(_qgis_root, r"apps\gdal\share\gdal"))
os.environ.setdefault("PROJ_DATA", os.path.join(_qgis_root, r"share\proj"))
os.environ.setdefault("QT_PLUGIN_PATH", f"{os.path.join(_qgis_root, r'apps\qgis-ltr\qtplugins')};{os.path.join(_qgis_root, r'apps\qt5\plugins')}")

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def load_config(path=None):
    if path is None:
        path = os.path.join(ROOT_DIR, "config.yaml")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logger(name):
    os.makedirs(os.path.join(ROOT_DIR, "logs"), exist_ok=True)
    log_path = os.path.join(ROOT_DIR, "logs", f"{name}.log")
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        fh = logging.FileHandler(log_path, encoding="utf-8")
        fh.setFormatter(fmt)
        sh = logging.StreamHandler(sys.stdout)
        sh.setFormatter(fmt)
        logger.addHandler(fh)
        logger.addHandler(sh)
    return logger


def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_dirs():
    for rel in [
        "data/raw",
        "data/processed",
        "data/templates",
        "docs",
        "logs",
        "outputs",
        "outputs/webgis_test",
        "styles",
        "tests",
        "webgis/data",
    ]:
        os.makedirs(os.path.join(ROOT_DIR, rel), exist_ok=True)


def init_qgis():
    """Inisialisasi QgsApplication headless dengan QGIS LTR."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("QT_QPA_FONTDIR", r"C:\Windows\Fonts")
    os.environ.setdefault("QGIS_AUTH_DB_DIR_PATH", os.path.join(ROOT_DIR, "logs"))
    from qgis.core import QgsApplication

    prefix = os.path.join(_qgis_root, r"apps\qgis-ltr")
    QgsApplication.setPrefixPath(prefix, True)
    qgs = QgsApplication([], False)
    qgs.initQgis()
    return qgs


def upsert_katalog_data(row):
    """Tambah atau perbarui baris di docs/katalog_data.csv berdasarkan id_data."""
    path = os.path.join(ROOT_DIR, "docs", "katalog_data.csv")
    fields = [
        "id_data",
        "nama_data",
        "penyedia",
        "url_halaman_dataset",
        "tanggal_akses",
        "versi_id_produk",
        "lisensi",
        "butuh_login",
        "file_lokal",
        "checksum_sha256",
        "dipakai_di_skrip",
        "dipakai_di_peta",
    ]
    rows = []
    if os.path.exists(path):
        with open(path, "r", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    found = False
    for i, r in enumerate(rows):
        if r.get("id_data") == row["id_data"]:
            rows[i] = {k: row.get(k, "") for k in fields}
            found = True
            break
    if not found:
        rows.append({k: row.get(k, "") for k in fields})
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def upsert_daftar_data(row):
    """Tambah atau perbarui baris di docs/daftar_data.csv berdasarkan id_data."""
    path = os.path.join(ROOT_DIR, "docs", "daftar_data.csv")
    fields = [
        "id_data",
        "nama_data",
        "url_spesifik",
        "tanggal_akses",
        "status_http",
        "sumber_masker_atau_catatan",
    ]
    rows = []
    if os.path.exists(path):
        with open(path, "r", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    found = False
    for i, r in enumerate(rows):
        if r.get("id_data") == row["id_data"]:
            rows[i] = {k: row.get(k, "") for k in fields}
            found = True
            break
    if not found:
        rows.append({k: row.get(k, "") for k in fields})
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
