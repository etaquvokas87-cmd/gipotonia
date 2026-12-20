"""Browser smoke test using only synthetic data and a local HTTP server."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
errors = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        context = browser.new_context(viewport={"width": 390, "height": 844}, service_workers="block")
        page = context.new_page()
        page.set_default_timeout(10000)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        response = page.goto(base)
        assert response and response.ok, "Main page not available"
        expect(page.locator("#result h2")).to_be_visible()
        expect(page.locator("#muscles button").first).to_be_visible()
        page.locator("#muscles button").first.click()
        expect(page.locator("#result h2")).to_be_visible()
        page.locator('nav button[data-view="search"]').click()
        page.locator("#q").fill("крестц")
        expect(page.locator("#searchOut li").first).to_be_visible()
        page.locator('nav button[data-view="quiz"]').click()
        page.locator('[data-act="start"]').click()
        expect(page.locator("#quizOut .qtext")).to_be_visible()
        page.locator("#quizOut [data-opt]").first.click()
        expect(page.locator("#quizOut [data-opt]").first).to_be_disabled()
        for path in ("reflexy/index.html", "pdtr-seminary-4-5.html", "zony-stopy-i-yazyka.html"):
            response = page.goto(base + path)
            assert response and response.ok, f"Page unavailable: {path}"
            expect(page.locator("body")).not_to_be_empty()
        assert not errors, "Uncaught browser errors: " + "; ".join(errors)
        context.close()
        browser.close()
        print("Browser smoke checks passed")
finally:
    server.shutdown()
    server.server_close()
