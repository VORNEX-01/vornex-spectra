from django.http import JsonResponse
from django.utils import timezone
from core.ai.router import AIRouter


def health(request):
    ai_status = AIRouter().status()
    configured = any(
        item.get("configured", False)
        for item in ai_status.get("providers", {}).values()
    )
    return JsonResponse({
        "status": "ok",
        "service": "vornex-spectra-api",
        "timestamp": timezone.now().isoformat(),
        "ai_provider_configured": configured,
    })
