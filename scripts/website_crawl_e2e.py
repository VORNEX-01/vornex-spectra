import json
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
        def cap_qa_crawl(route):
            payload = route.request.post_data_json
            payload["max_pages"] = 2
            route.continue_(post_data=json.dumps(payload))
        page.route("**/api/audits/crawl/", cap_qa_crawl)
        page.get_by_role("button",name="مشتریان بالقوه").click()
        page.get_by_role("button",name="افزودن مشتری").click()
        fields=page.locator(".prospect-form input")
        fields.nth(0).fill("SPECTRA Crawl Multi-page QA")
        fields.nth(1).fill("https://www.python.org/")
        with page.expect_response(lambda r:r.url.endswith("/api/prospects/") and r.request.method=="POST") as created_response:
            page.get_by_role("button",name="ذخیره پرونده").click()
        created=created_response.value
        assert created.status==201, created.status
        prospect_id=created.json()["id"]
        page.get_by_role("heading",name="SPECTRA Crawl Multi-page QA").wait_for()
        page.get_by_role("button",name="بازرسی سایت",exact=True).click()
        with page.expect_response(lambda r:r.url.endswith("/api/audits/crawl/") and r.request.method=="POST",timeout=60000) as crawl_response:
            page.get_by_role("button",name="خزش محدود تا ۸ صفحه").click()
        response=crawl_response.value
        assert response.status==201, response.status
        payload=response.json()
        audit_id=payload["id"]
        crawl=payload["result"]["crawl"]
        assert payload["result"].get("page_summaries")
        assert isinstance(payload["result"]["page_summaries"][0].get("headings", []), list)
        assert payload["status"]=="completed"
        assert crawl["pages_inspected"]>=2
        assert crawl["pages_inspected"]<=8
        assert payload["screenshot_available"] is True
        page.get_by_role("heading",name="صفحات بررسی‌شده").wait_for(timeout=10000)
        print("UI CRAWL: PASS")
        print("pages:",crawl["pages_inspected"],"broken:",len(crawl["broken_links"]),"discovered:",crawl["internal_links_discovered"])
        print("scope:",payload["result"]["scope"])
    finally:
        if audit_id:
            response=page.request.delete("http://127.0.0.1:8000/api/audits/"+audit_id+"/")
            print("AUDIT CLEANUP:",response.status)
        if prospect_id:
            response=page.request.delete("http://127.0.0.1:8000/api/prospects/"+prospect_id+"/")
            print("PROSPECT CLEANUP:",response.status)
        browser.close()
