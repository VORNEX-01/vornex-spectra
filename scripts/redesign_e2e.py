import os, sys, secrets, atexit
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
sys.path.insert(0, r"F:\Projects\VORNEX-SPECTRA\backend")
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright

User = get_user_model()
username = "spectra-redesign-qa"
password = secrets.token_urlsafe(24)
User.objects.filter(username=username).delete()
User.objects.create_user(username=username, password=password)
atexit.register(lambda: (User.objects.filter(username=username).delete(), print("TEMP USER CLEANUP: PASS")))

base = "http://127.0.0.1:5173"
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 760})
    page.goto(base, wait_until="networkidle")
    if page.locator(".auth-card").count():
        page.locator(".auth-card input").nth(0).fill(username)
        page.locator(".auth-card input").nth(1).fill(password)
        page.locator(".auth-card button[type=submit]").click()
        page.locator(".app-shell").wait_for(timeout=15000)

    # Strategy workspace must own a real, scrollable viewport.
    page.locator("button.nav-active").nth(2).click()
    scroll = page.locator(".workspace-scroll")
    scroll.wait_for(timeout=15000)
    page.locator(".owner-profile-section").wait_for(timeout=15000)
    dimensions = scroll.evaluate("(el) => ({height:el.clientHeight, content:el.scrollHeight, overflow:getComputedStyle(el).overflowY})")
    assert dimensions["overflow"] in ("auto", "scroll"), dimensions
    assert dimensions["content"] > dimensions["height"], dimensions
    moved = scroll.evaluate("(el) => {el.scrollTop=el.scrollHeight; return el.scrollTop}")
    assert moved > 0, moved
    print("STRATEGY WORKSPACE SCROLL: PASS", dimensions)

    # Enter must create a real line break and preserve it in the controlled field.
    section = page.locator(".owner-profile-section")
    services = section.locator(".strategy-form textarea").nth(0)
    original = services.input_value()
    services.fill(original + "\nQA newline parsing verification")
    assert "QA newline parsing verification" in services.input_value()
    assert "\n" in services.input_value()
    positioning = section.locator(".strategy-form textarea").nth(4)
    positioning.fill("Evidence-led full-stack websites for international businesses.")
    with page.expect_response(lambda r: r.url.endswith("/api/owner-profile/") and r.request.method == "PUT") as saved:
        section.locator(".strategy-save").click()
    assert saved.value.status == 200, saved.value.status
    payload = saved.value.json()
    assert payload["confirmed"] is True
    assert "QA newline parsing verification" in payload["services"]
    print("PROFILE MULTILINE ENTER + NEW ITEM SAVE: PASS")

    page.reload(wait_until="networkidle")
    page.locator("button.nav-active").nth(2).click()
    section = page.locator(".owner-profile-section")
    section.wait_for(timeout=15000)
    page.wait_for_function("() => document.querySelector('.owner-profile-section .strategy-form textarea')?.value.includes('QA newline parsing verification')", timeout=15000)
    assert "QA newline parsing verification" in section.locator(".strategy-form textarea").nth(0).input_value()
    print("PROFILE MULTILINE RELOAD PERSISTENCE: PASS")

    # CRM must use the same scrollable workspace shell.
    page.locator("button.nav-active").nth(1).click()
    crm_scroll = page.locator(".workspace-scroll")
    crm_scroll.wait_for(timeout=15000)
    crm_dims = crm_scroll.evaluate("(el) => ({height:el.clientHeight, content:el.scrollHeight, overflow:getComputedStyle(el).overflowY})")
    assert crm_dims["overflow"] in ("auto", "scroll"), crm_dims
    assert crm_dims["content"] > crm_dims["height"], crm_dims
    assert crm_scroll.evaluate("(el) => {el.scrollTop=el.scrollHeight; return el.scrollTop}") > 0
    print("PROSPECTS WORKSPACE SCROLL: PASS", crm_dims)

    # Confirm the compact connection label.
    assert page.locator(".top-status").inner_text().strip().startswith("متصل")
    print("TOP STATUS LABEL: PASS")
    browser.close()
