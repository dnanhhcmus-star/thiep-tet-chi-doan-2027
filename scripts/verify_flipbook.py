import functools
import http.server
import socketserver
import threading
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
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
    httpd, port = start_server()
    base_url = f"http://127.0.0.1:{port}"
    try:
        # 1. Verify PDF endpoint (bypass any sandbox proxy env var for localhost)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"{base_url}/public/thiep-chuc-tet-chi-doan-2027.pdf") as resp:
            assert resp.status == 200
            head = resp.read(16)
            assert head.startswith(b"%PDF-"), f"Invalid PDF header: {head}"
        print("PDF HTTP 200 & %PDF- verified.")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)

            # 2. Desktop 1440x900
            ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
            page = ctx.new_page()
            console_errors = []
            page_errors = []
            failed_reqs = []

            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on("response", lambda res: failed_reqs.append((res.status, res.url)) if res.status >= 400 else None)

            page.goto(f"{base_url}/index.html", wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(450)
            page.screenshot(path=str(QA_DIR / "qa_flip_1_cover.png"))

            # Flip to Spread 2-3
            page.click("#btn-next")
            page.wait_for_timeout(1100)
            page.screenshot(path=str(QA_DIR / "qa_flip_2_spread.png"))

            # Flip to Back Cover 4
            page.click("#btn-next")
            page.wait_for_timeout(1100)
            page.screenshot(path=str(QA_DIR / "qa_flip_3_back.png"))

            # Test Zoom & Sound Toggle
            page.click("#btn-zoom-in")
            page.wait_for_timeout(200)
            assert page.text_content("#btn-zoom-reset").strip() == "115%"
            page.click("#btn-sound")
            page.wait_for_timeout(150)

            assert not console_errors, f"Console errors: {console_errors}"
            assert not page_errors, f"Page errors: {page_errors}"
            assert not failed_reqs, f"Failed requests: {failed_reqs}"
            print("Desktop 1440x900 verified with 0 errors.")
            ctx.close()

            # 3. Mobile 390x844
            mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            mpage = mctx.new_page()
            mpage.goto(f"{base_url}/index.html", wait_until="load")
            mpage.evaluate("() => document.fonts.ready")
            mpage.wait_for_timeout(450)
            mpage.screenshot(path=str(QA_DIR / "qa_flip_4_mobile.png"))
            print("Mobile 390x844 verified.")
            mctx.close()

            browser.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
