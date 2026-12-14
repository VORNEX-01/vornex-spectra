from playwright.sync_api import sync_playwright
import json

base = "http://127.0.0.1:4173"
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    results = []
    for name, viewport in [
        ("desktop", {"width": 1440, "height": 1000}),
        ("mobile", {"width": 390, "height": 844}),
    ]:
        page = browser.new_page(viewport=viewport)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        response = page.goto(base, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(500)
        body = page.locator("body").inner_text()
        result = {
            "viewport": name,
            "http": response.status if response else None,
            "title": page.title(),
            "root_children": page.locator("#root > *").count(),
            "has_login": "ورود به SPECTRA" in body,
            "has_private_workspace": "PRIVATE OWNER WORKSPACE" in body,
            "page_errors": errors,
            "body_preview": body[:450],
        }
        page.screenshot(path=f"storage/recovery/frontend-{name}-20261214.png", full_page=True)
        assert response and response.status == 200
        assert result["root_children"] > 0
        assert result["has_login"] or result["has_private_workspace"]
        assert not errors, errors
        results.append(result)
        page.close()
    print(json.dumps(results, ensure_ascii=False, indent=2))
    browser.close()
