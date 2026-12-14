import os, sys, secrets, atexit
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, r'F:\Projects\VORNEX-SPECTRA\backend')
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
import json
User=get_user_model()
qa_username='spectra-prospects-qa'
qa_password=secrets.token_urlsafe(24)
User.objects.filter(username=qa_username).delete()
qa_user=User.objects.create_user(username=qa_username,password=qa_password)
atexit.register(lambda: (User.objects.filter(username=qa_username).delete(), print("TEMP USER CLEANUP: PASS")))
base="http://127.0.0.1:5173"
prospect_id=None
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
        fields.nth(0).fill("SPECTRA QA Temporary")
        fields.nth(1).fill("https://example.com")
        with page.expect_response(lambda r: r.url.endswith("/api/prospects/") and r.request.method=="POST") as created_response:
            page.get_by_role("button",name="ذخیره پرونده").click()
        created=created_response.value
        assert created.status==201, created.status
        prospect_id=created.json()["id"]
        page.get_by_role("heading",name="SPECTRA QA Temporary").wait_for()
        print("CREATE: PASS")
        page.get_by_role("button",name="شواهد",exact=True).click()
        ev_inputs=page.locator(".prospect-inline-form input")
        ev_inputs.nth(0).fill("Homepage QA observation")
        ev_inputs.nth(1).fill("https://example.com/")
        source_button = page.locator(".prospect-open-source")
        assert source_button.is_enabled()
        with page.context.expect_page() as source_popup:
            source_button.click()
        opened_source = source_popup.value
        assert opened_source.url.startswith("https://example.com/")
        opened_source.close()
        ev_inputs.nth(1).fill("javascript:alert(1)")
        assert source_button.is_disabled()
        ev_inputs.nth(1).fill("https://example.com/")
        page.locator(".prospect-inline-form select").nth(1).select_option("company_website")
        page.locator(".prospect-inline-form textarea").first.fill("Public homepage loaded successfully during QA.")
        with page.expect_response(lambda r: r.url.endswith("/evidence/") and r.request.method=="POST") as ev_response:
            page.get_by_role("button",name="ثبت مدرک").click()
        assert ev_response.value.status==201
        assert ev_response.value.json()["verified"] is False
        page.get_by_text("Homepage QA observation").wait_for()
        page.get_by_text("نوع منبع: وب‌سایت رسمی شرکت").wait_for()
        print("EVIDENCE: PASS")
        page.locator(".prospect-tabs button").nth(2).click()
        evidence_id = ev_response.value.json()["id"]
        page.route("**/insights/suggest/", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps({
                "suggestions": [{
                    "title": "QA insight: ecommerce services",
                    "category": "products_services",
                    "content": "The captured notes confirm a successful public homepage review.",
                    "evidence_id": evidence_id,
                    "evidence_title": "Homepage QA observation",
                    "source_url": "https://example.com/",
                    "source_type": "company_website",
                    "supporting_quote": "Public homepage loaded successfully during QA.",
                    "confidence": "0.75",
                    "state": "hypothesis",
                    "status": "draft",
                    "fingerprint": "a" * 64,
                    "review_status": "pending",
                }],
                "run_id": "00000000-0000-0000-0000-000000000001",
                "suggestion_count": 1,
                "persisted": False,
                "provider": "gemini",
                "model": "gemini-3.8-flash",
                "duration_ms": 420,
                "input_tokens": 110,
                "output_tokens": 42,
                "total_tokens": 152,
                "candidate_count": 1,
                "grounded_count": 1,
                "quote_grounded_count": 1,
                "quote_grounding_rate": 1.0,
                "reviewed_count": 0,
                "accepted_count": 0,
                "rejected_count": 0,
                "rejected_unsupported": 0,
            }),
        ))
        page.route("**/review/", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps({
                "run_id": "00000000-0000-0000-0000-000000000001",
                "fingerprint": "a" * 64,
                "decision": "accepted",
                "reviewed_count": 1,
                "accepted_count": 1,
                "rejected_count": 0,
                "acceptance_rate": 1.0,
            }),
        ))
        page.on("dialog", lambda dialog: dialog.accept())
        page.locator(".prospect-ai-evidence-option input").first.check()
        page.locator(".prospect-ai-suggest").click()
        page.locator(".prospect-ai-suggestion").wait_for()
        page.get_by_text("gemini-3.8-flash").wait_for()
        assert "420ms" in page.locator(".prospect-ai-meta").inner_text()
        assert "152" in page.locator(".prospect-ai-meta").inner_text()
        assert "100%" in page.locator(".prospect-ai-meta").inner_text()
        page.locator(".prospect-ai-review-actions button").first.click()
        page.wait_for_function(
            "() => document.querySelector('.prospect-ai-meta')?.textContent?.includes('1 تأیید')",
            timeout=10000,
        )
        assert "کیفیت تأیید شد" in page.locator(".prospect-ai-review-actions").inner_text()
        page.locator(".prospect-ai-use").click()
        intelligence_form = page.locator(".prospect-inline-form").first
        assert intelligence_form.locator("input").nth(0).input_value() == "QA insight: ecommerce services"
        with page.expect_response(lambda r: r.url.endswith("/insights/") and r.request.method=="POST") as insight_response:
            intelligence_form.locator("button.prospect-primary").click()
        assert insight_response.value.status==201, insight_response.value.status
        page.get_by_text("QA insight: ecommerce services").wait_for()
        print("COMPANY INTELLIGENCE AI DRAFT + METRICS + REVIEW: PASS")
        page.get_by_role("button",name="یافته‌ها",exact=True).click()
        finding_inputs=page.locator(".prospect-inline-form input")
        finding_inputs.nth(0).fill("QA finding")
        finding_inputs.nth(1).fill("website")
        page.locator(".prospect-inline-form textarea").first.fill("A test observation, not a production audit.")
        with page.expect_response(lambda r: r.url.endswith("/findings/") and r.request.method=="POST") as finding_response:
            page.get_by_role("button",name="ثبت یافته").click()
        assert finding_response.value.status==201
        page.get_by_text("QA finding").wait_for()
        print("FINDING: PASS")
        page.get_by_role("button",name="پیام‌ها",exact=True).click()
        page.locator(".prospect-inline-form textarea").first.fill("Hello, this is a temporary QA draft.")
        with page.expect_response(lambda r: r.url.endswith("/outreach/") and r.request.method=="POST") as draft_response:
            page.get_by_role("button",name="ذخیره پیش‌نویس").click()
        assert draft_response.value.status==201
        page.get_by_text("Hello, this is a temporary QA draft.").wait_for()
        print("OUTREACH DRAFT: PASS")
        page.get_by_role("button",name="فعالیت",exact=True).click()
        page.locator(".prospect-inline-form textarea").first.fill("Temporary QA interaction.")
        with page.expect_response(lambda r: r.url.endswith("/interactions/") and r.request.method=="POST") as interaction_response:
            page.get_by_role("button",name="ثبت تعامل").click()
        assert interaction_response.value.status==201
        page.get_by_text("Temporary QA interaction.").wait_for()
        print("INTERACTION: PASS")
        page.locator(".prospect-inline-form textarea").nth(1).fill("Temporary QA outcome.")
        with page.expect_response(lambda r: r.url.endswith("/outcomes/") and r.request.method=="POST") as outcome_response:
            page.get_by_role("button",name="ثبت نتیجه").click()
        assert outcome_response.value.status==201
        page.get_by_text("Temporary QA outcome.").wait_for()

        print("OUTCOME: PASS")
        page.locator(".prospect-tabs button").first.click()
        with page.expect_response(lambda r: r.url.endswith("/score/") and r.request.method=="POST") as score_response:
            page.locator(".prospect-record-meta button").click()
        assert score_response.value.status==200, score_response.value.status
        score_payload=score_response.value.json()
        assert score_payload["score"] is not None
        assert score_payload["methodology_version"]=="1.0"
        page.locator(".prospect-score-breakdown").wait_for()
        assert "فرصت فنی وب‌سایت" in page.locator(".prospect-score-breakdown").inner_text()
        assert "پیش‌بینی فروش نیست" in page.locator(".prospect-score-breakdown").inner_text()
        print("OPPORTUNITY SCORE + BREAKDOWN: PASS", score_payload["score"])

        empty_response=page.request.post(base+"/api/prospects/", data={
            "company_name":"SPECTRA QA Empty Score",
        })
        assert empty_response.status==201
        empty_id=empty_response.json()["id"]
        insufficient=page.request.post(base+"/api/prospects/"+empty_id+"/score/")
        assert insufficient.status==422, insufficient.status
        assert insufficient.json()["status"]=="insufficient_data"
        page.request.delete(base+"/api/prospects/"+empty_id+"/")
        print("INSUFFICIENT DATA GUARD: PASS")

    finally:
        if prospect_id:
            response=page.request.delete(base+"/api/prospects/"+prospect_id+"/")
            print("CLEANUP:",response.status)
        browser.close()
