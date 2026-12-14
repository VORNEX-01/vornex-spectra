from pathlib import Path
import re,sys
ROOT=Path(r"F:\PROJECTS\VORNEX-SPECTRA")
env=ROOT/".env"
values={}
if env.exists():
    for line in env.read_text(encoding="utf-8",errors="ignore").splitlines():
        line=line.strip()
        if not line or line.startswith("#") or "=" not in line: continue
        key,value=line.split("=",1)
        values[key.strip()]=value.strip().strip('"').strip("'")
secret=values.get("GEMINI_API_KEY","")
frontend=ROOT/"frontend"
scan_roots=[frontend/"src",frontend/"dist"]
checked=0
for base in scan_roots:
    if not base.exists(): continue
    for path in base.rglob("*"):
        if not path.is_file(): continue
        try: data=path.read_bytes()
        except OSError: continue
        checked+=1
        if b"GEMINI_API_KEY" in data or b"OPENAI_API_KEY" in data or b"ANTHROPIC_API_KEY" in data:
            raise SystemExit(f"Provider key variable name leaked into frontend asset: {path.relative_to(ROOT)}")
        if secret and secret.encode("utf-8") in data:
            raise SystemExit(f"Configured Gemini secret leaked into frontend asset: {path.relative_to(ROOT)}")
gitignore=(ROOT/".gitignore").read_text(encoding="utf-8")
for expected in (".env",".env.*","storage/*","!.env.example","!.env.production.example"):
    if expected not in gitignore:
        raise SystemExit(f"Missing ignore rule: {expected}")
template=(ROOT/".env.production.example").read_text(encoding="utf-8")
if not re.search(r"DJANGO_DEBUG=false",template) or not re.search(r"DB_ENGINE=postgres",template):
    raise SystemExit("Production template is missing fail-closed Django/PostgreSQL defaults.")
if secret and secret in template:
    raise SystemExit("A configured secret was copied into the production template.")
print(f"FRONTEND SECRET BOUNDARY: PASS ({checked} files scanned; no provider key material)")
print("GITIGNORE / PRIVATE STORAGE RULES: PASS")
print("PRODUCTION ENV TEMPLATE: PASS (placeholders only)")
