import os, sys, json, secrets
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
sys.path.insert(0, r"F:\Projects\VORNEX-SPECTRA\backend")
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright

User = get_user_model()
username = "spectra-chat-qa"
password = secrets.token_urlsafe(24)
User.objects.filter(username=username).delete()
user = User.objects.create_user(username=username, password=password)

markdown = """## Markdown rendering QA

A **bold** phrase and a safe link: https://example.com.

- First item
- Second item

| Metric | Value |
|---|---:|
| Uptime | 99.9% |
| Pages | 8 |

~~~python
def audit(url: str) -> bool:
    return url.startswith("https://")
~~~
"""
conversation_id = "00000000-0000-4000-8000-000000000001"
events = (
    "data: " + json.dumps({"type": "delta", "text": markdown}, ensure_ascii=False) + "\n\n"
    + "data: " + json.dumps({"type": "done", "conversation_id": conversation_id, "model": "gemini-3.5-flash-lite"}, ensure_ascii=False) + "\n\n"
)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        context.grant_permissions(["clipboard-read", "clipboard-write"])
        page = context.new_page()
        page.goto("http://127.0.0.1:5173/", wait_until="networkidle")
        if page.locator(".auth-card").count():
            page.locator(".auth-card input").nth(0).fill(username)
            page.locator(".auth-card input").nth(1).fill(password)
            page.locator(".auth-card button[type=submit]").click()
            page.locator(".app-shell").wait_for(timeout=15000)
        page.locator(".model-picker").wait_for(timeout=15000)
        page.locator(".model-picker").click()
        tabs = page.locator(".model-tabs button").all_text_contents()
        assert tabs == ["پیشنهادی", "سریع"], tabs
        page.get_by_text("Gemini 3.8 Flash").wait_for()

        page.locator('input[type="file"]').set_input_files({
            "name": "qa-brief.txt",
            "mimeType": "text/plain",
            "buffer": b"Private QA attachment for model-switch continuity."
        })
        assert page.locator(".send-button").is_enabled()

        page.locator(".model-tabs button").nth(1).click()
        page.get_by_text("Gemini 3.5 Flash Lite").wait_for()
        page.locator(".model-picker").click()
        assert page.locator(".send-button").is_enabled(), "Selected attachment was lost after model switch"

        observed_upload = {"ok": False}
        def mock_stream(route):
            body = route.request.post_data or ""
            observed_upload["ok"] = "qa-brief.txt" in body and "Private QA attachment" in body
            route.fulfill(
                status=200,
                headers={"content-type": "text/event-stream; charset=utf-8", "cache-control": "no-cache"},
                body=events,
            )
        page.route("**/api/ai/chat/stream/", mock_stream)
        page.locator(".composer textarea").fill("Render markdown and include the attached file")
        page.locator(".send-button").click()
        page.locator(".markdown-body h2").wait_for(timeout=15000)
        assert observed_upload["ok"], "Attachment bytes/name were not present in the submitted multipart request"
        assert page.locator(".markdown-body strong").inner_text() == "bold"
        assert page.locator(".markdown-table-wrap table").count() == 1
        assert page.locator(".markdown-code").count() == 1
        page.locator(".markdown-code-head button").click()
        page.wait_for_function("() => document.querySelector('.markdown-code-head button')?.textContent === 'کپی شد'")
        page.locator(".message-actions button").click()
        page.wait_for_function("() => document.querySelector('.message-actions button')?.textContent === 'کپی شد'")
        print("MODEL CATALOG / TWO VERIFIED MODELS: PASS")
        print("ATTACHMENT RETAINED ACROSS MODEL SWITCH: PASS")
        print("MULTIPART ATTACHMENT INCLUDED IN REQUEST: PASS")
        print("MOCKED STREAM UI / MARKDOWN / TABLE / CODE: PASS")
        print("CODE COPY + ANSWER COPY: PASS")
        browser.close()
finally:
    user.delete()
    print("TEMP USER CLEANUP: PASS")
