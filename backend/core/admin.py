from django.contrib import admin
from .models import (
    Conversation, ChatMessage, ChatAttachment, Prospect, ProspectEvidence,
    ProspectFinding, ProspectInsight, OutreachDraft, ProspectInteraction, ProspectOutcome, WebsiteAudit, ProspectInsightSuggestionRun, ProspectInsightSuggestionReview, StrategyMemory, OwnerProfile,
)


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ("role", "content", "provider", "model", "created_at")
    can_delete = False


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "selected_model", "updated_at")
    search_fields = ("title",)
    inlines = (ChatMessageInline,)


class EvidenceInline(admin.TabularInline):
    model = ProspectEvidence
    extra = 0


class FindingInline(admin.TabularInline):
    model = ProspectFinding
    extra = 0


@admin.register(Prospect)
class ProspectAdmin(admin.ModelAdmin):
    list_display = ("company_name", "domain", "status", "opportunity_score", "owner", "updated_at")
    list_filter = ("status",)
    search_fields = ("company_name", "domain", "contact_name")
    inlines = (EvidenceInline, FindingInline)


@admin.register(OutreachDraft)
class OutreachDraftAdmin(admin.ModelAdmin):
    list_display = ("prospect", "channel", "language", "status", "updated_at")
    list_filter = ("status", "channel")


admin.site.register(ChatAttachment)
admin.site.register(ProspectInteraction)
admin.site.register(ProspectOutcome)

admin.site.register(WebsiteAudit)

admin.site.register(ProspectInsight)

admin.site.register(ProspectInsightSuggestionRun)
admin.site.register(ProspectInsightSuggestionReview)

admin.site.register(StrategyMemory)

admin.site.register(OwnerProfile)
