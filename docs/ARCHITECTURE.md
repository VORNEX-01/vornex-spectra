# Architecture â€” VORNEX SPECTRA



## Product flow

Lead intake â†’ company/site research â†’ rendered browser inspection â†’ deterministic checks â†’ evidence store â†’ AI synthesis â†’ opportunity scoring â†’ outreach draft â†’ owner approval â†’ follow-up/outcome memory.



## Application modules

- accounts: single-owner login and settings.

- leads: prospects, source provenance, qualification and pipeline.

- research: company and public-source research.

- browser_audit: Playwright rendering, screenshots, traces and navigation.

- technical_audit: performance, SEO, accessibility, links, TLS/HTTP and passive checks.

- evidence: normalized evidence and finding records.

- intelligence: synthesis, scoring and review.

- outreach: drafts, approval and follow-up history.

- memory: owner, prospect, task and strategy memory.

- reports: HTML, Markdown and JSON exports.



## AI gateway

Business logic calls the internal gateway, never a provider SDK directly.

- Provider interface, registry and adapter per vendor.

- Task-aware model selection and configurable fallback chain.

- Timeouts, retry policy and normalized errors.

- Token usage and request metadata.

- Multimodal attachments passed through a normalized request object.

- API keys are read only from server-side environment variables.



### Initial provider

- Gemini API through Google AI Studio; default model gemini-3.8-flash.

- Free-tier access is a starting point, not a production privacy guarantee. Google states free-tier content may be used to improve products.

- Fallbacks remain disabled until a second provider and its key are configured and benchmarked.

- Never silently retry a malformed request or authentication failure on another vendor.



## Chat and attachments

- GET /api/ai/status/: safe provider configuration status.

- POST /api/ai/chat/: prompt plus up to five files.

- Supported formats: images (JPEG/PNG/WebP), PDF, DOCX, XLSX, TXT, Markdown, CSV, JSON and LOG.

- Images/PDFs are supplied as multimodal parts; office and text files are extracted server-side to text.

- Per-file maximum 12 MB; total attachments maximum 20 MB.

- Development endpoint is available only in DEBUG. Production requires owner authentication and CSRF protection before deployment.



## Memory design

Persist structured records, not only raw transcripts:

- OwnerProfile, ServiceOffering, Prospect, Company, Website, Evidence, Finding, OutreachDraft, Interaction, Outcome, MemoryFact.

- Scope every fact to owner/prospect/task; include source, timestamps, confidence and optional expiry.

- Corrections supersede old values while retaining an audit trail.

- Never mix prospects; distinguish verified facts, observations and hypotheses.



## Evidence contract

Each material finding stores title/category, affected URL, evidence, timestamp, source, severity, business impact, confidence, verification status and recommended action. AI may explain evidence but may not invent the underlying observation.



## Security and data handling

- API keys stay server-side; never expose them to React or commit them.

- Minimize personal data and review provider retention/usage terms before sending client-sensitive information.

- No message is sent or published without owner approval.

- No active security test without explicit authorization.

- No LinkedIn access-control bypass or prohibited bulk scraping.

- Add owner authentication, CSRF protection, secure cookies, rate limiting, upload scanning and production secrets before deployment.



## Deployment

Develop locally first. Deploy only after the core workflow, privacy controls, authentication and acceptance tests pass. No paid service is mandatory for development.

## Current chat runtime (verified 2026-12-13)

- The conversation is the shared context boundary. Changing a compatible chat model does not create a new conversation or clear the transcript.

- POST /api/ai/chat/stream/ streams Gemini text deltas as Server-Sent Events. POST /api/ai/chat/ remains available as the non-streaming endpoint.

- The latest 40 raw messages are supplied to the model. For long conversations, an incremental model-generated continuity summary is stored on Conversation; updates occur after the 40-message threshold and then in 20-message batches while retaining the newest 20 raw messages.

- Summary generation uses the currently selected model, adds an extra model request only at summary checkpoints, and preserves raw source messages. If summary generation fails, the previous summary remains.

- ChatAttachment stores original uploaded file bytes in private local storage under the conversation ID. Later turns reload up to five recent attachments from that same conversation, subject to the 20 MB combined context cap.

- Uploaded JPEG, PNG, WebP, and PDF content is checked against its declared MIME type using file signatures. DOCX/XLSX are extracted server-side; uploaded files are not publicly served.

- The model catalogue is grouped into recommended, advanced reasoning, fast, and general chat models using model identifiers/catalogue metadata. This is a UI grouping heuristic, not a quality benchmark. Image generation is explicitly unavailable until a provider is integrated.

- Development-only CSRF exemptions cover chat, conversation management, and streaming only when DEBUG=True. Production must retain CSRF protection and require owner authentication.

- Backend currently has 20 passing automated tests. The streaming endpoint has also passed a real Gemini 3.8 Flash smoke request; the temporary test conversation was deleted.





## Prospect workspace and CRM API (verified 2026-12-13)

- React Prospects workspace consumes the owner-scoped /api/prospects/ endpoints.

- UI supports prospect intake/editing, search/status filters, evidence, findings, outreach drafts, interaction history, and outcome records.

- Prospect detail responses include evidence, findings, outreach drafts, interactions, and outcomes. These records remain scoped to one prospect and its owner.

- Opportunity scores are manually recorded values only; no automated scoring formula is implemented.

- Evidence confidence is parsed as a finite decimal and validated by model validators. Invalid confidence input is rejected with HTTP 400.

- Outcome values reject malformed, negative, or out-of-range values before persistence.

- Outreach remains draft-only; external sending requires a separate explicit owner-approved workflow.

- Frontend visual smoke inspection completed; automated end-to-end browser coverage remains outstanding.





## Development browser testing and CSRF boundary (2026-12-13)

- Repeatable Playwright + Microsoft Edge smoke test is stored at scripts/prospects_e2e.py. It covers the full local prospect workflow and removes its temporary record.

- Prospect mutation views are CSRF-exempt only in DEBUG mode while the local owner-login flow is absent. Production continues to enforce Django CSRF middleware and authentication requirements.

- AI_FALLBACK_PROVIDERS defaults to an empty list. A fallback provider must be explicitly configured and benchmarked.





## Website intelligence — initial passive browser audit (verified 2026-12-13)

- WebsiteAudit persists audit metadata, structured result JSON, private screenshot file, owner, optional prospect link, lifecycle timestamps, and status.

- POST /api/audits/ runs one synchronous Playwright page inspection. GET /api/audits/ lists recent owner-scoped runs; GET/DELETE /api/audits/<id>/ reads or removes a run; GET /api/audits/<id>/screenshot/ streams its private PNG with no-store and nosniff headers.

- The inspection extracts deterministic DOM and response signals. It does not claim Lighthouse scoring, full crawling, or vulnerability testing.

- Browser request policy: exact target hostname only; public DNS address is resolved and pinned; private/reserved DNS results and nonstandard ports are rejected; only GET/HEAD; WebSockets and external origins are blocked; downloads and service workers are disabled.

- The inspection never submits forms or performs active security checks. A prospect-linked run stores one website evidence record and links generated observed findings to it.

- Screenshots are stored under private MEDIA_ROOT and removed when their audit record is deleted. Do not expose MEDIA_ROOT as a public static directory.

- Development browser tests use Playwright with Microsoft Edge. Production requires a compatible Playwright browser and network egress restrictions; application-level SSRF checks alone are not a complete deployment security boundary.

- Current limitation: one public page per run. Multi-page crawling, broken-link checking, richer accessibility/performance analysis, and report exports are not implemented.





## Health status

- GET /api/health/ derives its AI configured flag from AIRouter.status(); it must not hardcode credential state or expose secret values.





## Bounded same-host crawl

- POST /api/audits/crawl/ performs same-host passive inspection of internal anchor destinations. The main analysis flow defaults to 250 pages per run; the API accepts explicit max_pages values from 2 to 5000. The homepage is inspected first, followed by commercially important public routes. The report discloses crawl-limit truncation and the discovered/inspected page counts.

- Each candidate URL is independently normalized and validated; only the original hostname is eligible. External hosts, private/reserved IPs, sensitive query parameters, credentials, nonstandard ports, and unsupported schemes are skipped.

- Each visited page is inspected using the existing passive Playwright policy. Internal destinations returning HTTP 4xx/5xx become observed broken-link findings with the referring page URL and status evidence.

- One WebsiteAudit record stores the aggregate crawl result and a screenshot of the root page. Prospect-linked runs create a source-backed evidence record and link findings to that evidence.

- This is a bounded anchor-based crawl, not a full crawler: no sitemap/robots parsing, JS route discovery, authenticated page access, form submission, or exhaustive site coverage.





## robots.txt and sitemap-aware bounded crawling (verified 2026-12-13)



- The crawler fetches /robots.txt from the exact validated target origin, using the resolved public IPv4 address directly. HTTP redirects are not followed; private and cross-origin destinations are rejected by URL validation.

- Robots rules are parsed into user-agent groups and support Allow, Disallow, wildcard (*) matching, terminal ($) matching, and longest-specific-rule precedence. The most specific matching user-agent group is applied; equally specific matching groups are combined.

- A missing robots file (HTTP 404/410) is recorded as missing and does not invent restrictions. Redirects, malformed/oversized files, authentication failures, other unavailable responses, and server errors fail closed.

- Sitemap locations are read from robots Sitemap directives; /sitemap.xml is the bounded fallback when no directive exists. Sitemap index documents are followed only within a maximum of three documents. At most 2,000 URL locations are considered.

- Sitemap XML is capped at 1 MiB per document. DTD and entity declarations are rejected before parsing. URL locations are normalized, deduplicated, checked for exact same-host and same-scheme origin, and checked against robots policy before entering the crawl queue.

- Existing crawler limits remain: 2-12 pages per run, 8 requested by the UI, and up to 40 discovered internal anchor links considered. No external hosts, authenticated pages, forms, active security tests, or JavaScript-only routes are crawled.

- Aggregate results include robots state/status, sitemap documents and counts, sitemap errors, and robots-disallowed URL count.

- Latest validation: 52 backend tests passed; Django checks and migration drift checks clean; frontend production build passed; public python.org crawl E2E inspected 8 pages and applied its HTTP 200 robots policy.





## Deeper passive SEO, accessibility, and performance signals (verified 2026-12-13)



- DOM extraction now captures Open Graph title/description, robots/googlebot directives and noindex, JSON-LD block count and JSON parse failures, main landmark count, heading-level skips, links without a detected accessible name, and a bounded sample of text contrast.

- Contrast sampling evaluates at most 100 visible-text candidates with directly computed opaque foreground/background colors. It uses 3:1 for large/bold text and 4.5:1 for other sampled text. Transparent/inherited/gradient backgrounds and many complex visual cases are skipped. This is a signal only, not a complete WCAG contrast audit.

- Performance extraction includes navigation TTFB, DOMContentLoaded, load-event timing when available, First Contentful Paint when available, resource entry count, resource initiator-type counts, and known resource transfer bytes. Browser cross-origin timing restrictions can hide transfer sizes; these values are not a Lighthouse score or full-page network accounting.

- Added deterministic observed findings for missing Open Graph title/description, declared noindex, skipped heading levels, missing main landmark, unnamed links, sufficiently repeated sampled low-contrast text, and invalid JSON-LD syntax. Findings include source URL and observation timestamp; contrast findings use lower confidence because sampling is incomplete.

- Crawl aggregate results now retain root-page page_data so the UI can display the same audit metrics after a crawl.

- Prospect UI exposes the added SEO/accessibility/performance metrics in the audit result.

- Verification: 54 backend tests passed; Django system check clean; migration drift check reports no changes; frontend production build passed. Single-page and crawler Playwright E2E both passed. python.org live inspection returned Open Graph metadata, one parseable JSON-LD block, a main landmark, no unnamed links, and timing/resource signals.

- Limits: no keyboard-driven focus-order simulation, no full WCAG audit, no Lighthouse-equivalent scoring, no exhaustive JSON-LD schema validation, and no active security testing.



## Keyboard accessibility sampling (verified 2026-12-13)

- inspect_keyboard_focus(page, max_steps=40) is part of the Playwright passive audit pipeline.
- Only the Tab key is sent. No Enter/Space activation or form submission occurs.
- The audit stores a bounded focus sequence and computed focus-visible outline/box-shadow signals in page_data.keyboard_focus.
- build_findings may emit an observed, evidence-backed warning for sampled focused elements with no detectable outline or box-shadow. This is a heuristic signal, not a WCAG result.
- The screenshot is captured before keyboard traversal. Focus sampling is bounded to 40 steps and stops on end-of-document or a repeated focus candidate.
- Reverse traversal, shadow DOM, pseudo-element/border-based indicators, screen-reader behavior, and full WCAG conformance are outside current scope.

## Current QA baseline (supersedes earlier historical counts)

As of 2026-12-13, the complete core suite has 57 passing tests; Django system checks are clean; migration drift check reports no changes; frontend production build and website-audit Playwright E2E pass. Git initialization, remote configuration, and deployment remain intentionally pending.


## Evidence-backed report exports (verified 2026-12-13)

- GET /api/audits/{audit_id}/export/?format=html|json|md returns a versioned report for the owner-scoped audit record.
- JSON preserves structured result data; Markdown summarizes scope, findings, impact, recommendations, evidence provenance, crawl details, and captured page data.
- HTML is self-contained and escapes all untrusted page/finding values. It has a restrictive CSP, nosniff, and private no-store headers.
- Common credential-like URL query parameters are recursively redacted from exported result values.
- The prospect UI links to all three formats. Unsupported formats are rejected; production export requires authentication and uses the existing owner filter.
- Current complete core suite: 63 passing tests; Django check, migration drift check, frontend production build, and website-audit Playwright E2E pass.


## Deeper SEO, structured-data shape, and resource signals (verified 2026-12-13)

- Canonical URLs are checked for HTTP/HTTPS validity and same-origin status.
- Open Graph og:url and og:image are extracted; URL syntax and og:url origin consistency are checked. External image availability is not fetched or inferred.
- JSON-LD parsing records syntax errors and a basic count of detectable @type nodes/blocks without types. No schema.org or remote-context validation is claimed.
- Resource/performance heuristics use one browser sample: resource entry count >=80, known resource transfer >=3 MiB, TTFB >1,000 ms, and FCP >3,000 ms. Cross-origin timing restrictions can hide bytes; findings use conservative confidence.
- UI exposes these metrics. All findings remain deterministic observations with source URL and timestamp.
- Current complete core suite: 66 passing tests; Django check, migration drift check, frontend production build, and website-audit Playwright E2E pass.


## Manual prospect CSV intake (verified 2026-12-13)

- POST /api/prospects/import/preview/ parses UTF-8 CSV without writing records; POST /api/prospects/import/commit/ re-parses and rechecks before writing.
- Limits: 1 MiB request body and 500 data rows. Company name is required. Supported fields: website, domain, contact name/role, LinkedIn profile URL, source URL, and notes.
- Duplicate detection is owner-scoped and uses normalized domain/website host and normalized LinkedIn profile URL. Company-name-only matching is deliberately not used to avoid false positives.
- Preview distinguishes ready, duplicate, and invalid rows. Commit skips duplicates/invalid rows and creates a non-verified ProspectEvidence provenance record for each imported prospect.
- Imported values are user-provided and remain unverified. No public source is scraped or independently asserted.
- The frontend provides file selection, preview, duplicate review, and explicit commit. Preview never mutates the database.
- Auth and CSRF behavior follows the CRM development policy: DEBUG-only CSRF exemption, production authentication required.
- Current verification: 78 core tests, clean Django check, no migration drift, frontend production build, and Playwright E2E for preview/commit/cleanup.


## Manual evidence provenance timestamps

- Owner-entered evidence records an explicit observation timestamp. An omitted timestamp defaults to capture time; invalid supplied timestamps are rejected.
- Server-controlled metadata records the capture method and owner verification state. User metadata cannot override those fields.
- CSV import time is stored separately in evidence metadata and is not conflated with source observation time.
- Prospect evidence cards display the observation timestamp. This is provenance metadata, not independent source verification.
- Verified by the 76-test core suite, Django checks, migration drift check, frontend build, and website/CSV import E2E.


## Owner-directed public source review and CSV header handling

- The evidence UI opens an owner-supplied HTTP/HTTPS source URL in a new tab only after an explicit click. It rejects non-HTTP(S) schemes and embedded URL credentials in the client-side gate.
- No automatic fetch, scraping, or source verification occurs through this action. The owner reviews the source and enters notes; the server stores capture time and provenance metadata.
- CSV header names are normalized for spaces and hyphens. Unsupported columns are returned in preview and shown to the owner; they are not silently imported.
- Verification: 78 core tests, Django check, migration drift check, frontend production build, and CRM/CSV/website audit Playwright E2E pass.


CSV duplicate matching additionally normalizes LinkedIn profile URL host variants, path casing, trailing slashes, and tracking query parameters. Regression coverage is included in the 78-test core suite.


## Controlled CSV lead intake

The Prospect API supports a two-step CSV preview/commit flow. The parser accepts UTF-8 with optional BOM, enforces 1 MiB/500-row limits, requires a company name, maps known aliases, and reports ignored columns. Preview performs validation and owner-scoped duplicate checks without persistence. Duplicate keys are normalized company domain and LinkedIn profile URL; other-owner records are excluded.

Commit re-parses and re-validates the CSV, skips invalid/duplicate rows, and creates Prospect plus unverified provenance evidence in a database transaction. Evidence records source URL, manual CSV capture method, row number, verification state, and import timestamp. Production authentication and CSRF protections remain active.

The React import dialog provides preview/commit, duplicate and invalid states, ignored-column warnings, bounded row display, initial focus, focus containment, Escape close, and focus restoration. Playwright verified the complete flow. The 78-test backend suite and frontend production build pass.


## Controlled source-type registry

GET /api/prospects/source-policy/ exposes a central source taxonomy and collection boundaries. All types require owner review; unattended third-party crawling is disabled and LinkedIn scraping is prohibited. Manual evidence creation validates source_type against the registry and stores source_type, capture_method, and verification_status as server-controlled metadata. Prospect detail serializes only selected provenance fields, not arbitrary metadata. The evidence UI consumes the registry and displays localized labels. CSV-import evidence remains source_type=other until classified.

The 82-test core suite, Django checks, migration drift check, frontend production build, and all four Prospect/CSV/audit/crawl Playwright E2E flows pass.


## Evidence-linked Company Intelligence

ProspectInsight stores structured company claims across business model, industry, products/services, target market, geography, company size, technology, differentiators, and other. Every insight requires evidence belonging to the same Prospect. Evidence deletion cascades dependent insights; Prospect deletion remains safe. Verified insights require owner-verified evidence. Confidence is bounded to 0..1.

GET/POST /api/prospects/<id>/insights/ exposes owner-scoped claims. Prospect detail includes source type, source URL, and evidence title for traceability. The React Company Intelligence tab is manual-only and distinguishes observed, hypothesis, and verified claims; the verified option is gated by evidence verification. No AI claims are generated or persisted automatically.

Migrations: 0007_prospectinsight and 0008_alter_prospectinsight_evidence. All 82 tests passed across isolated test batches; all four browser E2E workflows passed; Django checks, migration drift check, and frontend production build are clean.


## Opt-in AI-assisted Company Intelligence suggestions

POST /api/prospects/<id>/insights/suggest/ accepts 1-5 owner-selected evidence IDs. It sends only bounded owner-entered notes and provenance fields to the configured AI provider after an explicit UI confirmation. It does not browse or fetch source URLs. Model output must be JSON; each suggestion must reference a selected evidence ID and contain a verbatim supporting quote. The server validates ID membership, category, confidence, exact quote inclusion in the submitted excerpt, and duplicate claims. Invalid suggestions are discarded.

The endpoint returns provider/model and draft suggestions with persisted=false. It never creates database records. The UI displays the provider/model and evidence quote; an owner must move a suggestion into the claim form and submit it. Provider calls were mocked in automated tests and browser E2E; no real AI request was made during QA.

Six AI suggestion tests pass. Total test coverage: 88 tests passed across isolated batches. Django checks, migration drift, frontend build, and all four browser E2E workflows pass.


## Verified model catalog and Chat UI

The current Google models.list() endpoint returned HTTP 403 in the development environment. The backend no longer treats a failed catalogue request as proof that a model is available. The picker exposes only the allowlist of previously smoke-tested Gemini models: gemini-3.8-flash and gemini-3.5-flash-lite. Empty groups are hidden. Streaming and non-streaming chat reject IDs outside this allowlist. Definitive 404 errors quarantine a model for 24 hours; transient errors do not.

The UI renders model output with safe GitHub-Flavored Markdown and syntax highlighting. Raw HTML is not enabled. Code blocks and assistant messages have copy controls. Markdown rendering is lazy-loaded to keep the initial bundle below 300 KB. The current build produces a 291 KB initial JS chunk and a 333 KB Markdown chunk.

GPT-6 Luna is not connected. ChatGPT app access and API usage are separate; an official OpenAI API adapter would require a separately configured API key and billing. No unofficial ChatGPT session automation is used.


## Office attachment archive hardening (verified 2026-12-13)



DOCX/XLSX uploads are inspected as ZIP/OOXML containers before parsing. The validator rejects malformed archives, missing OOXML core members, duplicate/encrypted entries, unsafe paths, more than 2,000 entries, entries over 12 MiB expanded, total expansion over 24 MiB, and compression ratios over 100:1. XML DTD/entity declarations are rejected and ZIP member CRC/integrity is checked before parser handoff. Extraction is further bounded to 2 MiB of text, 20 sheets, 10,000 rows per sheet, 100 columns per sheet, and 100,000 aggregate cells. The 12 MiB upload limit is checked against bytes actually read, even if a client underreports size.



Regression tests include valid DOCX/XLSX extraction and malicious/malformed archive cases. The focused AI/conversation tests and all Prospect, website-audit, streaming, and summary batches passed: 110 tests across isolated runs. The monolithic core test command exceeded the 120-second remote execution limit, so no single-run full-suite pass is claimed. Django checks, migration drift check, and frontend production build pass.



## Production settings hardening (verified 2026-12-13)

DEBUG defaults to false. A non-debug startup requires an explicit DJANGO_SECRET_KEY and DJANGO_ALLOWED_HOSTS; the development fallback secret is restricted to DEBUG mode. Non-debug defaults enable secure session/CSRF cookies, HttpOnly session cookies, SameSite=Lax, nosniff, same-origin referrer policy, and DENY framing. Local Vite CORS defaults are not applied in production. CSRF_TRUSTED_ORIGINS is configurable. DRF's default permission class is IsAuthenticated, while existing Django function views also perform explicit session-authentication checks. CSRF exemptions remain DEBUG-only.

Tests verify fail-closed production settings, cookie defaults, CORS defaults, DRF permissions, and existing authentication/CSRF behavior. Latest focused run: 43 passing tests; broader isolated regression batches: 113 tests passed. Django checks and migration drift checks are clean.

Django's deployment check still requires a real high-entropy secret and host-specific HTTPS redirect/HSTS configuration. Do not enable HSTS until permanent HTTPS and subdomain behavior are confirmed. The product has no dedicated owner login/session UI yet; production API access is gated but the complete owner sign-in workflow remains a release blocker.



## Company Intelligence extraction quality telemetry and review (2026-12-13)

Every owner-triggered AI extraction run creates a ProspectInsightSuggestionRun containing provider/model, generation latency, provider-reported token usage, evidence/candidate counts, validated suggestion counts, and quote-grounding counts. Quote grounding is computed separately: a candidate must reference selected evidence from the same prospect and contain a supporting quote (at least 12 characters after whitespace/case normalization) found in the exact excerpt submitted to the model. This is a provenance check, not a factuality or semantic-entailment score.

Each valid draft receives a SHA-256 fingerprint. ProspectInsightSuggestionReview stores only the run, existing evidence relation, fingerprint, decision, and review timestamp. It does not duplicate prompts, source content, quotes, or generated claim text. The owner-scoped review endpoint supports accept/reject and calculates acceptance rate. Prospect detail returns the last ten run summaries; the Company Intelligence UI displays current metrics, reviewer controls, and history.

Migrations 0009 and 0010 add the telemetry/review tables and quote-grounded count. Automated tests use mocked provider output; no live provider call is part of QA. The dedicated suggestion tests and Company Intelligence/settings regression batch passed (18 total); Prospect Playwright E2E and frontend production build passed. QA records were cleaned. This telemetry is not a benchmark of model factuality; owner-reviewed results on controlled evidence are still required.

## Strategy Memory and Outcome Analytics

StrategyMemory is owner-scoped durable strategy knowledge, separate from chat history and prospect evidence. It supports four typed categories (lead_source, outreach, qualification, positioning), editable descriptive fields, confidence, and active/retired state. It records owner-authored lessons; it is not automatically inferred from conversations or AI output.

API:
- GET/POST /api/strategy-memory/
- PATCH/DELETE /api/strategy-memory/<uuid>/

Outcome analytics are read-only:
- GET /api/analytics/outcomes/
- Aggregation is scoped to the current owner.
- The latest ProspectOutcome by occurred_at, then primary key as a deterministic tie-breaker, is selected per prospect for summary counts and won-value totals.
- Source grouping uses the safely parsed hostname of the prospect's supplied source_url; malformed or missing URLs are grouped as unspecified.
- Channel grouping counts distinct prospects with recorded ProspectInteraction rows for each channel and joins their latest outcome.
- The response includes its methodology and must be interpreted as descriptive association, not causal attribution. Missing or incomplete interaction/outcome records can bias comparisons.
- No Opportunity Score is calculated by this module. The score remains blocked pending an explicit, evidence-based formula and validation.

The React Strategy workspace provides CRUD for StrategyMemory and read-only display of outcome summaries, source aggregates, and channel aggregates. No AI provider is called by these endpoints or this workspace.

### Frontend workspace scrolling and visual system (2026-12-13)
- The app shell remains a fixed-height flex layout with its sidebar and topbar retained. Chat owns its own chat-scroll region; Prospect and Strategy workspaces must be wrapped in workspace-scroll, a flex child with min-height: 0 and overflow-y: auto. Do not place tall workspace content directly in main-panel without this scroll boundary.
- The electric-blue visual system is centralized in frontend/src/Redesign.css and imported after the workspace styles. It uses CSS gradients, restrained glow, glass surfaces, and reduced-motion support; no WebGL/canvas effect is required.
- Owner profile line-separated fields use actual newline characters in both directions. Keep splitLines and the textarea value join delimiter symmetric so Enter creates one array entry per line.
- Suggested owner-profile defaults may be expanded, but must never overwrite an existing owner-confirmed profile.


## Assistant-first interface and saved audit access

The assistant workspace is the primary interaction surface. The home view includes a dedicated URL field that starts the bounded crawl and AI analysis directly. Secondary owner-profile and Strategy Memory editors are collapsed by default and remain optional. The shared top-bar help dialog explains the active workspace, while top-edge toast notifications provide feedback for important mutations.

Website audits are owner-scoped and can be listed from the GET /api/audits/ endpoint. The assistant's saved-report dialog opens an existing audit through the owner-scoped detail endpoint without repeating the crawl. Persisted AI analysis is included in the HTML and Markdown report exports as well as the structured JSON result.

The latest interface uses a restrained near-black, blue-accented editorial workbench rather than the earlier neon/glass orb treatment. frontend/src/Identity.css is the final identity layer imported after the legacy workspace styles.


## AI decision transparency

Ranked website opportunities include a priority rationale and a confidence rationale. The former explains why an opportunity ranks where it does against the supplied observations; the latter names supporting evidence and important gaps. The confidence number remains a qualitative model estimate, not a calibrated probability. Both rationales are bounded by server-side length limits and included in sanitized report exports.
