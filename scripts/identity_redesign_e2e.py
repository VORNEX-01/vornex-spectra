from pathlib import Path
import os, sys, secrets, atexit
from playwright.sync_api import sync_playwright
ROOT = Path(r"F:\PROJECTS\VORNEX-SPECTRA")
sys.path.insert(0, str(ROOT / "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.contrib.auth import get_user_model
username = "spectra-identity-smoke-" + secrets.token_hex(4)
password = secrets.token_urlsafe(24)
get_user_model().objects.create_user(username=username, password=password)
atexit.register(lambda: (get_user_model().objects.filter(username=username).delete(), print("TEMP USER CLEANUP: PASS")))
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 960})
    page.goto("http://127.0.0.1:5173/", wait_until="networkidle", timeout=30000)
    if page.locator(".auth-card").count():
        page.locator(".auth-card input").nth(0).fill(username)
        page.locator(".auth-card input").nth(1).fill(password)
        page.locator(".auth-card button[type=submit]").click()
        page.locator(".app-shell").wait_for(timeout=15000)
    assert page.locator(".welcome-url-tool").is_visible()
    assert page.locator(".welcome-url-input input").is_visible()
    page.locator(".workspace-help").click()
    assert page.get_by_role("dialog").is_visible()
    page.locator(".help-close").click()
    assert page.get_by_role("dialog").count() == 0
    for width in (390, 768, 1440):
        page.set_viewport_size({"width": width, "height": 844})
        page.wait_for_timeout(120)
        assert page.locator("body").evaluate("(e)=>e.scrollWidth<=window.innerWidth"), f"horizontal overflow at {width}px"
    page.screenshot(path=str(ROOT / "scripts" / "identity_redesign_final.png"), full_page=True)
    print("AUTHENTICATED ASSISTANT WORKSPACE: PASS")
    print("DIRECT WEBSITE URL ENTRY: PASS")
    print("CONTEXTUAL HELP OPEN/CLOSE: PASS")
    print("RESPONSIVE LAYOUT 390/768/1440: PASS")
    browser.close()
