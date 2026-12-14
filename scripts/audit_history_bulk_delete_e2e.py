from pathlib import Path
import os, sys, secrets, atexit, json
from playwright.sync_api import sync_playwright
ROOT = Path(r"F:\PROJECTS\VORNEX-SPECTRA")
sys.path.insert(0, str(ROOT / "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.contrib.auth import get_user_model
username = "spectra-audit-history-" + secrets.token_hex(4)
password = secrets.token_urlsafe(24)
get_user_model().objects.create_user(username=username, password=password)
atexit.register(lambda: (get_user_model().objects.filter(username=username).delete(), print("TEMP USER CLEANUP: PASS")))
audit_ids = ["a1111111-1111-4111-8111-111111111111", "a2222222-2222-4222-8222-222222222222"]
delete_payloads = []
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 960})
    page.goto("http://127.0.0.1:5173/", wait_until="networkidle", timeout=30000)
    if page.locator(".auth-card").count():
        page.locator(".auth-card input").nth(0).fill(username)
        page.locator(".auth-card input").nth(1).fill(password)
        page.locator(".auth-card button[type=submit]").click()
        page.locator(".app-shell").wait_for(timeout=15000)
    def audit_api(route):
        if route.request.method == "GET":
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"items":[
                {"id":audit_ids[0],"status":"completed","page_title":"Alpha Test","final_url":"https://alpha.example/","submitted_url":"https://alpha.example/","http_status":200,"created_at":"2026-12-13T10:00:00Z"},
                {"id":audit_ids[1],"status":"completed","page_title":"Beta Test","final_url":"https://beta.example/","submitted_url":"https://beta.example/","http_status":200,"created_at":"2026-12-13T11:00:00Z"}
            ]}))
        elif route.request.method == "DELETE":
            delete_payloads.append(route.request.post_data_json)
            payload = route.request.post_data_json
            count = 2 if payload.get("all") else len(payload.get("ids", []))
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"deleted":count}))
        else:
            route.continue_()
    page.route("**/api/audits/", audit_api)
    page.locator(".audit-history-button").click()
    dialog = page.locator(".audit-history-dialog")
    dialog.wait_for(state="visible", timeout=10000)
    rows = dialog.locator(".audit-history-list article")
    assert rows.count() == 2, f"expected 2 audit rows, got {rows.count()}"
    rows.nth(0).locator("input[type=checkbox]").check()
    toolbar_buttons = dialog.locator(".audit-history-toolbar button")
    assert toolbar_buttons.count() == 2
    page.once("dialog", lambda d: d.accept())
    toolbar_buttons.nth(0).click()
    page.wait_for_timeout(300)
    assert len(delete_payloads) == 1 and delete_payloads[0].get("ids") == [audit_ids[0]], delete_payloads
    assert rows.count() == 1, f"expected 1 remaining audit, got {rows.count()}"
    dialog.locator(".audit-history-toolbar input[type=checkbox]").check()
    page.once("dialog", lambda d: d.accept())
    dialog.locator(".audit-history-toolbar button").nth(1).click()
    page.wait_for_timeout(300)
    assert len(delete_payloads) == 2 and delete_payloads[1].get("all") is True, delete_payloads
    assert dialog.locator(".audit-history-list article").count() == 0
    page.screenshot(path=str(ROOT / "scripts" / "audit_history_bulk_delete_e2e.png"), full_page=True)
    print("AUDIT HISTORY LOAD + TWO ROWS: PASS")
    print("SELECTED AUDIT DELETE: PASS")
    print("SELECT ALL + DELETE ALL: PASS")
    browser.close()
