from django.test import Client
from core.models import WebsiteAudit, Conversation, ChatMessage
from django.conf import settings
assert settings.DEBUG
c=Client(HTTP_HOST="localhost")
a=WebsiteAudit.objects.create(submitted_url="https://example.com/",final_url="https://example.com/",status="completed",result={"findings":[{"title":"test evidence"}],"ai_analysis":{"opportunities":[]}})
r=c.post("/api/ai/conversations/from-audit/",data={"audit_id":str(a.id),"summary":"# Ø®Ù„Ø§ØµÙ‡ ØªØ³Øª\nØ§ÛŒÙ† Ø³Ø§ÛŒØª Ø±Ø§ Ø¨Ø±Ø±Ø³ÛŒ Ú©Ø±Ø¯ÛŒÙ….","model":"gemini-3.8-flash"},content_type="application/json")
assert r.status_code==200,(r.status_code,r.content[:500])
data=r.json(); conv=Conversation.objects.get(id=data["conversation_id"])
assert "test evidence" in conv.context_summary
assert conv.messages.count()==1 and conv.messages.first().content.startswith("# Ø®Ù„Ø§ØµÙ‡")
a.refresh_from_db(); assert a.result["conversation_id"]==str(conv.id)
r=c.delete("/api/audits/",data='{"ids":["'+str(a.id)+'"]}',content_type="application/json")
assert r.status_code==200,(r.status_code,r.content[:500])
assert r.json()["deleted"]==1 and not WebsiteAudit.objects.filter(id=a.id).exists()
assert not Conversation.objects.filter(id=conv.id).exists() is False
# cleanup only test conversation
conv.delete()
print("AUDIT_CONVERSATION_AND_BULK_DELETE_PASS")

