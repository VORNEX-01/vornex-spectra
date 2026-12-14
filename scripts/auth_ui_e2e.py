import os,sys
os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings")
sys.path.insert(0,r"F:\PROJECTS\VORNEX-SPECTRA\backend")
import django
django.setup()
import secrets
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
User=get_user_model()
username="spectra-qa-ui"
password=secrets.token_urlsafe(24)
User.objects.filter(username=username).delete()
user=User.objects.create_user(username=username,password=password)
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(channel="msedge",headless=True)
        page=browser.new_page(viewport={"width":1440,"height":900})
        page.goto("http://127.0.0.1:5173/",wait_until="networkidle")
        page.locator(".auth-card input").nth(0).fill(username)
        page.locator(".auth-card input").nth(1).fill(password)
        page.locator(".auth-card button[type=submit]").click()
        page.locator(".app-shell").wait_for(timeout=15000)
        assert page.locator(".logout-button").is_visible()
        assert page.request.get("http://127.0.0.1:5173/api/auth/session/").json()["authenticated"] is True
        print("OWNER LOGIN UI: PASS")
        page.locator(".logout-button").click()
        page.locator(".auth-card").wait_for(timeout=15000)
        assert page.request.get("http://127.0.0.1:5173/api/auth/session/").json()["authenticated"] is False
        print("OWNER LOGOUT UI: PASS")
        browser.close()
finally:
    user.delete()
    print("TEMP USER CLEANUP: PASS")
