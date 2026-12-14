# Opportunity scoring methodology

Version: 1.0

SPECTRA's score is a deterministic **technical-opportunity priority heuristic**. It is not a probability of winning a contract, a lead-quality truth, or an AI judgment. It does not infer budget, buying intent, company size, or decision-making authority.

## Formula (0–100)

| Component | Maximum | Recorded inputs |
|---|---:|---|
| Website opportunity | 40 | Findings linked to evidence; severity, state, and confidence |
| Contactability | 25 | Explicit contact name, role, and LinkedIn URL |
| Engagement | 20 | Recorded inbound/outbound interactions and manually maintained pipeline stage |
| Evidence quality | 15 | Count of verified evidence and recency of latest evidence |

### Website opportunity (0–40)

Finding base points: critical 12, high 8, medium 5, low 2, info 0. Multiply by state factor (verified 1.0, observed 0.75, hypothesis 0.25, disputed 0) and finding confidence (0–1). Findings without a linked evidence record are excluded. Component is capped at 40.

### Contactability (0–25)

LinkedIn URL 12; contact name 7; contact role 6. These indicate available contact fields only, not verified identity or decision authority.

### Engagement (0–20)

Inbound interaction: 4 each, capped at 8. Outbound interaction: 1 each, capped at 3. Pipeline stage replied adds 4; proposal adds 9. Component capped at 20. This reflects recorded activity, not positive sentiment or purchase intent.

### Evidence quality (0–15)

Verified evidence: 4 each, capped at 8. Recency of latest verified evidence: within 30 days = 7; 31–90 days = 5; 91–180 days = 3; older = 1; no dated evidence = 0. Component capped at 15.

A score is not calculated when the prospect has no evidence, eligible finding, or recorded interaction. Missing fields add no points. The API returns component breakdown and limitations with every score. Recalculation is explicit and updates the stored score; it never runs silently during list/detail reads.

## Interpretation and constraints

- Use scores to prioritize manual review, not to auto-reject prospects or trigger outreach.
- Compare component breakdowns and evidence coverage, not just the total.
- The current formula has no configured ideal-customer-profile (ICP) fit, budget, urgency, or buying-intent inputs. Those must be added as separately evidenced fields before being scored.
- No score is an outcome prediction. Calibration against actual won/lost outcomes is a future task and requires enough clean, owner-scoped data.
