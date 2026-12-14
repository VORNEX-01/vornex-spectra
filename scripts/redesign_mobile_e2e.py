import os, sys, secrets, atexit
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
sys.path.insert(0, r"F:\Projects\VORNEX-SPECTRA\backend")
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
User=get_user_model()
username="spectra-redesign-mobile-qa"
password=secrets.token_urlsafe(24)
User.objects.filter(username=username).delete()
User.objects.create_user(username=username,password=password)
atexit.register(lambda:(User.objects.filter(username=username).delete(),print("TEMP USER CLEANUP: PASS")))
base="http://127.0.0.1:5173"
with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge",headless=True)
    page=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=1)
    page.goto(base,wait_until="networkidle")
    if page.locator(".auth-card").count():
        page.locator(".auth-card input").nth(0).fill(username)
        page.locator(".auth-card input").nth(1).fill(password)
        page.locator(".auth-card button[type=submit]").click()
        page.locator(".app-shell").wait_for(timeout=15000)

    def open_workspace(index):
        if not page.locator(".sidebar").evaluate("(el)=>el.classList.contains('sidebar-open')"):
            page.locator(".menu-button").click()
        page.locator("button.nav-active").nth(index).click()
        if page.locator(".mobile-close").is_visible():
            page.locator(".mobile-close").click()
        page.locator(".workspace-scroll").wait_for(timeout=10000)

    for index,name in [(1,"Prospects"),(2,"Strategy")]:
        open_workspace(index)
        dims=page.evaluate("() => ({viewport:document.documentElement.clientWidth, document:document.documentElement.scrollWidth, body:document.body.scrollWidth})")
        assert dims["document"]<=dims["viewport"] and dims["body"]<=dims["viewport"],(name,dims)
        sc=page.locator(".workspace-scroll")
        assert sc.evaluate("(el)=>getComputedStyle(el).overflowY") in ("auto","scroll")
        print(name+" MOBILE LAYOUT: PASS",dims)
    browser.close()
