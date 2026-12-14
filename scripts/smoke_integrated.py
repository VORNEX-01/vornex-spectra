from playwright.sync_api import sync_playwright
import json
base="http://127.0.0.1:5173"
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={"width":1440,"height":1000})
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    response=page.goto(base,wait_until="networkidle",timeout=30000)
    page.wait_for_timeout(500)
    session=page.request.get(base+"/api/auth/session/")
    health=page.request.get(base+"/api/health/")
    result={"frontend_http":response.status if response else None,"title":page.title(),"session_http":session.status,"session":session.json(),"health_http":health.status,"health":health.json(),"login_visible":page.get_by_role("heading",name="ورود به SPECTRA").count()==1,"errors":errors}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    assert result["frontend_http"]==200 and result["session_http"]==200 and result["health_http"]==200 and result["login_visible"] and not errors
    browser.close()
