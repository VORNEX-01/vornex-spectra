import json

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from core.models import OwnerProfile


DEFAULT_PROFILE = {
    "brand_name": "VORNEX",
    "services": [
        "Company and personal websites",
        "Full-stack web applications (Django + React)",
        "E-commerce websites and online stores",
        "Custom admin panels and business dashboards",
        "Debugging and bug fixing",
        "Website maintenance and technical support",
        "Performance optimization",
        "Responsive and mobile UI improvements",
        "UI/UX refinement and frontend implementation",
        "REST API development and third-party integrations",
        "Technical SEO improvements",
        "Deployment and production configuration"
    ],
    "technical_stack": [
        "HTML",
        "CSS",
        "JavaScript",
        "Python",
        "Django",
        "Django REST Framework",
        "React",
        "TypeScript",
        "PostgreSQL",
        "REST APIs",
        "Playwright",
        "Git"
    ],
    "preferred_work": [
        "Complete company website builds",
        "E-commerce projects",
        "Custom dashboards and internal tools",
        "Website debugging and maintenance"
    ],
    "target_markets": [
        "International clients"
    ],
    "positioning": "",
    "outreach_language": "en",
    "translation_language": "fa",
    "communication_style": "Professional, concise, specific, evidence-based",
    "do_not_claim": [
        "Do not claim unverified results or capabilities",
        "Do not send outreach without owner approval"
    ]
}


def _error(code, status=400):
    return JsonResponse({"error": code}, status=status)


def _serialize(profile, *, exists=True):
    return {
        "exists": exists,
        "brand_name": profile.brand_name,
        "services": profile.services,
        "technical_stack": profile.technical_stack,
        "preferred_work": profile.preferred_work,
        "target_markets": profile.target_markets,
        "positioning": profile.positioning,
        "outreach_language": profile.outreach_language,
        "translation_language": profile.translation_language,
        "communication_style": profile.communication_style,
        "do_not_claim": profile.do_not_claim,
        "confirmed": profile.is_confirmed,
        "confirmed_at": profile.confirmed_at.isoformat() if profile.confirmed_at else None,
        "updated_at": profile.updated_at.isoformat() if exists else None,
    }


def _validate_list(data, key, *, max_items=20, max_length=160):
    value = data.get(key)
    if not isinstance(value, list) or len(value) > max_items:
        return None
    cleaned = []
    for item in value:
        if not isinstance(item, str):
            return None
        item = item.strip()
        if not item or len(item) > max_length:
            return None
        cleaned.append(item)
    return cleaned


@require_http_methods(["GET", "PUT"])
def owner_profile(request):
    if not request.user.is_authenticated:
        return _error("authentication_required", 401)

    profile = OwnerProfile.objects.filter(owner=request.user).first()

    if request.method == "GET":
        if profile is None:
            payload = dict(DEFAULT_PROFILE)
            payload.update({
                "exists": False,
                "confirmed": False,
                "confirmed_at": None,
                "updated_at": None,
            })
            return JsonResponse(payload)
        return JsonResponse(_serialize(profile))

    try:
        data = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        return _error("invalid_json")
    if not isinstance(data, dict):
        return _error("invalid_json")

    if profile is None:
        profile = OwnerProfile(owner=request.user)

    text_limits = {
        "brand_name": 100,
        "positioning": 2000,
        "communication_style": 120,
    }
    for key, limit in text_limits.items():
        if key in data:
            value = data[key]
            if not isinstance(value, str) or len(value.strip()) > limit:
                return _error(f"{key}_invalid")
            if key == "brand_name" and not value.strip():
                return _error("brand_name_required")
            setattr(profile, key, value.strip())

    for key in ("services", "technical_stack", "preferred_work", "target_markets", "do_not_claim"):
        if key in data:
            value = _validate_list(data, key)
            if value is None:
                return _error(f"{key}_invalid")
            setattr(profile, key, value)

    if "outreach_language" in data:
        if data["outreach_language"] not in {"en", "fa"}:
            return _error("outreach_language_invalid")
        profile.outreach_language = data["outreach_language"]

    if "translation_language" in data:
        if data["translation_language"] not in {"fa", "en", "none"}:
            return _error("translation_language_invalid")
        profile.translation_language = data["translation_language"]

    confirm = data.get("confirm_profile", False)
    if not isinstance(confirm, bool):
        return _error("confirm_profile_invalid")
    profile.confirmed_at = timezone.now() if confirm else None

    try:
        profile.full_clean()
    except ValidationError as exc:
        return _error(exc.message_dict if hasattr(exc, 'message_dict') else exc.messages)
    profile.save()
    return JsonResponse(_serialize(profile), status=200)


if settings.DEBUG:
    owner_profile = csrf_exempt(owner_profile)
