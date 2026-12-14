from pathlib import Path
root=Path(r"F:\PROJECTS\VORNEX-SPECTRA")
for rel in ["PROJECT_STATUS.md","docs/ARCHITECTURE.md","docs/PRODUCT_CHARTER.md"]:
    p=root/rel
    b=p.read_bytes()
    b=b.replace(b"77 tests passed",b"78 tests passed")
    b=b.replace(b"77 core tests",b"78 core tests")
    p.write_bytes(b)
status=root/"PROJECT_STATUS.md"
note = r'''

## CSV identity matching QA refinement (verified 2026-12-13)

- Added a regression test confirming that LinkedIn profile URLs are normalized across host variants, path casing, trailing slashes, and tracking query parameters before duplicate matching.
- Full core suite now passes 78 tests. Django check and migration drift checks are clean; frontend production build passes.
'''
if b"## CSV identity matching QA refinement" not in status.read_bytes():
    with status.open("ab") as f: f.write(note.encode("utf-8"))
arch=root/"docs"/"ARCHITECTURE.md"
note2 = r'''

CSV duplicate matching additionally normalizes LinkedIn profile URL host variants, path casing, trailing slashes, and tracking query parameters. Regression coverage is included in the 78-test core suite.
'''
if b"CSV duplicate matching additionally normalizes LinkedIn" not in arch.read_bytes():
    with arch.open("ab") as f: f.write(note2.encode("utf-8"))
for name in ["add_linkedin_duplicate_test.py"]:
    path=root/"scripts"/name
    if path.exists(): path.unlink()
print("Updated documentation to 78 tests and removed the temporary test helper.")
