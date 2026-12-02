import os
from PIL import Image

ROOT_DIR = r"c:\SIG UAS\UAP SIG PROJECT\UAP SIG PROJECT"
peta_dir = os.path.join(ROOT_DIR, "webgis", "assets", "peta_cetak")

print("=== AUDIT RESOLUSI GAMBAR CETAK (webgis/assets/peta_cetak) ===")
for fname in sorted(os.listdir(peta_dir)):
    if fname.endswith(".png"):
        fpath = os.path.join(peta_dir, fname)
        with Image.open(fpath) as img:
            dpi = img.info.get("dpi", (None, None))
            w, h = img.size
            size_mb = os.path.getsize(fpath) / (1024 * 1024)
            # A4 landscape at 300 dpi is ~3508 x 2480 pixels
            print(f"{fname}:")
            print(f"  Pixel dimensions: {w} x {h}")
            print(f"  DPI metadata: {dpi}")
            print(f"  File size: {size_mb:.2f} MB")
            # Calculate physical size in mm if dpi available
            if dpi[0]:
                w_mm = (w / dpi[0]) * 25.4
                h_mm = (h / dpi[1]) * 25.4
                print(f"  Calculated size: {w_mm:.1f} x {h_mm:.1f} mm")
