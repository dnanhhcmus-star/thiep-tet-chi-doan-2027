import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "fonts"
JS_DIR = ROOT / "js"
SCRIPTS_DIR = ROOT / "scripts"

for d in [
    ROOT / "assets" / "raw",
    ROOT / "css",
    FONTS_DIR,
    JS_DIR,
    ROOT / "public",
    SCRIPTS_DIR,
    ROOT / ".github" / "workflows",
]:
    d.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    )
}

CSS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Be+Vietnam+Pro:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400&"
    "family=Charm:wght@400;700&"
    "family=Dancing+Script:wght@600;700&"
    "family=Great+Vibes&"
    "family=Montserrat:wght@500;600;700&"
    "family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,400;1,500;1,600;1,700&"
    "display=swap"
)


def fetch_fonts():
    print("Fetching Google Fonts CSS...")
    req = urllib.request.Request(CSS_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        css_text = resp.read().decode("utf-8")

    urls = re.findall(r"url\((https://[^)]+\.woff2)\)", css_text)
    print(f"Found {len(urls)} woff2 URLs")

    url_map = {}
    for url in urls:
        if url in url_map:
            continue
        filename = f"font_{len(url_map)}.woff2"
        out_path = FONTS_DIR / filename
        f_req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(f_req, timeout=30) as f_resp:
            data = f_resp.read()
        out_path.write_bytes(data)
        url_map[url] = f"./{filename}"

    rewritten_css = css_text
    for orig_url, local_rel in url_map.items():
        rewritten_css = rewritten_css.replace(orig_url, local_rel)

    css_out = FONTS_DIR / "google-fonts.css"
    css_out.write_text(rewritten_css, encoding="utf-8")
    print(f"Saved {len(url_map)} unique woff2 files and {css_out}")


def fetch_page_flip():
    urls = [
        "https://cdn.jsdelivr.net/npm/page-flip@2.0.7/dist/js/page-flip.browser.js",
        "https://cdn.jsdelivr.net/npm/page-flip@2.0.7/dist/js/page-flip.browser.min.js",
    ]
    out_path = JS_DIR / "page-flip.browser.js"
    for url in urls:
        try:
            print(f"Fetching StPageFlip from {url}...")
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                content = resp.read()
            if b"PageFlip" in content and len(content) > 10000:
                out_path.write_bytes(content)
                print(f"Saved {out_path} ({len(content)} bytes)")
                return
        except Exception as e:
            print(f"Failed {url}: {e}")
    raise RuntimeError("Could not download page-flip.browser.js")


def fetch_doan_svg():
    api_url = (
        "https://commons.wikimedia.org/w/api.php?"
        "action=query&titles=File:Flag_of_HCM_Communist_Youth_Union.svg"
        "&prop=imageinfo&iiprop=url&format=json"
    )
    out_path = SCRIPTS_DIR / "raw_flag_doan.svg"
    try:
        req = urllib.request.Request(api_url, headers={"User-Agent": "ThiepTetChiDoan2027/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            info = page.get("imageinfo", [])
            if info and "url" in info[0]:
                svg_url = info[0]["url"]
                print(f"Downloading emblem SVG from {svg_url}...")
                s_req = urllib.request.Request(svg_url, headers={"User-Agent": "ThiepTetChiDoan2027/1.0"})
                with urllib.request.urlopen(s_req, timeout=20) as s_resp:
                    svg_data = s_resp.read()
                out_path.write_bytes(svg_data)
                print(f"Saved {out_path} ({len(svg_data)} bytes)")
                return
    except Exception as e:
        print(f"Wikimedia SVG fetch skipped (will use built-in vector): {e}")


if __name__ == "__main__":
    fetch_fonts()
    fetch_page_flip()
    fetch_doan_svg()
