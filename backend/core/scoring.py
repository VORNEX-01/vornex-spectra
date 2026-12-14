"""Deterministic, evidence-aware prospect prioritization (not conversion prediction)."""
from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.utils import timezone


METHOD_VERSION = "1.0"
SEVERITY_POINTS = {
    "critical": Decimal("12"),
    "high": Decimal("8"),
    "medium": Decimal("5"),
    "low": Decimal("2"),
    "info": Decimal("0"),
}
STATE_MULTIPLIERS = {
    "verified": Decimal("1.0"),
    "observed": Decimal("0.75"),
    "hypothesis": Decimal("0.25"),
    "disputed": Decimal("0"),
}


def _confidence(value):
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal("0")
    return min(Decimal("1"), max(Decimal("0"), number))


def calculate_opportunity_score(prospect, *, now=None):
    """Return a transparent 0-100 technical-opportunity priority score.

    Inputs are limited to recorded website findings/evidence, contact fields,
    recorded interactions, and the manually maintained pipeline stage.
    No AI inference, budget assumption, company-size guess, or conversion
    probability is used.
    """
    now = now or timezone.now()
    findings = list(prospect.findings.select_related("evidence").all())
    evidence = list(prospect.evidence.all())
    interactions = list(prospect.interactions.all())

    finding_total = Decimal("0")
    eligible_findings = 0
    for finding in findings:
        if not finding.evidence_id or finding.state == "disputed":
            continue
        base = SEVERITY_POINTS.get(finding.severity, Decimal("0"))
        state_factor = STATE_MULTIPLIERS.get(finding.state, Decimal("0"))
        finding_total += base * state_factor * _confidence(finding.confidence)
        eligible_findings += 1
    website_need = min(Decimal("40"), finding_total)

    contactability = (
        (Decimal("12") if prospect.linkedin_url else Decimal("0"))
        + (Decimal("7") if prospect.contact_name else Decimal("0"))
        + (Decimal("6") if prospect.contact_role else Decimal("0"))
    )

    inbound = sum(1 for item in interactions if item.direction == "inbound")
    outbound = sum(1 for item in interactions if item.direction == "outbound")
    engagement = min(Decimal("8"), Decimal(inbound) * Decimal("4"))
    engagement += min(Decimal("3"), Decimal(outbound))
    if prospect.status == "replied":
        engagement += Decimal("4")
    elif prospect.status == "proposal":
        engagement += Decimal("9")
    engagement = min(Decimal("20"), engagement)

    verified_count = sum(1 for item in evidence if item.verified)
    evidence_strength = min(Decimal("8"), Decimal(verified_count) * Decimal("4"))
    dated = [item.observed_at or item.created_at for item in evidence if item.verified]
    latest = max(dated) if dated else None
    freshness = Decimal("0")
    if latest:
        age = now - latest
        if age <= timedelta(days=30):
            freshness = Decimal("7")
        elif age <= timedelta(days=90):
            freshness = Decimal("5")
        elif age <= timedelta(days=180):
            freshness = Decimal("3")
        else:
            freshness = Decimal("1")
    evidence_quality = min(Decimal("15"), evidence_strength + freshness)

    raw_score = website_need + contactability + engagement + evidence_quality
    score = int(min(Decimal("100"), max(Decimal("0"), raw_score)).quantize(Decimal("1")))
    has_signal = bool(evidence or eligible_findings or interactions)
    return {
        "methodology_version": METHOD_VERSION,
        "score": score if has_signal else None,
        "status": "calculated" if has_signal else "insufficient_data",
        "components": {
            "website_opportunity": {"score": float(website_need), "max": 40, "eligible_findings": eligible_findings},
            "contactability": {"score": int(contactability), "max": 25},
            "engagement": {"score": int(engagement), "max": 20, "inbound_interactions": inbound, "outbound_interactions": outbound},
            "evidence_quality": {"score": int(evidence_quality), "max": 15, "verified_evidence": verified_count, "latest_evidence_at": latest.isoformat() if latest else None},
        },
        "limitations": [
            "Priority heuristic only; not a probability of winning a deal.",
            "Does not estimate budget, buying intent, company fit, or decision authority.",
            "Missing fields contribute no points; review evidence coverage before comparing prospects.",
        ],
    }
