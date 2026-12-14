import os, sys, secrets, atexit
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, r'F:\Projects\VORNEX-SPECTRA\backend')
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
User=get_user_model()
qa_username='spectra-mobile-qa'
qa_password=secrets.token_urlsafe(24)
User.objects.filter(username=qa_username).delete()
User.objects.create_user(username=qa_username,password=qa_password)
atexit.register(lambda: (User.objects.filter(username=qa_username).delete(), print("TEMP USER CLEANUP: PASS")))

with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge",headless=True)
    page=browser.new_page(viewport={"width":1440,"height":1000})
    page.goto("http://127.0.0.1:5173/",wait_until="networkidle",timeout=30000)
    if page.locator(".auth-card").count():
        page.locator(".auth-card input").nth(0).fill(qa_username)
        page.locator(".auth-card input").nth(1).fill(qa_password)
        page.locator(".auth-card button[type=submit]").click()
        page.locator(".app-shell").wait_for(timeout=15000)
    page.get_by_role("button",name="حافظه راهبردی و تحلیل نتایج").click()
    page.get_by_role("heading",name="حافظه راهبردی و تحلیل نتایج").wait_for()
    page.set_viewport_size({"width":390,"height":844})
    page.wait_for_timeout(300)
    overflow=page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
    print("MOBILE_VIEWPORT=390x844")
    print("HORIZONTAL_OVERFLOW=",overflow)
    print("METRIC_CARDS=",page.locator(".strategy-metrics article").count())
    page.keyboard.press("Tab")
    focus=page.evaluate("document.activeElement?.tagName")
    print("KEYBOARD_TAB_FOCUS=",focus)
    browser.close()
