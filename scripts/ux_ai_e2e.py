import os, sys, secrets, atexit, json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"F:\PROJECTS\VORNEX-SPECTRA")
sys.path.insert(0, str(ROOT / "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.contrib.auth import get_user_model

username = "spectra-ux-ai-" + secrets.token_hex(4)
password = secrets.token_urlsafe(24)
get_user_model().objects.create_user(username=username, password=password)
atexit.register(lambda: (get_user_model().objects.filter(username=username).delete(), print("TEMP USER CLEANUP: PASS")))

BASE = "http://127.0.0.1:5173"
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.goto(BASE, wait_until="networkidle", timeout=30000)
    if page.locator(".auth-card").count():
        page.locator(".auth-card input").nth(0).fill(username)
        page.locator(".auth-card input").nth(1).fill(password)
        page.locator(".auth-card button[type=submit]").click()
        page.locator(".app-shell").wait_for(timeout=15000)

    page.locator(".workspace-help").click()
    assert page.get_by_role("dialog").is_visible()
    assert page.get_by_text("تصویر و فایل:", exact=False).is_visible()
    page.get_by_role("button", name="متوجه شدم").click()

    page.evaluate("window.dispatchEvent(new CustomEvent('spectra:toast',{detail:{message:'اعلان تستی',kind:'success'}}))")
    assert page.get_by_role("status").filter(has_text="اعلان تستی").is_visible()

    page.route("**/api/audits/", lambda route: route.fulfill(status=201, content_type="application/json", body=json.dumps({
        "id":"a1111111-1111-4111-8111-111111111111","status":"completed","result":{"findings":[]}
    })))
    page.route("**/api/audits/*/analyze/", lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps({
        "audit_id":"a1111111-1111-4111-8111-111111111111","model":"gemini-3.8-flash",
        "executive_summary":"این گزارش آزمایشی است.",
        "overall_assessment":"mixed",
        "opportunities":[{"finding_indexes":[0],"priority":"high","title":"بهبود عنوان صفحه","evidence":"عنوان مشخص نیست.","business_implication":"ممکن است وضوح صفحه را کاهش دهد.","recommended_action":"عنوان را بازنویسی کن.","confidence":0.91}],
        "next_step":"عنوان صفحه را بررسی کن.","scope_notice":"آزمایش رابط کاربری"
    })))
    page.locator(".composer textarea").fill("لطفاً سایت را بررسی کن https://example.com/")
    page.get_by_role("button", name="تحلیل واقعی سایت").click()
    page.get_by_text("این گزارش آزمایشی است.", exact=False).wait_for(timeout=20000)
    assert page.get_by_text("بهبود عنوان صفحه", exact=False).is_visible()
    print("HELP MODAL: PASS")
    print("TOP TOAST: PASS")
    print("ONE-CLICK URL ANALYSIS UI: PASS")
    browser.close()
