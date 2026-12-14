from pathlib import Path
p=Path(r"F:\PROJECTS\VORNEX-SPECTRA\frontend\src\Prospects.tsx")
s=p.read_text(encoding="utf-8")
s=s.replace("onClick={()=>useInsightSuggestion(suggestion)}","onClick={()=>applyInsightSuggestion(suggestion)}")
s=s.replace("const loadList=useCallback(async()=>{", "const selectedId=selected?.id\n  const loadList=useCallback(async()=>{")
s=s.replace("if(selected){const exists=(d.items||[]).find((x:Prospect)=>x.id===selected.id);if(!exists)setSelected(null)}", "if(selectedId){const exists=(d.items||[]).find((x:Prospect)=>x.id===selectedId);if(!exists)setSelected(null)}")
s=s.replace("},[query,filter])", "},[query,filter,selectedId])",1)
p.write_text(s,encoding="utf-8")
print("updated callback and exhaustive dependencies")
