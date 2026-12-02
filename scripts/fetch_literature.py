import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = [
    ("Angelina et al. (2025)", "https://jurnalhidrografiindonesia.pushidrosal.id/index.php/jhi/article/view/140"),
    ("Okta Mulya Sari (2023)", "https://doi.org/10.23960/datum.v5i1.6818"),
    ("Kusuma et al. (2022)", "https://doi.org/10.14710/jmr.v11i4.35605"),
    ("Dea Annisa Salsabila (2024)", "https://repo.itera.ac.id/depan/submission/SB2409260008"),
    ("Safei et al. (2020)", "https://repository.lppm.unila.ac.id/29842/1/47.%20Jurnal_Biodiversity%20and%20Site%20Quality%20as%20Indicators%20of%20Mangrove%20Forest%20Health%20Pasir%20Sakti%2C%20Indonesia_R.Safe'i.pdf")
]

for name, url in urls:
    print(f"\n=== {name} ===")
    print(f"URL: {url}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
            content_type = resp.headers.get("Content-Type", "")
            print(f"Status: {resp.status}, Content-Type: {content_type}")
            if "pdf" in content_type.lower():
                print("Format: PDF document")
            else:
                html = resp.read().decode("utf-8", errors="ignore")
                titles = re.findall(r"<title>(.*?)</title>", html, re.DOTALL | re.IGNORECASE)
                if titles:
                    print("Page Title:", titles[0].strip().replace("\n", " "))
                # find meta description or abstract
                meta_desc = re.findall(r'<meta\s+name=["\'](?:description|DC.Description)["\']\s+content=["\'](.*?)["\']', html, re.DOTALL | re.IGNORECASE)
                if meta_desc:
                    print("Meta Desc / Abstract:", meta_desc[0].strip()[:600])
                else:
                    # try to find text inside abstract class
                    abs_match = re.findall(r'class=["\'](?:abstract|entry-content|abstract-text).*?["\']>(.*?)</div>', html, re.DOTALL | re.IGNORECASE)
                    if abs_match:
                        clean_abs = re.sub(r"<.*?>", "", abs_match[0]).strip()
                        print("Abstract Snippet:", clean_abs[:600])
    except Exception as e:
        print(f"Error fetching: {e}")
