import urllib.request
for port in (5173,4173,8000):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health/", timeout=3) as r:
            print(port, r.status, r.read(250).decode("utf-8","replace"))
    except Exception as e:
        print(port, type(e).__name__, str(e)[:160])
