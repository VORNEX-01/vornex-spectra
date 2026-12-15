# VORNEX SPECTRA â€” AUTHORITATIVE PRODUCT CHARTER

Last reviewed: 2026-12-13



> Durable product north star. Read before architecture decisions and milestone work. This document must describe verified reality; update its implementation status whenever the product changes.



## 1. Mission

VORNEX SPECTRA is a private, owner-operated AI execution workspace whose primary mission is to help VORNEX acquire and serve international clients. It must turn research into qualified leads, conversations, projects, and recurring client revenueâ€”not become merely a chatbot or decorative website-audit tool.



Core workflow:

1. Discover relevant companies and prospects using permitted public sources and user-provided inputs.

2. Build company and decision-maker intelligence from verifiable sources.

3. Inspect websites with a real browser; assess technical quality, UX, SEO, accessibility, performance, and passive security signals.

4. Convert verified findings into business impact, opportunity scores, and service-fit recommendations.

5. Produce concise prospect-specific value previews, outreach drafts, and proposals.

6. Track conversations, follow-ups, objections, proposals, outcomes, and lessons learned.

7. Execute multi-step work using tools, files, browser workflows, and code when authorized.



## 2. Assistant behavior and autonomy

- Plan multi-step tasks, use tools, inspect results, recover from errors, and verify completed work.

- Be proactive, but never claim an action succeeded without verification.

- Distinguish verified facts, observations, inferences, and hypotheses.

- Ask only for genuinely missing information.

- Prepare outreach and proposals, but never send, publish, purchase, or make externally consequential changes without explicit owner approval.

- Active security testing requires explicit authorization from the site owner. Passive inspection must remain separate.

- No prohibited LinkedIn scraping, access-control bypass, fabricated identities, evidence, company facts, or metrics.



## 3. Shared context and structured memory

- A conversation is one shared work context across compatible models. Switching models must preserve its transcript, attachments, decisions, constraints, task state, and summary.

- Isolate conversations and prospect workspaces from each other.

- Persist uploaded attachments privately and reload historical files only within the originating conversation.

- Rolling summaries must preserve decisions and unresolved tasks; source messages remain auditable.

- Structured memory is separate from raw chat history:

  * Owner profile: VORNEX services, skills, markets, brand positioning, communication preferences.

  * Prospect memory: one company/prospect, sources, verified facts, observations, findings, outreach, outcomes.

  * Task memory: temporary active-job context.

  * Strategy memory: measured performance of lead sources and outreach approaches.

- Facts, assumptions, and user corrections must be distinguishable. Never mix clients or leak one prospect's information into another's context.



## 4. Model and capability architecture

- Keep the AI gateway vendor-agnostic; providers and models must be replaceable without rewriting workflows.

- Organize selection by capability: general conversation, fast/lightweight, advanced reasoning, vision/document analysis, and image generation only when a real integration exists.

- Show only models supported by the configured provider. Never imply unimplemented capabilities.

- Compatible models share the same conversation context. Clearly indicate attachment incompatibility.

- Benchmark real SPECTRA tasks before claiming a model is smarter, faster, or more reliable.

- Keep API keys server-side. Avoid mandatory paid services and unexpected costs.



## 5. Interface principles

- Serious, polished command center: legible typography, balanced spacing, restrained glass effects, purposeful motion, complete RTL/LTR support.

- Compact composer; controls visible without unnecessary scrolling.

- Adjustable desktop sidebar and usable mobile navigation.

- Generic product connection wording, not provider branding.

- Recent conversations have clear rename/delete controls and useful model metadata.

- Model selector groups models by capability and availability.

- Mixed Persian/English text renders correctly; controls support keyboard and mobile use.



## 6. Evidence and reporting

Every material company/site finding should include available evidence: source URL, timestamp, observation/capture, severity, confidence, verification status, business impact, and recommended next action. Reports should be exportable as HTML, JSON, and Markdown. AI interpretation must never be presented as independently verified fact.



## 7. Implementation priorities

1. Keep this charter and PROJECT_STATUS.md synchronized with verified implementation.

2. Complete prospect management UI on top of the existing owner-scoped CRM API.

3. Harden and test CRM validation, ownership, evidence provenance, and activity history.

4. Expand company intelligence and Playwright-based website inspection into a reliable multi-page workflow.

5. Add deterministic technical audits and evidence-backed reports.

6. Extend lead intake into assisted public-source research and permitted discovery; manual CSV import is implemented.

7. Implemented v1 explicit, auditable technical-opportunity scoring; calibrate only after sufficient clean outcome data and evidenced ICP inputs exist.

8. Add outreach drafting, approval gates, follow-up tracking, and outcome learning.

9. Add structured owner/prospect/task/strategy memory.

10. Complete owner authentication, upload hardening, security review, acceptance tests, and deployment readiness.

11. Benchmark providers/models on real tasks; add fallbacks only when proven useful.



## 8. Verified implementation snapshot (2026-12-13)



Implemented:

- Django 6.1 / DRF backend, React 19 / TypeScript / Vite frontend, SQLite development database, PostgreSQL environment support, and Playwright.

- Gemini provider adapter and provider-agnostic gateway; configured default is gemini-3.8-flash. The API key remains local and must never be exposed.

- Conversation persistence, per-conversation model selection, streaming responses, incremental context summaries, and private same-conversation attachment persistence/reloading.

- Capability-grouped model catalogue; group labels are heuristics, not quality benchmarks. Image generation remains unavailable.

- Responsive RTL chat workspace and prospect CRM UI with search, editing, evidence, findings, outreach drafts, interactions, outcomes, and website audit history.

- Owner-scoped CRM API and prospect isolation. Outreach remains draft-only.

- Playwright passive single-page website inspection with page metadata, basic SEO/accessibility signals, selected security headers, navigation timing, and private screenshots.

- Bounded same-host crawler: maximum 12 pages per API request, 40 internal links considered, and breadth-first traversal. Internal HTTP 4xx/5xx responses are recorded with referring-page provenance.

- robots.txt retrieval uses the validated target host and pinned public IPv4. Redirects are not followed. Allow/Disallow rules, user-agent groups, wildcard patterns, end anchors, and longest-match precedence are applied. Missing robots.txt (404/410) is recorded as missing; inaccessible, malformed, redirected, or server-error policy resources fail closed.

- Sitemap discovery uses same-origin sitemap directives or the standard /sitemap.xml fallback. At most 3 sitemap documents and 2,000 URL locations are considered; sitemap index traversal is bounded. XML DTD/entity declarations are rejected. Candidate URLs are normalized, deduplicated, checked against the exact target origin, and filtered through robots rules.

- Crawl output records robots status, fetched sitemap documents, sitemap candidate/eligible counts, sitemap errors, and the number of robots-disallowed URLs skipped.

- Website findings are deterministic observations linked to captured evidence; they are not penetration-test results.



Latest verification (2026-12-13):

- Backend suite: 78 tests passed.

- Django system check: clean.

- Migration drift check: no changes detected.

- Frontend TypeScript/Vite production build: successful.
- Keyboard Tab focus sampling and focus-indicator heuristics are implemented in Playwright (up to 40 forward Tab steps, no control activation); website-audit E2E verifies the focus results are displayed in the prospect UI.

- Prospect workflow and website crawl Playwright E2E passed.

- Live crawl against https://www.python.org/ inspected 8 pages; robots.txt returned HTTP 200 and was applied. The standard sitemap.xml fallback returned HTTP 404, so no sitemap URLs were imported. No broken internal destinations were observed in the bounded sample.



Not yet implemented or not yet verified:

- Automated lead discovery, company enrichment, and assisted browsing workflow.

- Full WCAG conformance evaluation, reverse keyboard traversal, screen-reader testing, shadow-DOM focus traversal, and complete structured-data schema validation.

- Exportable HTML, JSON, and Markdown technical audit reports (implemented and verified).

- Deterministic evidence-based Opportunity Score v1 is implemented; calibration against real outcomes and ICP-fit inputs remain future work.

- Structured owner/prospect/task/strategy memory beyond current CRM and conversation context.

- Full browser end-to-end testing of streaming and attachments across model switches.

- Production owner authentication, complete security hardening, Git initialization/remote, and deployment.

- Sitemap-based coverage is bounded and not exhaustive; JavaScript-only routes, authenticated pages, forms, and external hosts are not crawled.



## 9. Security and cost boundaries

- API keys stay server-side and out of Git.

- Do not create paid services or incur costs without explicit owner approval.

- No outreach is sent or published without explicit approval.

- No active security test without explicit authorization.

- No LinkedIn scraping or access-control bypass.

- Minimize personal data and review provider privacy/retention terms before processing sensitive client data.

- The initial browser audit is a single-page passive inspection, not a full Lighthouse report, vulnerability scan, or penetration test. It does not submit forms or test authenticated pages.

- The development browser uses the installed Microsoft Edge channel through Playwright; production must provision a compatible Playwright browser and enforce network egress controls in addition to application-level URL checks.

- The current local development API is not production-ready; do not expose it publicly before authentication, CSRF, secure cookies, rate limiting, and upload protections are complete.



## 10. Mandatory milestone review

Before each milestone:

1. Does it move SPECTRA toward international client acquisition and operational execution?

2. Is it evidence-backed and auditable?

3. Does it preserve conversation and prospect isolation?

4. Does it preserve context across model switches?

5. Does it prevent unapproved external actions and surprise costs?



Update PROJECT_STATUS.md with verified implementation and test results after each milestone.





## Website intelligence progress - bounded crawl (2026-12-13)

- Implemented an 8-page UI crawl (server-enforced API range 2-12) restricted to same-host internal links, with a global 40-link queue consideration cap.

- Captures page titles and HTTP statuses, reports visited internal destinations returning HTTP errors, stores aggregate results, and links observed findings to prospect evidence.

- The crawl remains passive and bounded. It does not submit forms, run active security checks, follow external hosts, parse sitemaps/robots rules, discover JavaScript-only routes, or claim exhaustive link coverage.



## Keyboard focus milestone addendum (2026-12-13)

The implementation snapshot above is superseded by this verified addition:
- Single-page website inspections now perform a real, bounded Playwright Tab traversal (up to 40 steps), recording focus order and computed :focus-visible outline/box-shadow signals.
- The browser does not activate controls. Screenshots are captured before traversal. The UI displays the sampled sequence and counts.
- A missing-indicator finding is a cautious observed heuristic with source URL and timestamp; it is not a WCAG conformance verdict.
- Verification: 57 backend tests, Django check, migration drift check, frontend production build, and website-audit E2E all pass.
- Remaining accessibility limitations: no Shift+Tab, screen-reader testing, shadow-DOM traversal, pseudo-element/border indicator detection, or full WCAG audit.
- Next milestone: evidence-backed HTML, JSON, and Markdown report exports.


## Audit report export milestone addendum (2026-12-13)

Implemented:
- Owner-scoped HTML, JSON, and Markdown downloads for saved website audits.
- Reports preserve audit scope, observation timestamps, finding severity/state/confidence, source URLs, business impact, recommendations, page metrics, and crawl details.
- HTML output escapes untrusted source content and uses a restrictive CSP; exports use private no-store headers.
- Common secret-bearing URL query keys are redacted recursively from exported result data.
- Prospect audit UI exposes the three report formats.

Verification: 63 core tests pass; Django system check and migration drift check are clean; frontend production build and website-audit Playwright E2E pass, including the three export endpoints.

Next: improve passive technical evidence for canonical/OG URL and image consistency, resource budgets, performance interpretation, and structured-data validation. Keep these deterministic and do not claim complete schema validation without implementing it.


## Deeper SEO and performance signal addendum (2026-12-13)

Implemented:
- Canonical URL syntax and same-origin signals.
- Open Graph og:url and og:image presence/URL syntax signals.
- Basic JSON-LD syntax and @type-shape counts; no schema.org validation or remote context dereferencing.
- Conservative single-sample resource/performance thresholds for resource count, known transfer bytes, TTFB, and FCP.

The findings are explicitly observations with source URL/timestamp and lower confidence where the browser sample is incomplete. External OG image fetches, repeated controlled performance tests, mobile emulation, Lighthouse scoring, and full structured-data validation remain out of scope.

Verification: 66 core tests, Django check, migration drift check, frontend build, and website-audit E2E pass.


## Manual lead intake milestone (verified 2026-12-13)

Implemented:
- Owner-scoped CSV preview and commit endpoints with UTF-8 parsing, 1 MiB/500-row limits, field validation, duplicate detection by normalized domain and LinkedIn profile URL, and same-file duplicate detection.
- Preview is non-mutating; commit revalidates and imports only valid, non-duplicate rows.
- Every imported prospect receives an unverified provenance evidence record. Imported facts are user-supplied, not independently verified.
- Prospect workspace provides CSV file selection, preview counts, duplicate/invalid review, and explicit commit.
- No automated scraping, LinkedIn scraping, external source crawling, or autonomous discovery is part of this milestone.

Verification: 78 core tests pass; Django check and migration drift checks are clean; frontend production build passes; Playwright E2E verified preview, duplicate detection, commit, and test-record cleanup.

Next: assisted research of user-selected public URLs with source provenance and explicit user direction. Automated source integrations require an allowed-source policy first.


## Evidence provenance refinement (verified 2026-12-13)

- Manually entered evidence stores the observation timestamp; capture time is used only when the owner does not provide a timestamp.
- The backend stamps capture method and owner verification state in server-controlled metadata.
- CSV import timestamps remain separate from observation timestamps. Imported content remains unverified until the owner reviews it.
- Evidence cards display the observation time. This improves traceability but does not independently validate source truth.
- Verification: 78 core tests, Django check, migration drift check, frontend build, and website/CSV import E2E pass.


## Assisted source review refinement (verified 2026-12-13)

- The prospect evidence workflow can open an owner-selected HTTP/HTTPS source URL in a separate tab after an explicit click.
- The owner manually reviews and records notes; this is not scraping, automatic extraction, or independent verification.
- Observation time and server-controlled capture provenance are retained.
- CSV preview explicitly lists unsupported columns and does not silently import them.
- Verification: 78 core tests, clean Django/migration checks, frontend build, and CRM/CSV/website audit E2E pass.


## Controlled lead intake milestone (2026-12-13)

Implemented a bounded, owner-scoped CSV import with preview before commit. Input size is limited to 1 MiB and 500 rows; imported records remain unverified and carry source URL and import provenance. Duplicate detection uses normalized domain and LinkedIn profile URL. Unknown columns are surfaced to the user.

The UI supports keyboard focus containment, Escape dismissal, and focus restoration. Playwright E2E verified preview, duplicate/invalid classification, commit, and cleanup. This is manual data intake only; no LinkedIn scraping or unattended third-party source crawling is implemented.

Verification: 78 core tests pass, Django system checks and migration drift checks are clean, frontend production build passes, and CSV import browser E2E passes.


## Source classification and collection boundaries (2026-12-13)

A controlled source-type registry now distinguishes company websites, public directories, public professional profiles, regulatory records, news/press, referrals, user-provided documents, and unclassified sources. Owner review is required for every category. Unattended third-party crawling remains disabled; LinkedIn scraping is prohibited. Manual evidence records use server-controlled provenance metadata and reject unknown source classifications.

Verification: 82 backend tests, Django checks, migration drift check, frontend build, and all four Playwright E2E workflows passed.


## Company Intelligence foundation (2026-12-13)

A structured Company Intelligence layer now stores evidence-linked claims about a prospect's business model, industry, offerings, target market, geography, size, technology, and differentiators. Claims cannot exist without evidence from the same prospect. Verified claims require owner-verified evidence; hypotheses remain explicitly separate.

The UI currently supports manual claim entry only. AI-assisted extraction is a future opt-in workflow and must return evidence-linked drafts for owner review; no automatic claim persistence is allowed. Opportunity scoring remains blocked until its formula and evidence inputs are explicit.

Verification: 82 tests passed across isolated test batches; Prospect, CSV, website audit, and crawler Playwright E2E passed; Django checks, migration drift check, and frontend production build passed.


## Opt-in AI-assisted intelligence extraction (2026-12-13)

Owners can select up to five evidence records and explicitly confirm sending their notes to the configured AI provider for draft Company Intelligence extraction. The system does not fetch URLs or scrape external profiles. Every suggestion must cite a selected evidence record and include a supporting quote found verbatim in the submitted excerpt. Unsupported claims are discarded. Suggestions are never saved automatically; the owner must review and submit them.

The provider and model are disclosed with the draft. Automated QA uses mocked AI responses; no real provider call was made. This feature does not verify claims or calculate opportunity scores.

Verification: six AI suggestion tests, 88 total tests across split batches, frontend build, Django checks, migration drift check, and four Playwright E2E workflows passed.


## Verified model catalog and Chat UI (2026-12-13)

SPECTRA's model picker exposes only models that have passed real generation smoke tests, hides empty capability groups, rejects unlisted IDs on the server, and quarantines definitive 404 model failures. The current Gemini catalogue endpoint returned HTTP 403, so the system uses a curated allowlist rather than implying unverified catalogue entries are available.

Chat responses support safe GitHub-Flavored Markdown, syntax-highlighted code, tables, and copy controls. Raw HTML remains disabled. GPT-6 Luna is not connected: free ChatGPT app access does not provide free API access to SPECTRA. No unofficial browser/session bridge or paid integration was introduced.


## 11. Latest implementation addendum — attachment safety (2026-12-13)



DOCX/XLSX parsing is guarded by ZIP/OOXML structure and expansion checks before document libraries process the upload. Extraction has explicit archive, worksheet, cell, and output-text limits; actual upload bytes are checked against the configured file limit. This hardening does not constitute malware scanning or guarantee that all malicious document formats are safe.



Verification: 110 backend tests passed across isolated batches; Django system check and migration drift checks are clean; frontend production build passes. A monolithic test invocation exceeded the remote command timeout and is not claimed as a single-run pass.



## 12. Production configuration security addendum (2026-12-13)

Non-debug configuration now fails closed without an explicit secret key and allowed-host list. Secure session/CSRF cookies and conservative browser security headers are enabled by default; local CORS origins are not inherited in production. DRF defaults to IsAuthenticated, and existing API views keep explicit production session-authentication checks. CSRF exemptions are DEBUG-only.

The dedicated owner login/session experience is not implemented. Production API routes are gated, but deployment remains blocked until the owner sign-in workflow, HTTPS redirect, HSTS, and deployment-specific secret/host configuration are completed and tested. HSTS is deliberately not enabled blindly before the TLS/reverse-proxy topology is known.

Verification: settings fail-closed tests, production auth/CSRF tests, and focused regression tests passed; Django checks and migration drift checks are clean.



## 13. Company Intelligence quality measurement addendum (2026-12-13)

Owner-triggered extraction now records provider/model, latency, token usage, quote-grounding, accepted/rejected suggestion counts, and reviewer acceptance rate. Quote grounding verifies that a supporting excerpt exists in the exact owner-selected text; it does not prove that the generated claim is factually or semantically correct. Each run stores aggregate metrics and hashed suggestion fingerprints, not duplicated prompt, evidence, quote, or claim text.

The owner can accept or reject each suggestion. These decisions are retained for later provider/model comparison. No extraction request runs unattended, and QA uses mocked model responses. Live quality trials must be explicitly initiated by the owner using non-sensitive or synthetic evidence before the data can support a model comparison.

## Implementation update: Strategy Memory and outcome measurement (2026-12-13)

The first Strategy Memory and Outcome Analytics milestone is implemented locally. Strategy Memory is owner-authored, editable, and separate from prospect facts and conversation context. It captures lessons about lead sources, outreach approaches, qualification, and positioning without silently generating or asserting strategy.

Outcome analytics are read-only descriptive aggregates based on the latest recorded outcome per prospect, supplied source URL hostnames, and recorded interaction channels. They are not causal attribution, predictive conversion rates, or an automated assessment of channel quality. The UI discloses these limitations. Opportunity scoring remains disabled until its evidence inputs, formula, missing-data behavior, and validation are specified and tested.

The Strategy workspace and API do not invoke an AI provider or send external messages. The local milestone passed four dedicated backend tests, Django checks, migration drift checks, frontend production build, and a Playwright CRUD/analytics E2E flow. Production owner login and deployment hardening remain release blockers.

## Authoritative implementation correction — 2026-12-13

This addendum supersedes older implementation-status and priority statements above where they conflict.

- Prospect CRM UI, owner-scoped evidence/findings/interactions/outcomes, controlled CSV intake, source classification, manual assisted source review, Company Intelligence claim management, opt-in AI-assisted extraction with owner review/telemetry, Strategy Memory, and Outcome Analytics are implemented locally.
- Website inspection is implemented as bounded passive Playwright analysis, including single-page inspection, same-host crawling, robots/sitemap-aware URL filtering, selected SEO/accessibility/performance signals, bounded keyboard focus sampling, private screenshots, and HTML/JSON/Markdown report exports. It is not a full Lighthouse, WCAG, or penetration-test result.
- Opportunity Score v1 is implemented and explicitly recalculated. Its methodology is documented in docs/OPPORTUNITY_SCORING.md; it is a technical-opportunity prioritization heuristic, not a probability of conversion. ICP, budget, urgency, and buying intent are not scored.
- Owner login/session UI, CSRF-aware frontend requests, login brute-force throttling, and a real local owner account have been implemented and tested. This does not mean production deployment is ready.
- Strategy Memory and Outcome Analytics are implemented. Analytics are descriptive and must not be presented as causal or predictive.
- Lead discovery automation and company enrichment remain incomplete. CSV intake and owner-directed source review are controlled/manual; LinkedIn scraping and unattended third-party crawling are not permitted.
- Current selectable AI models are limited to the two smoke-tested Gemini models. GPT-6/OpenAI, Claude, DeepSeek, Groq and image-generation providers are not connected.
- Deployment remains disabled pending deployment-specific TLS/reverse-proxy, host/origin, PostgreSQL/cache, HTTPS/HSTS, and final security configuration.
- Latest independent verification: 24 focused auth/security/scoring/strategy tests, 37 website-audit tests, and 3 streaming/summary tests passed; Django checks and migration drift check passed; frontend production build passed. Full and prospect-wide test commands exceeded the remote execution timeout and are not claimed as passing.

### Additional browser and attachment QA (2026-12-13)
- Current model-picker and mocked-stream browser E2E passes in Microsoft Edge. It verifies only the two smoke-tested Gemini models and does not call the live provider.
- Owner login/logout browser E2E passes with temporary QA-user cleanup.
- Twenty-two attachment persistence/security backend tests pass, including same-conversation isolation and model-switch continuity.
- No live provider request or external action was performed in this QA pass.

### Split-batch backend regression coverage (2026-12-13)
- All 39 prospect workflow, CSV/source-policy, Company Intelligence, and AI suggestion/review tests passed across two isolated test runs.
- Combined focused backend coverage in this review: 125 tests passed across isolated batches. The monolithic test command timed out, so the verified result is split-batch coverage, not one single-run suite.
- Browser QA verifies attachment retention across model switching and multipart submission; the SSE response is mocked to avoid an unapproved live provider call.

### CRM/Strategy workspace and mobile browser QA (2026-12-13)
- Prospect end-to-end workflow passed, including evidence, AI-draft review (mocked), outreach draft, interaction, outcome, and score calculation.
- Strategy Memory create/update/delete and analytics rendering passed in Edge.
- Strategy mobile viewport at 390x844 had no horizontal overflow; keyboard focus was reachable.
- Temporary QA users, prospects, and Strategy Memory rows were verified cleaned up.

### Owner Profile Memory foundation (2026-12-13)
- OwnerProfile is a separate, owner-scoped record for VORNEX services, stack, project preferences, target markets, positioning, outreach/translation languages, communication style, and do-not-claim rules.
- The Strategy workspace exposes an editable profile. Suggested defaults remain unconfirmed until the owner explicitly saves and confirms them.
- API validation, authentication, owner isolation, profile persistence/reload, Strategy Memory regression E2E, and mobile no-overflow QA passed.
- The profile is not yet connected to AI outreach generation; future use requires a confirmed profile and explicit owner-triggered generation.


## Production database guard update (2026-12-13)

Non-debug settings now fail closed unless PostgreSQL is selected and its database name, user, password, and host are explicitly configured. Unknown DB_ENGINE values are rejected. This prevents a production deployment from silently starting on local SQLite. See docs/DEPLOYMENT_READINESS.md for the deployment-specific release gates. Public deployment remains blocked until hosting, domain, TLS/reverse-proxy, storage, and backup decisions are made.


## 15. Lead-generation crawl and live progress addendum (2026-12-15)

- Website crawl ceiling increased to 20 same-host public pages, with sitemap and internal-link discovery and commercial-page prioritization.
- Crawl execution is asynchronous; progress is persisted in the `WebsiteAudit.progress` JSON field and returned by the audit detail API for live UI polling.
- The analysis context includes up to 20 page summaries and crawl-coverage metadata. The final report exposes actual inspected pages, failed pages, discovered links, company claims with source quotes, prioritized opportunities, service fit, and outreach angles.
- A confirmed owner profile is passed into the AI analysis. An optional LinkedIn message and Persian translation are returned only when the exact supporting quote and inspected source URL validate against the captured page content.
- Verification in this addendum: 41 website-audit tests passed, 5 AI-analysis tests passed, Django system checks and migration drift check passed, and frontend production build/typecheck passed. The complete `core` test suite was run separately and its final outcome is recorded in the release notes after completion.

Scope remains bounded and passive: 20 pages maximum per run, public same-host content, robots.txt respected, no login/form submission, and homepage-only visual screenshots. Manual validation remains required before outreach.
