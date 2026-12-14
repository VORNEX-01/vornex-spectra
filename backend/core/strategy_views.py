import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from core.models import Prospect, ProspectOutcome, ProspectInteraction, StrategyMemory


def _owner_filter(request):
    return {"owner": request.user if request.user.is_authenticated else None}


def _auth_required(request):
    return not settings.DEBUG and not request.user.is_authenticated


def _error(value, status=400):
    return JsonResponse({"error": value}, status=status)


def _serialize(item):
    return {
        "id": str(item.id), "kind": item.kind, "title": item.title,
        "channel": item.channel, "source_label": item.source_label,
        "audience": item.audience, "approach": item.approach,
        "lesson": item.lesson, "evidence_notes": item.evidence_notes,
        "confidence": str(item.confidence), "state": item.state,
        "created_at": item.created_at.isoformat(), "updated_at": item.updated_at.isoformat(),
    }


def _parse_payload(request):
    try:
        data = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) else None


@require_http_methods(["GET", "POST"])
def strategy_memories(request):
    if _auth_required(request):
        return _error("authentication_required", 401)
    owner = _owner_filter(request)
    if request.method == "GET":
        qs = StrategyMemory.objects.filter(**owner)
        kind = request.GET.get("kind")
        state = request.GET.get("state")
        if kind in dict(StrategyMemory.Kind.choices):
            qs = qs.filter(kind=kind)
        if state in dict(StrategyMemory.State.choices):
            qs = qs.filter(state=state)
        return JsonResponse({"items": [_serialize(x) for x in qs[:200]]})

    data = _parse_payload(request)
    if data is None:
        return _error("invalid_json")
    kind = data.get("kind")
    title = data.get("title")
    if kind not in dict(StrategyMemory.Kind.choices):
        return _error("strategy_kind_invalid")
    if not isinstance(title, str) or not title.strip():
        return _error("strategy_title_required")
    confidence_raw = data.get("confidence", "0.5")
    try:
        confidence = Decimal(str(confidence_raw))
    except (InvalidOperation, ValueError):
        return _error("strategy_confidence_invalid")
    if not confidence.is_finite() or confidence < 0 or confidence > 1:
        return _error("strategy_confidence_invalid")

    item = StrategyMemory(
        owner=request.user if request.user.is_authenticated else None,
        kind=kind, title=title.strip()[:180],
        channel=str(data.get("channel", "")).strip()[:40],
        source_label=str(data.get("source_label", "")).strip()[:160],
        audience=str(data.get("audience", "")).strip()[:160],
        approach=str(data.get("approach", "")),
        lesson=str(data.get("lesson", "")),
        evidence_notes=str(data.get("evidence_notes", "")),
        confidence=confidence,
        state=data.get("state", StrategyMemory.State.ACTIVE),
    )
    if item.state not in dict(StrategyMemory.State.choices):
        return _error("strategy_state_invalid")
    try:
        item.full_clean()
    except ValidationError as exc:
        return _error(exc.message_dict if hasattr(exc, 'message_dict') else exc.messages)
    item.save()
    return JsonResponse(_serialize(item), status=201)


@require_http_methods(["PATCH", "DELETE"])
def strategy_memory_detail(request, memory_id):
    if _auth_required(request):
        return _error("authentication_required", 401)
    item = StrategyMemory.objects.filter(id=memory_id, **_owner_filter(request)).first()
    if not item:
        return _error("strategy_memory_not_found", 404)
    if request.method == "DELETE":
        item.delete()
        return JsonResponse({"deleted": True})

    data = _parse_payload(request)
    if data is None:
        return _error("invalid_json")
    allowed = {
        "kind": 24, "title": 180, "channel": 40, "source_label": 160,
        "audience": 160, "approach": None, "lesson": None,
        "evidence_notes": None, "state": 12,
    }
    for field, max_length in allowed.items():
        if field in data:
            value = data[field]
            if not isinstance(value, str):
                return _error("strategy_field_invalid")
            if max_length and len(value.strip()) > max_length:
                return _error("strategy_field_too_long")
            setattr(item, field, value.strip() if max_length else value)
    if "confidence" in data:
        try:
            confidence = Decimal(str(data["confidence"]))
        except (InvalidOperation, ValueError):
            return _error("strategy_confidence_invalid")
        if not confidence.is_finite() or confidence < 0 or confidence > 1:
            return _error("strategy_confidence_invalid")
        item.confidence = confidence
    if item.kind not in dict(StrategyMemory.Kind.choices):
        return _error("strategy_kind_invalid")
    if item.state not in dict(StrategyMemory.State.choices):
        return _error("strategy_state_invalid")
    if not item.title.strip():
        return _error("strategy_title_required")
    try:
        item.full_clean()
    except ValidationError as exc:
        return _error(exc.message_dict if hasattr(exc, 'message_dict') else exc.messages)
    item.save()
    return JsonResponse(_serialize(item))


def _source_host(value):
    if not value:
        return "unspecified"
    try:
        host = urlsplit(value).hostname
    except ValueError:
        host = None
    return (host or "unspecified").lower()


@require_GET
def outcome_analytics(request):
    if _auth_required(request):
        return _error("authentication_required", 401)
    prospects = list(Prospect.objects.filter(**_owner_filter(request)).only(
        "id", "company_name", "source_url", "status"
    ))
    outcomes = list(ProspectOutcome.objects.filter(
        prospect_id__in=[p.id for p in prospects]
    ).order_by("occurred_at", "pk"))
    latest = {}
    for outcome in outcomes:
        latest[str(outcome.prospect_id)] = outcome

    counts = {key: 0 for key in ("won", "lost", "no_response", "not_fit")}
    won_values = defaultdict(Decimal)
    for outcome in latest.values():
        counts[outcome.result] = counts.get(outcome.result, 0) + 1
        if outcome.result == "won" and outcome.value_amount is not None:
            won_values[outcome.currency or "USD"] += outcome.value_amount

    source_groups = defaultdict(lambda: {"lead_count": 0, "resolved_count": 0, "won": 0, "lost": 0, "no_response": 0, "not_fit": 0})
    for prospect in prospects:
        label = _source_host(prospect.source_url)
        group = source_groups[label]
        group["lead_count"] += 1
        outcome = latest.get(str(prospect.id))
        if outcome:
            group["resolved_count"] += 1
            group[outcome.result] += 1

    interactions = ProspectInteraction.objects.filter(
        prospect_id__in=[p.id for p in prospects]
    ).values_list("prospect_id", "channel")
    channels = defaultdict(set)
    for prospect_id, channel in interactions:
        channels[(channel or "unspecified").lower()].add(str(prospect_id))
    channel_groups = []
    for channel, prospect_ids in sorted(channels.items()):
        group = {"channel": channel, "prospects_contacted": len(prospect_ids), "won": 0, "lost": 0, "no_response": 0, "not_fit": 0}
        for prospect_id in prospect_ids:
            outcome = latest.get(prospect_id)
            if outcome:
                group[outcome.result] += 1
        channel_groups.append(group)

    resolved = len(latest)
    total = len(prospects)
    return JsonResponse({
        "methodology": "Read-only descriptive aggregates. Latest recorded outcome per prospect is used; source is the supplied source_url hostname; channel is derived from recorded interactions. These are associations, not causal attribution.",
        "summary": {
            "total_prospects": total,
            "prospects_with_outcome": resolved,
            "prospects_without_outcome": total - resolved,
            "outcome_coverage_rate": round(resolved / total, 4) if total else None,
            "won": counts["won"], "lost": counts["lost"],
            "no_response": counts["no_response"], "not_fit": counts["not_fit"],
            "won_value_by_currency": {currency: str(amount) for currency, amount in sorted(won_values.items())},
        },
        "by_source": [{"source": key, **value} for key, value in sorted(source_groups.items())],
        "by_channel": channel_groups,
    })


if settings.DEBUG:
    strategy_memories = csrf_exempt(strategy_memories)
    strategy_memory_detail = csrf_exempt(strategy_memory_detail)
    outcome_analytics = csrf_exempt(outcome_analytics)
