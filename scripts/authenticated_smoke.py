import os, sys, uuid, json
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(r"F:\PROJECTS\VORNEX-SPECTRA")
sys.path.insert(0, str(root / "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.contrib.auth import get_user_model

username = "spectra-smoke-" + uuid.uuid4().hex[:10]
password = uuid.uuid4().hex + "Aa9!"
user = get_user_model().objects.create_user(username=username, password=password)
result = {}
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        response = page.goto("http://127.0.0.1:5173/", wait_until="networkidle", timeout=30000)
        page.locator('.auth-card input[autocomplete="username"]').fill(username)
        page.locator('.auth-card input[autocomplete="current-password"]').fill(password)
        page.locator('.auth-card button[type="submit"]').click()
        page.locator(".app-shell").wait_for(timeout=15000)
        page.wait_for_timeout(1200)
        state = page.evaluate("""async () => {
          const [models, prospects, session] = await Promise.all([
            fetch('/api/ai/models/').then(async r => ({status:r.status, body:await r.json()})),
            fetch('/api/prospects/').then(async r => ({status:r.status, body:await r.json()})),
            fetch('/api/auth/session/').then(async r => ({status:r.status, body:await r.json()}))
          ]);
          return {models, prospects, session};
        }""")
        result = {
            "initial_http": response.status if response else None,
            "authenticated_shell": page.locator(".app-shell").count() == 1,
            "models_http": state["models"]["status"],
            "models_default": state["models"]["body"].get("default_model"),
            "models_count": len(state["models"]["body"].get("models", [])),
            "prospects_http": state["prospects"]["status"],
            "session_authenticated": state["session"]["body"].get("authenticated"),
            "session_username_matches": state["session"]["body"].get("username") == username,
            "browser_errors_before_logout": list(errors),
        }
        page.locator(".logout-button").click()
        page.locator(".auth-screen").wait_for(timeout=10000)
        result["logout_returns_to_login"] = page.locator(".auth-screen").count() == 1
        result["browser_errors_after_logout"] = list(errors)
        assert result["initial_http"] == 200
        assert result["authenticated_shell"]
        assert result["models_http"] == 200 and result["models_count"] >= 1
        assert result["prospects_http"] == 200
        assert result["session_authenticated"] and result["session_username_matches"]
        assert result["logout_returns_to_login"]
        assert not errors, errors
        browser.close()
    print(json.dumps(result, ensure_ascii=False, indent=2))
finally:
    user.delete()
    print("Temporary smoke-test owner removed.")
