import os, sys, secrets, atexit, re
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
sys.path.insert(0, r"F:\Projects\VORNEX-SPECTRA\backend")
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright

User = get_user_model()
username = "spectra-owner-profile-qa"
password = secrets.token_urlsafe(24)
User.objects.filter(username=username).delete()
User.objects.create_user(username=username, password=password)
atexit.register(lambda: (User.objects.filter(username=username).delete(), print("TEMP USER CLEANUP: PASS")))

base = "http://127.0.0.1:5173"
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.goto(base, wait_until="networkidle")
    if page.locator(".auth-card").count():
        page.locator(".auth-card input").nth(0).fill(username)
        page.locator(".auth-card input").nth(1).fill(password)
        page.locator(".auth-card button[type=submit]").click()
        page.locator(".app-shell").wait_for(timeout=15000)

    page.get_by_role("button", name=re.compile("حافظه راهبردی")).click()
    section = page.locator(".owner-profile-section")
    section.wait_for(timeout=15000)
    section.locator("details summary").click()
    assert "پیش‌نویس" in section.locator(".owner-profile-status").inner_text()
    textareas = section.locator(".strategy-form textarea")
    services = textareas.nth(0)
    services.fill("Company and personal websites\nE-commerce websites\nFull-stack Django + React websites")
    textareas.nth(4).fill("Evidence-led full-stack websites for international businesses.")
    with page.expect_response(lambda r: r.url.endswith("/api/owner-profile/") and r.request.method == "PUT") as saved:
        section.locator(".strategy-save").click()
    assert saved.value.status == 200, saved.value.status
    assert saved.value.json()["confirmed"] is True
    assert "تأییدشده" in section.locator(".owner-profile-status").inner_text()
    api_profile = page.request.get(base + "/api/owner-profile/").json()
    assert api_profile["confirmed"] is True
    assert api_profile["positioning"].startswith("Evidence-led")
    assert len(api_profile["services"]) == 3
    print("OWNER PROFILE DEFAULTS + EDIT: PASS")
    print("OWNER CONFIRMATION + PERSISTENCE: PASS")

    page.reload(wait_until="networkidle")
    page.get_by_role("button", name=re.compile("حافظه راهبردی")).click()
    section = page.locator(".owner-profile-section")
    section.wait_for(timeout=15000)
    section.locator(".owner-profile-status.confirmed").wait_for(timeout=15000)
    section.locator("details summary").click()
    assert "تأییدشده" in section.locator(".owner-profile-status").inner_text()
    assert "Evidence-led full-stack websites" in section.locator(".strategy-form textarea").nth(4).input_value()
    print("PROFILE RELOAD PERSISTENCE: PASS")
    browser.close()
