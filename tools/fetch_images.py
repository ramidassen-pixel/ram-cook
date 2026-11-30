"""Download the free Unsplash photos listed in tools/images.csv into
site/assets/img/photos/, so the site serves them itself (no third-party
requests from visitors). Runs on GitHub; skips files that already exist.
Unsplash License: free for commercial use, https://unsplash.com/license
"""
import csv, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "assets", "img", "photos")
SIZES = {"800": "w=800&h=533", "1600": "w=1600&h=1067"}

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(ROOT, "tools", "images.csv"), newline="") as f:
    for row in csv.DictReader(f):
        for label, dims in SIZES.items():
            path = os.path.join(OUT, f"{row['name']}-{label}.jpg")
            if os.path.exists(path):
                continue
            url = f"{row['image_url']}?{dims}&fit=crop&crop=entropy&q=70&fm=jpg"
            req = urllib.request.Request(url, headers={"User-Agent": "ram-cook-site-build"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(path, "wb") as out:
                out.write(data)
            print(f"saved {path} ({len(data)//1024} KB)")
