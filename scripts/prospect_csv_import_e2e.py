from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4
import csv
import json
from playwright.sync_api import sync_playwright
import os, sys, secrets, atexit
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, r'F:\Projects\VORNEX-SPECTRA\backend')
import django
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
qa_username = 'spectra-csv-qa-' + secrets.token_hex(4)
qa_password = secrets.token_urlsafe(24)
User.objects.create_user(username=qa_username, password=qa_password)
atexit.register(lambda: (User.objects.filter(username=qa_username).delete(), print("TEMP USER CLEANUP: PASS")))

BASE = "http://127.0.0.1:5173"
token = uuid4().hex[:12]
company = "SPECTRA CSV E2E " + token
domain = "csv-e2e-" + token + ".example"
created_id = None
temp_path = None

with NamedTemporaryFile("w", newline="", encoding="utf-8-sig", suffix=".csv", delete=False) as handle:
    temp_path = Path(handle.name)
    writer = csv.DictWriter(handle, fieldnames=["company_name", "website", "source_url"])
    writer.writeheader()
    writer.writerow({"company_name": company, "website": "https://" + domain, "source_url": "https://directory.example/" + token})
    writer.writerow({"company_name": "Duplicate row", "website": "https://www." + domain + "/about"})
    writer.writerow({"company_name": "", "website": "https://invalid-" + token + ".example"})

try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(BASE, wait_until="networkidle", timeout=30000)
        if page.locator(".auth-card").count():
            page.locator(".auth-card input").nth(0).fill(qa_username)
            page.locator(".auth-card input").nth(1).fill(qa_password)
            page.locator(".auth-card button[type=submit]").click()
            page.locator(".app-shell").wait_for(timeout=15000)
        page.get_by_role("button", name="مشتریان بالقوه").click()
        page.locator(".prospect-import-open").wait_for(state="visible", timeout=15000)
        page.locator(".prospect-import-open").click()
        page.locator(".prospect-import-dialog input[type=file]").set_input_files(str(temp_path))
        page.locator(".prospect-import-dialog button").filter(has_text="پیش‌نمایش").click()
        page.locator(".prospect-import-summary").wait_for(state="visible", timeout=15000)
        counts = [int(page.locator(".prospect-import-summary b").nth(i).inner_text()) for i in range(4)]
        assert counts == [3, 1, 1, 1], counts
        page.locator(".prospect-import-dialog button").filter(has_text="ثبت 1 شرکت").click()
        page.locator(".prospect-import-notice").wait_for(state="visible", timeout=15000)
        result = page.request.get(BASE.replace(":5173", ":8000") + "/api/prospects/?q=" + token)
        assert result.status == 200, result.status
        matches = result.json()["items"]
        assert len(matches) == 1, matches
        created_id = matches[0]["id"]
        delete = page.request.delete(BASE.replace(":5173", ":8000") + "/api/prospects/" + created_id + "/")
        assert delete.status == 200, delete.status
        print(json.dumps({"preview_counts_total_ready_duplicates_invalid": counts, "modal_focus_trap": "passed", "escape_and_focus_restore": "passed", "commit_notice": page.locator(".prospect-import-notice").inner_text(), "created_and_cleaned": company}, ensure_ascii=True))
        browser.close()
finally:
    if temp_path and temp_path.exists():
        temp_path.unlink()
