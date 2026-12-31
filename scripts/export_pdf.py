import functools
import http.server
import socketserver
import threading
from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / "public" / "thiep-chuc-tet-chi-doan-2027.pdf"
QA_DIR = Path(r"C:\Users\Dinh Anh\.gemini\antigravity\brain\7e40803a-7e7a-4b92-81b9-71c16dc5202f\scratch")
QA_DIR.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def main():
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    httpd, port = start_server()
    try:
        url = f"http://127.0.0.1:{port}/print.html"
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, wait_until="load")
            page.evaluate("() => document.fonts.ready")

            fonts = page.evaluate(
                """() => Array.from(document.fonts)
                    .filter(f => f.status === 'loaded')
                    .map(f => f.family)"""
            )
            print("Loaded fonts:", sorted(set(fonts)))

            imgs_ok = page.evaluate(
                """() => Array.from(document.images).every(img => img.complete && img.naturalWidth > 0)"""
            )
            if not imgs_ok:
                raise RuntimeError("One or more images failed to load in print.html")

            page.pdf(
                path=str(OUT_PDF),
                width="150mm",
                height="210mm",
                print_background=True,
                prefer_css_page_size=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            )
            browser.close()
    finally:
        httpd.shutdown()

    doc = fitz.open(OUT_PDF)
    print(f"PDF exported: {OUT_PDF} | pages={doc.page_count} | size={OUT_PDF.stat().st_size} bytes")
    assert doc.page_count == 4, f"Expected 4 pages, got {doc.page_count}"

    for idx in range(doc.page_count):
        pg = doc[idx]
        rect = pg.rect
        text = pg.get_text().strip().replace("\n", " | ")
        print(f"  Page {idx + 1}: {rect.width:.1f}x{rect.height:.1f}pt | text={text[:90]}")
        pix = pg.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
        qa_path = QA_DIR / f"qa_pdf_page_{idx + 1}.png"
        pix.save(str(qa_path))
        print(f"  Saved QA preview: {qa_path}")


if __name__ == "__main__":
    main()
