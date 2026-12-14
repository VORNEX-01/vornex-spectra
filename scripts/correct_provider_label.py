from pathlib import Path
p=Path(r"F:\PROJECTS\VORNEX-SPECTRA\frontend\src\App.tsx")
s=p.read_text(encoding="utf-8")
s=s.replace("OpenAI A· GPT-6 Luna", "OpenAI · GPT-6")
p.write_text(s,encoding="utf-8")
print("Updated unavailable-provider label to OpenAI · GPT-6.")
