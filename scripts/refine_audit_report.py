from pathlib import Path
p=Path('frontend/src/App.tsx')
s=p.read_text(encoding='utf-8-sig')
imp="import { buildAuditMarkdown } from './auditReport'"
if imp not in s:
    anchor="import './Identity.css'"
    if anchor not in s: raise SystemExit('Identity.css import anchor not found')
    s=s.replace(anchor,anchor+'\n'+imp,1)
a=s.index("const nl=String.fromCharCode(10);const fieldLabels",s.index("const analyzeLink="))
b=s.index("setPrompt('');setQuickUrl('');notify(",a)
s=s[:a]+"const lines=buildAuditMarkdown(audit,report);setMessages(v=>[...v,{id:crypto.randomUUID(),role:'user',text:'تحلیل وب‌سایت: '+target},{id:crypto.randomUUID(),role:'assistant',text:lines,model:report.model}]);"+s[b:]
a=s.index("const result=d.result||{},ai=result.ai_analysis;const nl=String.fromCharCode(10);",s.index("const reopenAudit="))
b=s.index("setAuditHistoryOpen(false)",a)
s=s[:a]+"const result=d.result||{},ai=result.ai_analysis;const lines=buildAuditMarkdown(d,ai||{});setWorkspace('chat');setMessages(v=>[...v,{id:crypto.randomUUID(),role:'assistant',text:lines,model:ai?.model}]);"+s[b:]
p.write_text(s,encoding='utf-8')
print('updated both report render paths')
