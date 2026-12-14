import os, sys, secrets, atexit
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, r'F:\Projects\VORNEX-SPECTRA\backend')
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
import re
User=get_user_model()
qa_username='spectra-strategy-qa'
qa_password=secrets.token_urlsafe(24)
User.objects.filter(username=qa_username).delete()
User.objects.create_user(username=qa_username,password=qa_password)
atexit.register(lambda: (User.objects.filter(username=qa_username).delete(), print("TEMP USER CLEANUP: PASS")))

BASE = "http://127.0.0.1:5173"
TITLE = "SPECTRA Strategy QA Temporary"

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    try:
        page.goto(BASE, wait_until="networkidle", timeout=30000)
        if page.locator(".auth-card").count():
            page.locator(".auth-card input").nth(0).fill(qa_username)
            page.locator(".auth-card input").nth(1).fill(qa_password)
            page.locator(".auth-card button[type=submit]").click()
            page.locator(".app-shell").wait_for(timeout=15000)
        page.get_by_role("button", name=re.compile("حافظه راهبردی")).click()
        page.get_by_role("heading", name="حافظه راهبردی و تحلیل نتایج").wait_for(timeout=10000)
        page.locator(".strategy-metrics").wait_for(timeout=15000)
        page.locator(".strategy-breakdowns").wait_for(timeout=15000)
        print("STRATEGY WORKSPACE + ANALYTICS RENDER: PASS")

        memory_section = page.locator(".strategy-section").nth(2)
        memory_section.locator("details summary").click()
        memory_form = memory_section.locator(".strategy-form")
        fields = memory_form.locator("input")
        selects = memory_form.locator("select")
        textareas = memory_form.locator("textarea")
        selects.nth(0).select_option("outreach")
        fields.nth(0).fill(TITLE)
        fields.nth(1).fill("linkedin")
        fields.nth(2).fill("QA source")
        fields.nth(3).fill("B2B founders")
        textareas.nth(0).fill("Open with one verified observation.")
        textareas.nth(1).fill("Keep the message concise.")
        textareas.nth(2).fill("Synthetic QA data only.")
        with page.expect_response(lambda r: r.url.endswith("/api/strategy-memory/") and r.request.method == "POST") as response:
            memory_form.locator(".strategy-save").click()
        assert response.value.status == 201, response.value.status
        card = page.locator(".strategy-memory-card").filter(has_text=TITLE)
        card.wait_for(timeout=10000)
        print("STRATEGY CREATE: PASS")

        card.locator("button").filter(has_text="ویرایش").click()
        textareas.nth(1).fill("Updated QA lesson.")
        with page.expect_response(lambda r: "/api/strategy-memory/" in r.url and r.request.method == "PATCH") as response:
            memory_form.locator(".strategy-save").click()
        assert response.value.status == 200, response.value.status
        card.get_by_text("Updated QA lesson.").wait_for(timeout=10000)
        print("STRATEGY UPDATE: PASS")

        page.once("dialog", lambda dialog: dialog.accept())
        with page.expect_response(lambda r: "/api/strategy-memory/" in r.url and r.request.method == "DELETE") as response:
            card.locator("button").filter(has_text="حذف").click()
        assert response.value.status == 200, response.value.status
        page.get_by_text(TITLE).wait_for(state="detached", timeout=10000)
        print("STRATEGY DELETE + CLEANUP: PASS")
    finally:
        browser.close()
