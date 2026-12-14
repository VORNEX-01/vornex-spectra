from playwright.sync_api import sync_playwright
import os, sys, secrets, atexit
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, r'F:\Projects\VORNEX-SPECTRA\backend')
import django
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
qa_username = 'spectra-website-qa-' + secrets.token_hex(4)
qa_password = secrets.token_urlsafe(24)
qa_user = User.objects.create_user(username=qa_username, password=qa_password)
atexit.register(lambda: (User.objects.filter(username=qa_username).delete(), print("TEMP USER CLEANUP: PASS")))
base="http://127.0.0.1:5173"
prospect_id=None
audit_id=None
with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge",headless=True)
    page=browser.new_page(viewport={"width":1440,"height":1000})
    try:
        page.goto(base,wait_until="networkidle",timeout=30000)
        if page.locator(".auth-card").count():
            page.locator(".auth-card input").nth(0).fill(qa_username)
            page.locator(".auth-card input").nth(1).fill(qa_password)
            page.locator(".auth-card button[type=submit]").click()
            page.locator(".app-shell").wait_for(timeout=15000)
        page.get_by_role("button",name="مشتریان بالقوه").click()
        page.get_by_role("button",name="افزودن مشتری").click()
        fields=page.locator(".prospect-form input")
        fields.nth(0).fill("SPECTRA Website Audit QA")
        fields.nth(1).fill("https://example.com/")
        with page.expect_response(lambda r:r.url.endswith("/api/prospects/") and r.request.method=="POST") as created_response:
            page.get_by_role("button",name="ذخیره پرونده").click()
        created=created_response.value
        assert created.status==201, created.status
        prospect_id=created.json()["id"]
        page.get_by_role("heading",name="SPECTRA Website Audit QA").wait_for()
        page.get_by_role("button",name="بازرسی سایت",exact=True).click()
        with page.expect_response(lambda r:r.url.endswith("/api/audits/") and r.request.method=="POST",timeout=60000) as audit_response:
            page.get_by_role("button",name="شروع بررسی غیرفعال").click()
        audit=audit_response.value
        assert audit.status==201, audit.status
        payload=audit.json()
        audit_id=payload["id"]
        content_summary = payload["result"]["page_data"].get("content_summary", {})
        assert isinstance(content_summary.get("headings", []), list)
        assert isinstance(content_summary.get("paragraphs", []), list)
        assert isinstance(content_summary.get("calls_to_action", []), list)
        assert payload["status"]=="completed"
        assert payload["http_status"]==200
        assert payload["screenshot_available"] is True
        page.get_by_text("Example Domain").last.wait_for(timeout=10000)
        assert page.locator(".prospect-audit-metrics").is_visible()
        focus = payload["result"]["page_data"]["keyboard_focus"]
        assert focus["candidate_count"] >= focus["focused_count"] >= 0
        assert len(focus["sequence"]) == focus["focused_count"]
        assert page.get_by_text("ترتیب فوکوس صفحه‌کلید (Tab)").is_visible()
        assert page.locator(".prospect-crawl-summary .prospect-data-card").count() >= focus["focused_count"]
        screenshot_link=page.get_by_role("link",name="مشاهده تصویر ثبت‌شده")
        assert screenshot_link.count()==1
        export_links = page.locator(".prospect-audit-actions a")
        assert export_links.count() == 3
        for export_format in ("html", "md", "json"):
            export_response = page.request.get(base + f"/api/audits/{audit_id}/export/?format={export_format}")
            assert export_response.status == 200, (export_format, export_response.status)
            assert export_response.headers.get("content-disposition", "").endswith(f".{export_format}\"")
        screenshot_response=page.request.get(base+screenshot_link.get_attribute("href"))
        assert screenshot_response.status==200
        assert screenshot_response.headers.get("content-type","").startswith("image/png")
        page.reload(wait_until="networkidle")
        page.get_by_role("button",name="مشتریان بالقوه").click()
        page.locator(".prospect-item").filter(has_text="SPECTRA Website Audit QA").click()
        page.get_by_role("button",name="بازرسی سایت",exact=True).click()
        page.get_by_text("گزارش‌های قبلی").wait_for()
        page.locator(".prospect-audit-history button").first.click()
        page.get_by_text("Example Domain").last.wait_for()
        print("UI WEBSITE AUDIT: PASS")
        print("PRIVATE SCREENSHOT VIEW: PASS")
        print("PERSISTENT AUDIT HISTORY: PASS")
        print("HTTP:",payload["http_status"],"findings:",len(payload["result"]["findings"]),"screenshot:",payload["screenshot_available"])
    finally:
        if audit_id:
            response=page.request.delete("http://127.0.0.1:8000/api/audits/"+audit_id+"/")
            print("AUDIT CLEANUP:",response.status)
        if prospect_id:
            response=page.request.delete("http://127.0.0.1:8000/api/prospects/"+prospect_id+"/")
            print("PROSPECT CLEANUP:",response.status)
        browser.close()
