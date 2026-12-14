from pathlib import Path
p=Path(r"F:\PROJECTS\VORNEX-SPECTRA\frontend\src")
for name in ("App.tsx","Prospects.tsx"):
    f=p/name
    s=f.read_text(encoding="utf-8")
    if name=="App.tsx":
        s=s.replace("const useStarter=(text:string)=>", "const applyStarter=(text:string)=>")
        s=s.replace("onClick={()=>useStarter(desc)}", "onClick={()=>applyStarter(desc)}")
    else:
        s=s.replace("const useInsightSuggestion=(suggestion:InsightSuggestion)=>", "const applyInsightSuggestion=(suggestion:InsightSuggestion)=>")
        s=s.replace("onClick={()=>useInsightSuggestion(s)}", "onClick={()=>applyInsightSuggestion(s)}")
    f.write_text(s,encoding="utf-8")
    print(name, "updated")
