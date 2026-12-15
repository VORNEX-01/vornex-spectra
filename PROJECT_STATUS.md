# PROJECT STATUS â€” VORNEX SPECTRA

Last updated: 2026-12-13



## Product direction

- Private owner-operated workspace for VORNEX client acquisition; not a public SaaS.

- No mandatory paid APIs, hosting, or local LLM.

- Cloud AI, browser-based research, evidence-first analysis, and owner-controlled outreach.

- Simple interaction: paste a URL, describe a goal, or attach files/images; SPECTRA handles the workflow and asks only for genuinely missing inputs.



## Stack and environment

- Backend: Django 6.1 / Django REST Framework.

- Frontend: React 19, TypeScript, Vite 8.

- Browser automation: Playwright.

- Database: SQLite locally; PostgreSQL supported through environment configuration.

- Python 3.12.10, Node.js 24.11.0, Git 2.52.0.

- Project path: F:\PROJECTS\VORNEX-SPECTRA.

- Development device: Windows 11 DESKTOP-KB33KGH via Desktop Alsalibi.



## AI provider decision

- Initial primary: Google Gemini API via Google AI Studio.

- Selected initial model: gemini-3.8-flash, subject to availability on the user's AI Studio project and validation with a live API key.

- Reason: free-tier access, multimodal input, suitable latency/capability balance, and one-key onboarding.

- Privacy caveat: Google states that free-tier content may be used to improve products. Do not send sensitive client/private data until privacy requirements are reviewed or an appropriate paid tier is selected.

- Provider-agnostic interface and routing implemented. Fallback chain is configurable but intentionally empty until a second provider/key is configured and benchmarked.

- Groq / OpenRouter remain possible fallback candidates; not required for initial setup.

- No API key has been created or stored yet. Never send a key in chat; add it only to the local .env file.



## Completed foundation

- Django project, core app, REST framework, CORS, dotenv, PostgreSQL driver and Playwright installed.

- React + TypeScript + Vite scaffold installed.

- SQLite migrations and health endpoint.

- .gitignore, .env.example, README, architecture and status documents created.

- Git repository has not been initialized.



## AI gateway and chat

- Provider contract, Gemini adapter, provider registry, router, normalized error types, request/response types and token-usage metadata implemented.

- Retry/fallback only for transient rate-limit and provider-availability errors. Authentication and malformed-request errors do not silently fall through.

- Gemini SDK installed (google-genai).

- Model configurable through GEMINI_MODEL; default gemini-3.8-flash.

- GET /api/ai/status/ reports provider configuration without exposing secrets.

- POST /api/ai/chat/ accepts prompt and up to 5 attachments.

- Supported attachments: JPEG/PNG/WebP, PDF, DOCX, XLSX, TXT, Markdown, CSV, JSON, LOG.

- Per-file limit 12 MB; total attachment limit 20 MB.

- Images and PDFs are passed as multimodal parts; DOCX/XLSX and text formats are extracted to text.

- Conversation and ChatMessage database models created; messages are stored and recent conversation context is sent with follow-up prompts.

- GET /api/ai/conversations/ lists recent conversations; GET /api/ai/conversations/{id}/ loads a conversation.

- Initial Persian SPECTRA system instruction emphasizes evidence, uncertainty, and owner approval.

- Local chat endpoints are enabled in DEBUG; production requests require authentication. Production deployment must add a proper owner login/session and CSRF flow before exposure.



## Frontend

- Replaced default Vite starter with a custom responsive dark workspace/chat UI.

- Added Persian RTL layout, VORNEX visual identity, prompt suggestions, responsive sidebar, recent conversation list, file picker, API connection status and chat integration.

- Conversation list loads from the backend; message history is persisted in SQLite.

- UI opened and visually inspected in the paired browser. Local frontend and backend are running for development.

- The frontend production build passed after UI and conversation-history changes.



## Latest validation

- python manage.py test core: 8 tests passed.

- python manage.py check: passed.

- python manage.py makemigrations and migrate: passed.

- npm run build: passed.

- GET /api/ai/status/: HTTP 200; reports Gemini not configured.

- GET /api/ai/conversations/: HTTP 200; empty list as expected for a fresh database.

- POST /api/ai/chat/ without a key returns the expected 503 ai_not_configured response.

- No live Gemini generation request has been made because no API key exists.



## Security / product boundaries

- API keys remain server-side and out of Git.

- No outreach message is sent or published without explicit owner approval.

- No active penetration test without site-owner authorization.

- No prohibited LinkedIn scraping or access-control bypass.

- Every material website finding must be grounded in evidence, source URL and timestamp.

- Separate facts, observations, and hypotheses. No invented findings.

- The current local development API is not production-ready; authentication, secure deployment configuration, rate limiting, and upload hardening are still required.



## Next milestones

1. Add the Gemini API key to the local .env and run a real text + image + PDF integration test.

2. Add structured owner/prospect memory, separate from conversation history.

3. Build lead intake, prospect research, website browser audit and evidence capture.

4. Benchmark model quality on real SPECTRA tasks; add fallback only if it improves reliability without adding unnecessary setup.

5. Add single-owner authentication and deployment hardening before any public deployment.



## Local configuration

- Local .env file has been created with a generated Django secret and an empty GEMINI_API_KEY field. The key must be entered locally, never in chat.

- Local frontend and backend development servers are responding on ports 5173 and 8000.



## Live Gemini connection verification — 2026-12-13

- User entered the Gemini API key directly into the local .env file; key value was not displayed or copied into chat.

- Restarted Django so the updated environment was loaded.

- GET /api/ai/status/ returned configured=true for Gemini.

- Real POST /api/ai/chat/ returned HTTP 200 with a valid generated response; provider=gemini; model=gemini-3.8-flash.

- API key remains local; do not expose it in logs, screenshots, Git or chat.



## Chat workspace upgrade — 2026-12-13

- Rebuilt chat UI with larger typography, stronger contrast, layered glass surfaces, gradient accents, subtle orbital animation, and improved responsive layout.

- Improved Persian RTL and mixed-script handling: composer and message content use automatic direction with plaintext bidi isolation.

- Added model picker populated dynamically from Gemini API model catalogue; Gemini 3.8 Flash remains the default. Model selection is persisted per conversation and passed to the provider.

- Added conversation rename and delete endpoints, UI actions, and confirmation before permanent deletion.

- Conversation history is isolated by conversation ID; up to the latest 40 messages are currently included in each follow-up request.

- Added tests for listing, loading, renaming, deleting conversations and validation. 13 backend tests pass; Django check passes; frontend production build passes.

- Live frontend and backend development servers respond on ports 5173 and 8000. Browser screenshot inspected after refresh.

- Gemini API catalogue is filtered to text-capable model families; removed legacy 2.5 and retired Argon entries observed returning 404 for this API key.

- Verified an additional live generation through gemini-3.5-flash-lite. A gemini-2.5-flash probe returned 404 (retired for new users); do not offer it.

- Live rename and delete smoke tests passed after adding development-only CSRF exemption to conversation mutation endpoint.

- Known gap: uploaded file bytes are processed for the current request, but only filenames are persisted in chat history. Historical image/PDF rehydration and long-term conversation summarization remain future work; do not claim complete persistent multimodal memory.

- Current conversation context sends up to 40 previous text messages, isolated by conversation ID; it is not an unlimited context window.



## Product direction guardrail (2026-12-13)

Authoritative mission, architecture rules, cross-model memory requirements, capability-based model grouping, evidence rules, priorities, and incomplete features are documented in docs/PRODUCT_CHARTER.md. Read it before every future review or implementation milestone. It supersedes conflicting older product-direction notes above.

Current objective: private AI execution assistant for VORNEX international client acquisitionâ€”not merely a chatbot. Preserve shared context across model switches inside each conversation; isolate conversations and prospects.



## UI refinement (2026-12-13)

Added docs/PRODUCT_CHARTER.md as the authoritative product north star and linked it from this status file. Reduced desktop sidebar default width, enabled desktop horizontal sidebar resizing, reduced composer height and textarea growth, and reduced attachment/send button and starter icon dimensions. Replaced provider-branded Gemini connection label with generic Persian AI-connected wording. Frontend TypeScript/Vite production build passes after these changes. Browser visual verification and capability-grouped model selector are still pending.

## Milestone update â€” capability picker and persistent conversation attachments (2026-12-13)

Verified implementation:

- Gemini catalogue entries now include capability and group metadata. The live catalogue returned 19 chat models; the configured default is marked recommended. Pro/Thinking and Gemini 4 model IDs are grouped as advanced reasoning; Flash/Flash-Lite are grouped as fast. These are catalogue classifications, not benchmark claims.

- Model picker has separate tabs for Recommended, Advanced Reasoning, Fast, General, and Image Generation. Image Generation is explicitly shown as not connected; no unsupported image model is falsely offered as chat.

- AI models endpoint reports capability availability and default model. Live endpoint returned 19 chat models and image_generation.available=false.

- Added ChatAttachment model and migration core/0003_chatattachment.py. Uploaded files are stored under private local storage/conversations/<conversation-id>/ and linked to their originating user message. The storage root is ignored by Git.

- On later turns, up to five recent attachments from the same conversation are reloaded and reprocessed, with a combined 20 MB context cap. Other conversations files are never queried. Conversation detail returns persisted attachment names.

- Added cleanup signal for attachment files on deletion.

- Frontend welcome area and starter cards compacted so all four starter actions fit in the visible viewport at the tested desktop size. Model groups and generic AI connection label are in place.

Verification:

- Backend: 17 tests passed, including persistent attachment retrieval, conversation isolation, unsupported file rejection, and a mocked two-turn test proving an attachment remains available after switching from gemini-3.8-flash to gemini-3.1-pro-preview.

- Django system check: no issues.

- Frontend TypeScript/Vite production build: successful.

- Live model endpoint: HTTP 200; 19 catalogue chat models returned; image generation explicitly unavailable.

- Browser screenshot checked after restarting Vite; welcome cards fit without being clipped. Composer remains compact.

Still incomplete / not to be claimed:

- No semantic rolling summary yet; prompt history remains limited to 40 messages. Persistent attachments currently reload the five most recent user attachments within the 20 MB cap.

- Model groups are heuristic labels based on model IDs/catalogue, not comparative benchmark results. A model appearing in catalogue is not proof every request will pass quota or permissions.

- Image generation provider/integration is not connected.

- Streaming, structured owner/prospect/task/strategy memory, lead discovery, company intelligence, real website audit/reporting, outreach workflow, owner authentication, production security hardening, Git remote, and deployment remain pending.

- Full browser interaction testing of every model picker tab and resize-handle persistence remains pending.

- Follow-up UI refinement: sidebar now uses an auto flex basis so the native horizontal resize handle can actually change its width; model menu opens on the group matching the currently selected model.

- Binary uploads now validate JPEG/PNG/WebP/PDF magic signatures against declared MIME types before accepting them. This is a basic content check, not a full malware scan.

- Attempted automated Playwright UI smoke test, but the paired Windows machine has no installed Playwright browser binary. Manual browser screenshot verification succeeded; automated interaction coverage remains pending.

## Milestone update â€” rolling conversation continuity summary (2026-12-13)

- Conversation now stores context_summary and summary_message_count. Migration core/0004_conversation_context_summary_and_more.py applied successfully.

- The same summary is injected into the prompt regardless of which compatible chat model is selected. Raw history still includes the latest 40 messages.

- After a conversation exceeds 40 messages, an incremental summary update is attempted only when at least 20 additional messages have accumulated; the newest 20 messages remain in raw history. The summary includes goals, decisions, facts, current state, open tasks, constraints, and approvals.

- Summary generation uses the selected model and therefore incurs an additional model request only at summary checkpoints, not on every turn. If summarization fails, the existing summary and source messages remain intact; the normal chat response is not discarded.

- Added tests for incremental summary boundaries and retention of recent raw messages.

- Latest verification: 19 backend tests passed; Django check clean; migration drift check reports no changes; frontend production build successful.

- Correction to prior limitation note: rolling summary now exists in extractive-by-transcript / model-generated incremental form. It has not yet been stress-tested on very long conversations or benchmarked for summary fidelity; keep raw source messages as the audit record.

## Milestone update â€” streaming chat responses (2026-12-13)

- Added Gemini generate_content_stream integration and a dedicated POST /api/ai/chat/stream/ endpoint using Server-Sent Events.

- Frontend now reads streamed deltas and renders assistant text incrementally; it handles completion, stream errors, and preserves the conversation ID even when a stream fails after the user message was saved.

- Streaming path uses the same conversation summary, last 40 raw messages, selected model, and persisted same-conversation attachments as the non-streaming path.

- Streaming response persistence occurs after successful completion. Failed streams emit an error event; the user message and uploaded files remain saved for retry/continuation.

- Added a mocked streaming endpoint test verifying delta events and final assistant-message persistence.

- Latest verification: 20 backend tests passed; Django system check clean; no pending migrations; frontend production build successful; frontend and model API health checks returned HTTP 200.

- Limitation: streaming was validated with a mocked provider, not yet with a live Gemini streaming request. Non-streaming endpoint remains available as fallback.

- Live Gemini streaming verification completed successfully: POST /api/ai/chat/stream/ returned HTTP 200 and text/event-stream; a real Gemini 3.8 Flash request emitted STREAM_OK, completion event was received, and the temporary test conversation was deleted.

- Fixed a development-only CSRF exemption omission on the new stream endpoint. Streaming endpoint is now included in the DEBUG-only exemption; production CSRF/auth protections remain required and are not bypassed.

## Milestone update â€” prospect pipeline and evidence-backed CRM data layer (2026-12-13)

- Added persistent Prospect, ProspectEvidence, ProspectFinding, OutreachDraft, ProspectInteraction, and ProspectOutcome models in migration core/0005_prospect_outreachdraft_prospectevidence_and_more.py.

- Added owner-scoped JSON API routes: GET/POST /api/prospects/, GET/PATCH/DELETE /api/prospects/<id>/, and POST endpoints for evidence, findings, outreach drafts, interactions, and outcomes.

- Prospect details return linked evidence, findings, outreach drafts, and activity/outcome counts. Findings can reference only evidence belonging to the same prospect. Outreach is always created as draft; this API does not send anything.

- Opportunity score is constrained to 0â€“100; evidence and finding confidence are decimal-validated. Outcome recording updates the prospect pipeline stage for won/lost results.

- Added Django admin views for prospect, evidence, finding, outreach, conversation, and activity records.

- Added owner-isolation and workflow API tests. Latest verification: 25 backend tests passed; Django system check clean; no pending migrations; frontend production build successful.

- These are data/API foundations only. There is not yet a prospect management UI, public lead discovery automation, company enrichment, automated evidence capture, or scoring algorithm. Scores must not be presented as AI-calculated until implemented and verified.

- Corrected model capability availability reporting: a default model placeholder no longer makes chat appear connected when no API provider is configured; availability now reflects actual provider configuration.





## Milestone update — Prospect workspace UI and CRM hardening (2026-12-13)

- Reconciled docs/PRODUCT_CHARTER.md with the verified implementation. The prior charter's gap list incorrectly described streaming, rolling summaries, persistent attachments, and the CRM API as not implemented; it now reflects current reality and distinguishes implemented work from remaining gaps.

- Added a dedicated Prospects workspace to the React app and sidebar navigation. It includes prospect search/status filtering, create/edit/delete, detail view, manual pipeline status updates, evidence records, findings, outreach drafts, interaction logging, and outcome recording.

- Prospect opportunity score is shown as manual/recorded data only; the UI explicitly states that automated scoring is not implemented. No score is invented.

- Evidence UI distinguishes verified from unverified records. Findings preserve observed/verified/hypothesis/disputed state and can link only to evidence belonging to the same prospect.

- Outreach UI saves drafts only and explicitly states that no message is sent.

- Extended prospect detail API to return actual interaction and outcome history, not only counts.

- Hardened evidence/finding confidence parsing and outcome value validation. Malformed confidence values and negative outcome amounts now return HTTP 400 rather than causing unhandled server errors.

- Added automated tests for interaction/outcome detail serialization and invalid numeric inputs.

- Verification on 2026-12-13: 27 backend tests passed; Django system check clean; migration drift check reports no changes; React TypeScript/Vite production build successful.

- Opened the live development frontend in the paired browser and visually inspected the new Prospects workspace/form layout. This is a visual smoke check only; automated browser interaction testing remains pending.

- No Git repository/remote or deployment has been created. No production readiness is claimed.





## Browser workflow verification and CSRF correction (2026-12-13)

- Automated Playwright browser testing now runs against the installed Microsoft Edge channel; the project-pinned Playwright Chromium binary is not installed. No separate browser download is required for current local testing.

- Added scripts/prospects_e2e.py as a repeatable browser smoke test. It creates a temporary prospect, exercises create, evidence, finding, outreach draft, interaction, and outcome workflows, then deletes the temporary record.

- First end-to-end attempt exposed HTTP 403 on prospect mutations because the local development UI has no login/session flow yet. Added CSRF exemption to prospect mutation views only when DEBUG=True, matching the existing development chat behavior. Production retains CsrfViewMiddleware.

- Added a regression test confirming prospect mutations are still rejected by CSRF middleware when DEBUG=False.

- Full Edge + Playwright workflow passed: CREATE, EVIDENCE, FINDING, OUTREACH DRAFT, INTERACTION, OUTCOME; temporary prospect cleanup returned HTTP 200. Follow-up GET /api/prospects/ returned an empty list.

- Backend suite: 28 tests passed. No production CSRF bypass was introduced.

- Corrected backend settings fallback default: AI_FALLBACK_PROVIDERS now defaults to an empty list unless explicitly configured in .env; no implicit Groq fallback is enabled.





## Milestone update — Initial passive website intelligence (2026-12-13)

- Added WebsiteAudit persistence with owner/prospect association, status, HTTP response metadata, structured results, private screenshot storage, timestamps, and screenshot cleanup on audit deletion.

- Added POST/GET /api/audits/, GET/DELETE /api/audits/<id>/, and owner-scoped private screenshot retrieval.

- Implemented a real Playwright single-page inspection service. Local development uses the installed Microsoft Edge channel; a real request to https://example.com/ returned HTTP 200, captured the page title and DOM metadata, generated deterministic findings, and produced a PNG screenshot.

- Initial deterministic checks cover HTTP status, title/meta description, canonical URL, H1 structure, document language, mobile viewport, missing image alt text, unnamed buttons, unlabeled form inputs, and selected passive security headers. Navigation timing and transfer-size signals are captured without claiming Lighthouse-equivalent scores.

- Security guardrails: HTTP/HTTPS only; standard ports only; reject credentials and sensitive query parameters; reject private, loopback, link-local, reserved, and non-public DNS answers; pin the selected public IPv4 in Chromium host resolution; block other hostnames, WebSockets, non-GET/HEAD methods, and excessive requests; disable downloads/service workers; no forms or active security testing.

- When attached to a prospect, the audit creates a source-backed, unverified website evidence record and links deterministic observed findings to that evidence. Prospect detail returns the latest ten audit summaries.

- Added UI tab for website inspection, live findings/metrics, private screenshot viewing, and persisted audit history.

- Added repeatable Edge + Playwright end-to-end scripts: scripts/prospects_e2e.py and scripts/website_audit_e2e.py. The website script verifies audit execution, screenshot access, audit history after page reload, and cleanup.

- Website audit UI E2E passed against example.com: HTTP 200, seven deterministic findings, private screenshot retrieval successful, persisted history reloaded successfully; both temporary audit and prospect were deleted.

- Unit/API tests cover URL restrictions, mixed public/private DNS rejection, sensitive query rejection, deterministic finding provenance, audit persistence, prospect evidence linking, screenshot retrieval/deletion, and invalid targets.

- Remaining scope: single-page inspection only. Multi-page crawling, broken-link checks, deeper accessibility/performance analysis, exportable reports, and production egress isolation remain future work.





## Health endpoint accuracy correction (2026-12-13)

- Found a stale hardcoded health response claiming AI was not configured, despite the Gemini provider being configured and /api/ai/status/ reporting true.

- Health endpoint now derives ai_provider_configured from the actual provider registry status without exposing secrets.

- Added tests for both configured and unconfigured provider states.

- Live GET /api/health/ now returns HTTP 200 with ai_provider_configured=true.





## Final verification checkpoint (2026-12-13)

- Backend test suite: 38 tests passed.

- Django system check: clean.

- Migration drift check: no changes detected.

- Frontend TypeScript/Vite production build: successful.

- Both browser E2E scripts passed before the health-only backend correction; prospect and website-audit temporary records were cleaned up.

- Live health endpoint returns HTTP 200 and ai_provider_configured=true. The key value is never returned.

- Development API and browser UI remain local; no Git repository, remote, or deployment has been created.





## Milestone update - bounded same-host website crawler (2026-12-13)

- Extended Playwright DOM extraction to capture a bounded set of absolute HTTP(S) anchor URLs.

- Added inspect_website_crawl with a breadth-first same-host crawl. It deduplicates URLs, strips fragments, validates every discovered target independently, and skips external hosts, unsafe/private targets, unsupported schemes, credentials, and sensitive query parameters.

- The main website-analysis flow defaults to 250 pages per run for predictable turnaround; the API accepts explicit limits from 2 to 5000. The crawler prioritizes the homepage, contact, services, pricing, about, products, and portfolio pages. It reports whether the page cap was reached and never labels a bounded crawl as exhaustive. Each page inspection continues to use the single-page passive browser policy: exact host, pinned public IPv4, GET/HEAD only, no WebSockets, no forms, and no active security tests.

- Crawl aggregates per-page URL/title/HTTP status, counts successful/failed inspections, and identifies visited internal destinations returning HTTP 4xx/5xx. Broken-link findings include the referring page and the observed HTTP response. This is bounded internal-page verification, not an exhaustive site-wide crawl.

- Added POST /api/audits/crawl/. Aggregate results and the root-page screenshot are persisted as a WebsiteAudit record; prospect-linked crawls create one source-backed evidence record and link observed findings.

- Added a crawl action to the prospect website-intelligence tab with page counts, failed-page count, discovered-link count, broken-link list, and inspected page list.

- Added unit tests for same-host-only traversal, broken internal destination detection, source-page provenance, page-limit validation, API persistence, and evidence linkage.

- Real Edge + Playwright UI E2E against https://www.python.org/ completed successfully: 8 pages inspected, 40 internal links considered, 0 broken internal destinations observed in that bounded sample. Temporary audit and prospect were deleted.

- Real Edge + Playwright UI E2E against https://example.com/ also passed in single-page crawl mode (one page; external navigation was not followed).

- Current limits: maximum 12 pages per API run, 8 from UI; 40 candidate internal links; root-page screenshot only; no JavaScript route discovery, sitemap parsing, robots.txt policy parser, or exhaustive link checking.





## Final verification checkpoint - bounded crawl (2026-12-13)

- Backend suite: 42 tests passed after the same-host crawler and link-count provenance correction.

- Django check: clean; migration drift check: no changes detected.

- Frontend TypeScript and Vite production build: successful.

- Prospect workflow E2E: passed.

- Single-page website audit E2E: passed, including screenshot access and persisted history.

- Multi-page crawl E2E on python.org: passed; 8 pages inspected, up to 40 same-host internal links considered, and no broken internal destinations observed in this bounded sample. This is not exhaustive site coverage.

- example.com crawl E2E: passed; only one page was eligible because its visible link points to an external host.

- QA cleanup verified: no temporary SPECTRA QA prospects and no remaining WebsiteAudit records.

- Live health endpoint returned HTTP 200 and AI provider configured=true.

- No migrations, Git remote, or deployment were created.





## Milestone update - robots.txt and sitemap-aware bounded crawling (2026-12-13)



- Added safe same-origin robots.txt retrieval using a validated target hostname and pinned public IPv4. Requests do not follow redirects and have bounded timeouts and response sizes.

- Added robots policy parsing for user-agent groups, Allow/Disallow, wildcard patterns, terminal anchors, and longest-specific-rule precedence. Matching policy is applied before crawling both sitemap candidates and discovered internal links.

- Missing robots.txt (404/410) is recorded as missing. Redirected, malformed, oversized, authentication-restricted, unreachable, and server-error policy responses fail closed rather than being silently bypassed.

- Added sitemap discovery from robots Sitemap directives, with /sitemap.xml as a fallback. Sitemap indexes are followed within a three-document cap; at most 2,000 URL locations are considered.

- Sitemap XML is limited to 1 MiB per document. DTD/entity declarations are rejected. Every location is validated, constrained to the exact target origin and scheme, normalized, deduplicated, and checked against robots rules.

- Crawl response now includes robots state/status, fetched sitemap documents, sitemap candidate and eligible URL counts, sitemap errors, and robots-disallowed URL count. Prospect UI displays the policy state and sitemap summary.

- Added tests for robots Allow/Disallow, wildcard and end-anchor matching, longest-match precedence, missing and fail-closed policy states, sitemap URL sets and indexes, DTD/entity rejection, same-origin filtering, private/cross-host URL rejection, deduplication, sitemap document caps, and crawler enforcement.

- Verification: 52 backend tests passed; Django system check clean; migration drift check reports no changes; frontend TypeScript/Vite production build successful.

- Live Playwright crawl E2E against python.org passed: 8 pages inspected, 40 internal links considered, 0 broken internal destinations in the bounded sample. robots.txt returned HTTP 200 and was applied. The fallback /sitemap.xml returned HTTP 404; no sitemap candidates were imported. Temporary QA audit and prospect records were cleaned up.

- No migration, Git remote, or deployment was created.





## Verification correction - robots/sitemap policy (2026-12-13)



- Added an explicit sitemap redirect regression test; cross-origin redirects are not followed.

- Final backend suite: 52 tests passed. Django system check clean; migration drift check reports no changes; frontend production build successful.

- Re-ran Playwright crawl E2E after the final UI and policy changes: PASS, 8 pages inspected, 40 internal links considered, 0 broken internal destinations in the bounded sample.

- QA cleanup rechecked: 0 temporary SPECTRA QA prospects and 0 WebsiteAudit records remain.





## Deeper passive SEO, accessibility, and performance signals (verified 2026-12-13)



- DOM extraction now captures Open Graph title/description, robots/googlebot directives and noindex, JSON-LD block count and JSON parse failures, main landmark count, heading-level skips, links without a detected accessible name, and a bounded sample of text contrast.

- Contrast sampling evaluates at most 100 visible-text candidates with directly computed opaque foreground/background colors. It uses 3:1 for large/bold text and 4.5:1 for other sampled text. Transparent/inherited/gradient backgrounds and many complex visual cases are skipped. This is a signal only, not a complete WCAG contrast audit.

- Performance extraction includes navigation TTFB, DOMContentLoaded, load-event timing when available, First Contentful Paint when available, resource entry count, resource initiator-type counts, and known resource transfer bytes. Browser cross-origin timing restrictions can hide transfer sizes; these values are not a Lighthouse score or full-page network accounting.

- Added deterministic observed findings for missing Open Graph title/description, declared noindex, skipped heading levels, missing main landmark, unnamed links, sufficiently repeated sampled low-contrast text, and invalid JSON-LD syntax. Findings include source URL and observation timestamp; contrast findings use lower confidence because sampling is incomplete.

- Crawl aggregate results now retain root-page page_data so the UI can display the same audit metrics after a crawl.

- Prospect UI exposes the added SEO/accessibility/performance metrics in the audit result.

- Verification: 54 backend tests passed; Django system check clean; migration drift check reports no changes; frontend production build passed. Single-page and crawler Playwright E2E both passed. python.org live inspection returned Open Graph metadata, one parseable JSON-LD block, a main landmark, no unnamed links, and timing/resource signals.

- Limits: no keyboard-driven focus-order simulation, no full WCAG audit, no Lighthouse-equivalent scoring, no exhaustive JSON-LD schema validation, and no active security testing.



- Documentation correction: earlier broad roadmap statements about deeper SEO/accessibility/performance checks are superseded by the verified implementation snapshot above; keyboard/focus testing, full WCAG, Lighthouse-equivalent scoring, and complete structured-data validation remain future work.

\n\n## Final QA - deeper passive audit signals (2026-12-13)\n- Backend suite: 54 tests passed. Django system check clean; migration drift check reports no changes.\n- Frontend TypeScript/Vite production build successful.\n- Prospect workflow E2E, single-page website audit E2E, and 8-page crawler E2E all passed after the final UI changes.\n- QA cleanup verified: 0 temporary SPECTRA prospects and 0 WebsiteAudit records remain.\n- Live python.org inspection confirmed extraction of Open Graph metadata, one parseable JSON-LD block, main landmark, accessible link names, navigation timings, and resource metrics.\n- No migration, Git remote, or deployment was created.\n

## Milestone: keyboard focus and focus-indicator sampling (verified 2026-12-13)

- Added real Playwright keyboard navigation to each single-page passive website inspection. The browser sends Tab only, up to 40 steps; it never presses Enter or Space and never activates links, buttons, or form controls.
- The audit records a bounded focus sequence with order, element tag/role/type, accessible-name approximation, safe URL origin/path (query and fragment omitted), tabindex, :focus-visible, computed outline, and box-shadow signals.
- Sampling records candidate/focused counts, missing-indicator count, cycle detection, and whether the step limit was reached. It stops at the document body or when the sampled focus sequence cycles.
- A deterministic observed finding is emitted when sampled keyboard-focused elements have no detectable outline or box-shadow while :focus-visible is active. Wording explicitly says "may lack" because this computed-style heuristic can miss border/pseudo-element indicators or misclassify complex designs. It is not a WCAG conformance verdict.
- The root screenshot is captured before Tab traversal so the saved screenshot remains a neutral page capture rather than showing the final focus state.
- Prospect audit UI now displays keyboard-focus counts and the sampled Tab sequence. The UI states that controls were not activated and the sample is not a full WCAG audit.
- Added unit tests for sequence order, missing-indicator reporting, cycle termination, and evidence provenance.
- Live https://example.com/ Playwright inspection returned HTTP 200; it detected one keyboard candidate and focused it with the browser's default visible outline. No focus-indicator finding was emitted for that sample.
- Latest QA: python manage.py test core â€” 57 tests passed; manage.py check clean; makemigrations --check --dry-run reported no changes; frontend npm run build passed; website-audit Playwright E2E passed including the new keyboard-focus UI assertions. QA prospect and audit records were deleted (HTTP 200 cleanup).
- Limitations: maximum 40 Tab steps; no Shift+Tab reverse traversal; no activation, no screen-reader testing, no shadow-DOM traversal, and no complete WCAG/2.2.1 audit. Focus indicator detection currently checks computed outline and box-shadow only.

## Documentation and status precedence

- This file's older introductory milestone notes contain historical snapshots and may describe features as pending even though later dated milestone sections implement them. The latest dated milestone entries and docs/PRODUCT_CHARTER.md implementation snapshot take precedence.
- Current verified project state remains local-only. Git has not been initialized, no remote exists, and no deployment has been performed.
- Next implementation milestone: export evidence-backed website audit reports as HTML, JSON, and Markdown.


## Milestone: evidence-backed audit report exports (verified 2026-12-13)

- Added owner-scoped GET /api/audits/{audit_id}/export/?format=html|json|md.
- JSON export includes a versioned report envelope, audit metadata, result data, evidence-backed findings, page metrics, keyboard focus sequence, and crawl details.
- Markdown export provides readable scope, audit metadata, findings, business impact, recommendations, evidence URLs/timestamps, crawl summary, and captured page data.
- HTML export is a self-contained styled report with audit metadata, finding cards, and captured page data; no external scripts, fonts, or resources are loaded.
- HTML values are escaped. The response includes a restrictive Content-Security-Policy, nosniff, private no-store caching, and attachment disposition.
- Exports recursively remove common credential-like URL query parameters (token, api_key, password, session, and related keys) from result evidence. This does not replace careful handling of sensitive content in source pages.
- Unsupported formats return HTTP 400. Audit lookup is owner-scoped; production requests require authentication. The export route does not mutate audit data.
- Prospect audit UI now exposes HTML, Markdown, and JSON download links.
- Added tests for all three formats, Markdown/HTML escaping, sensitive URL parameter redaction, unsupported formats, owner isolation, and production authentication.
- Latest QA: python manage.py test core â€” 63 tests passed; Django system check clean; migration drift check reports no changes; frontend TypeScript/Vite build passed; website-audit Playwright E2E passed and verified all three export endpoints and UI links. QA records were cleaned up.
- No migration, Git initialization, remote, paid service, or deployment was created.

## Next implementation focus

This next step was completed in the later dated milestone below; the current next focus is permitted lead intake and discovery foundations.


## Milestone: deeper passive SEO and performance signals (verified 2026-12-13)

- Canonical metadata now captures the declared URL, validates HTTP/HTTPS syntax, and records whether the canonical origin matches the inspected page. Invalid and cross-origin declarations are reported separately; cross-origin canonical may be intentional and is a review signal.
- Open Graph extraction now includes og:url and og:image. It validates URL syntax, checks og:url origin consistency, records whether an image is declared and whether its URL uses HTTP/HTTPS, and emits evidence-backed observations for missing or invalid values. The audit does not fetch external OG images or claim image availability.
- JSON-LD analysis now counts parseable blocks, syntax failures, detected @type nodes, and parsed blocks without a detectable @type. This is a basic shape signal only; it is not schema.org validation and does not dereference remote contexts.
- Added bounded browser-sample performance/resource observations: 80+ resource entries, 3 MiB+ known resource transfer, TTFB above 1,000 ms, and FCP above 3,000 ms. Findings explicitly describe a single browser sample and use lower confidence; cross-origin timing restrictions may hide transfer bytes.
- Prospect audit UI exposes canonical, Open Graph, JSON-LD shape, and performance metrics. All generated findings remain observed and include source URL and timestamp.
- Live Playwright inspection of https://www.python.org/ returned HTTP 200. It captured og:url and og:image, parsed one JSON-LD block with two detectable @type nodes, recorded 31 resource entries and 384,590 known resource bytes, TTFB 468 ms, FCP 1,828 ms, and 40 Tab focus steps from 148 candidates with no missing indicators in the sampled sequence. It observed that the inspected page did not declare a canonical link.
- Latest QA: python manage.py test core â€” 66 tests passed; Django system check clean; migration drift check reports no changes; frontend production build passed; website-audit Playwright E2E passed (HTTP 200, 11 findings in its test fixture, exports and focus UI verified, QA records deleted).
- Limitations: no full schema.org validator, no remote JSON-LD context fetch, no external og:image fetch, no repeated/controlled performance runs, no mobile device emulation, and no Lighthouse score.

## Next implementation focus

Continue strengthening the evidence layer and begin permitted lead intake/discovery foundations. Before any automated source integration, define allowed sources and collection boundaries; LinkedIn scraping remains prohibited. Do not implement opportunity scoring until its inputs and formula are explicit.


## Milestone: permitted manual lead intake via CSV (verified 2026-12-13)

- Added POST /api/prospects/import/preview/ and POST /api/prospects/import/commit/.
- The import parser accepts UTF-8/UTF-8-BOM CSV, requires a company_name/company column, maps a defined set of company/contact/source fields, and enforces a 1 MiB body limit and 500 data-row limit.
- Preview is read-only. It validates each prospective record, identifies existing owner-scoped duplicates by normalized website/domain and LinkedIn profile URL, and detects duplicates within the same file. It reports ready, duplicate, and invalid rows without writing data.
- Commit re-parses and re-checks duplicates, creates only valid non-duplicate records, and attaches an unverified provenance evidence record to each imported prospect. The evidence explicitly says that the user-supplied values have not been independently verified.
- Imports are scoped to the current owner. In DEBUG, unauthenticated records remain isolated under owner=None; production requires authentication. CSRF is exempted only in DEBUG, matching the existing CRM development policy.
- Prospect workspace now includes a CSV import dialog with file selection, preview counts, duplicate/invalid row explanations, and an explicit commit action. No record is created from preview alone.
- Automated lead discovery, scraping, LinkedIn collection, company enrichment, and autonomous source crawling are not implemented. This milestone is manual user-provided data intake only.
- Verification: full core suite 78 tests passed; Django system check clean; migration drift check reports no changes; frontend TypeScript/Vite production build passed. Playwright E2E verified UI preview counts [3 total, 1 ready, 1 duplicate, 1 invalid], committed one record, and deleted the test record. Website-audit E2E also passed. No migrations added.
- No external network lead discovery, API usage, paid services, Git changes, or deployment were performed.

## Current next focus

Build a safe assisted-research workflow around user-selected public URLs: capture source metadata and owner-provided notes as unverified evidence, preserve timestamps and source URLs, and keep browser navigation under explicit user direction. Define allowed source types and collection boundaries before adding any automated source connector. LinkedIn scraping remains prohibited.


## Milestone: explicit provenance for manually captured evidence (verified 2026-12-13)

- Manual evidence creation now records observed_at. If the owner does not supply an observation timestamp, the capture time is recorded; supplied ISO timestamps are parsed and invalid values are rejected.
- Server-controlled metadata records capture_method=owner_manual_entry and verification_status based on the owner's explicit verified checkbox. User-provided metadata cannot override these provenance fields.
- CSV-import evidence retains imported_at separately from observed_at, so import time is not misrepresented as the time the source was observed.
- Prospect evidence cards now display the observation timestamp.
- Added tests for automatic observation time, invalid timestamp rejection, and CSV import timestamp metadata.
- Verification: full core suite 78 tests passed; Django system check clean; migration drift check reports no changes; frontend production build passed; website audit and CSV import Playwright E2E passed. QA records cleaned up.


## Milestone: owner-directed public source review and CSV safety refinements (verified 2026-12-13)

- The evidence form now offers an explicit "open source in new tab" action for HTTP/HTTPS URLs only. URL credentials and non-HTTP(S) schemes are rejected by the client-side gate; no page content is fetched automatically by this control.
- The owner reviews the source manually and enters notes/evidence. The server records capture time, source URL, capture method, and owner verification state. The browser action does not mark evidence verified.
- CSV import now normalizes headers with spaces/hyphens and reports unsupported columns in preview instead of silently hiding them. Unsupported columns are not imported.
- Latest verification: full core suite 78 tests passed; Django system check clean; migration drift check reports no changes; frontend production build passed. Prospect workflow E2E verified evidence capture and safe source-opening behavior; CSV import E2E verified preview/duplicates/commit/cleanup; website audit E2E passed.
- No active crawling of arbitrary public sources, LinkedIn scraping, automated profile extraction, or third-party source connector was added. Browser navigation is explicitly owner-directed.
- QA cleanup verified zero temporary prospects, zero website audits, and zero evidence records in the local development database.


## CSV identity matching QA refinement (verified 2026-12-13)

- Added a regression test confirming that LinkedIn profile URLs are normalized across host variants, path casing, trailing slashes, and tracking query parameters before duplicate matching.
- Full core suite now passes 78 tests. Django check and migration drift checks are clean; frontend production build passes.


## Milestone: controlled CSV lead intake and accessible import dialog (verified 2026-12-13)

- Added POST /api/prospects/import/preview/ and POST /api/prospects/import/commit/.
- CSV is UTF-8/UTF-8-BOM only, capped at 1 MiB and 500 non-empty data rows. A company-name column is mandatory; supported aliases map company, website, domain, contact, LinkedIn profile URL, source URL, and notes. Unknown columns are returned explicitly rather than silently discarded.
- Preview performs model validation and owner-scoped duplicate checks without writing records. Duplicate identity checks use normalized domain and normalized LinkedIn profile URL (host variants, path casing, trailing slash, and tracking query parameters). Records belonging to another owner are not revealed or treated as duplicates.
- Commit re-parses and re-validates the submitted CSV; it does not trust a stale preview. Duplicate and invalid rows are skipped. Successful rows and their provenance evidence are written transactionally. Imported evidence is marked unverified, identifies manual_csv_import, includes the CSV row number and import timestamp, and retains the supplied source URL.
- The Prospect UI now has a CSV preview/commit flow, row-state summary, duplicate explanations, ignored-column warning, and bounded row display. No automated external source collection or LinkedIn scraping is involved.
- Production safeguards: authentication required when DEBUG is false; CSRF remains enforced in production; CSV byte/row caps and strict UTF-8 decoding are tested.
- Import dialog keyboard accessibility: initial focus, Tab/Shift+Tab focus containment, Escape close, and focus restoration to the trigger. Playwright E2E verified all of these, then uploaded a UTF-8-BOM CSV, previewed one ready/one duplicate/one invalid row, committed only the ready row, and deleted the test record.
- Latest backend suite: 78 core tests passed. Django check and migration drift checks remain clean. Frontend TypeScript/Vite production build passes. Local backend and frontend health returned HTTP 200.
- Remaining limitations: no third-party lead-source integrations, no automatic company enrichment, no bulk merge workflow, no deduplication by company name alone, and no active source-policy registry yet. Source URLs and imported fields remain user-provided and unverified until reviewed.

## Next planned work

Build an owner-directed assisted-research session for public URLs, with explicit browser handoff, visible capture state, and evidence creation only after the owner confirms the observation. No unattended third-party crawling or LinkedIn scraping. Opportunity scoring remains blocked until its evidence inputs and formula are defined.


## Milestone: controlled source-type registry (verified 2026-12-13)

- Added GET /api/prospects/source-policy/ as a central, code-defined source taxonomy. It classifies official company websites, public business directories, public professional profiles, public regulatory records, news/press, referrals, user-provided documents, and other/unknown sources.
- Each type exposes its permitted collection mode and owner-review requirement. Global policy explicitly disables unattended third-party crawling and prohibits LinkedIn scraping.
- Manual evidence creation now requires an allowlisted source_type (default other). Unknown values are rejected. The server owns source_type, capture_method, and verification_status metadata; caller-supplied metadata cannot forge or override these fields.
- Prospect detail responses expose only selected provenance fields rather than arbitrary metadata. Evidence UI loads the policy registry, displays localized source labels, and records the selected classification.
- CSV-import evidence explicitly uses source_type=other until the user classifies the underlying source. CSV row values remain unverified.
- Added backend tests for policy boundaries, production authentication, invalid source types, metadata tampering resistance, and detail serialization.
- Latest verification: 82 core tests passed; Django system check clean; migration drift check reports no changes; frontend production build passed. Prospect, CSV import, single-page audit, and crawler Playwright E2E all passed. CSV dialog focus containment, Escape close, and focus restoration passed. All temporary prospects, evidence, and audit records were cleaned up.
- No external source connector, automated profile extraction, third-party directory crawling, paid API, Git remote, or deployment was added.

## Next planned work

Validate AI-assisted evidence extraction quality with owner-initiated test cases and record provider/model, latency, token usage, quote-grounding rate, and reviewer acceptance. Compare providers only when explicitly configured and never transmit client evidence during unattended benchmarks. Keep opportunity scoring blocked until its evidence inputs and formula are defined.


## Milestone: evidence-linked Company Intelligence layer (verified 2026-12-13)

- Added ProspectInsight model with categories for business model, industry, products/services, target market, geography, company size, technology, differentiators, and other.
- Every insight requires an evidence record belonging to the same prospect. Evidence deletion cascades dependent insights; deleting a prospect remains safe.
- States are observed, hypothesis, verified, or disputed. A verified insight is rejected unless its linked evidence is owner-marked verified. Confidence is validated from 0 to 1.
- Added GET/POST /api/prospects/<id>/insights/ and included structured insights in prospect detail serialization with evidence title, source URL, and source type.
- Added Company Intelligence tab in Prospect UI. It is manual-only; claims require a selected evidence record. Verified state is offered only when the selected evidence is verified. Draft state resets when switching prospects.
- Added admin registration and migrations 0007_prospectinsight and 0008_alter_prospectinsight_evidence.
- Added tests for same-prospect evidence binding, verified-evidence gating, cross-owner isolation, category/confidence validation, serialization/provenance, and cascade deletion.
- Verification: 82 tests passed across isolated test batches (51 non-Prospect tests; 8 Prospect workflow tests; 16 CSV/source-policy tests; 7 Company Intelligence tests). The combined test command exceeded the runner's 120-second limit, so no single-run 82-test result is claimed. Django check clean; migration drift check reports no changes; frontend production build passed.
- Playwright E2E: Prospect creation, manual evidence, Company Intelligence claim creation, findings, outreach draft, interactions, outcomes, and cleanup all passed. CSV import/focus E2E, website audit E2E, and bounded crawler E2E also passed. All temporary prospects, evidence, insights, and audits were cleaned up.
- No AI-generated claim creation is enabled yet. The current Company Intelligence workflow is owner-entered and evidence-linked.

## Next planned work

Design opt-in AI-assisted extraction from owner-selected evidence. The model may only return draft claims tied to selected evidence IDs and exact supporting excerpts; reject unsupported quotes and never persist suggestions automatically. Show provider/model and require owner confirmation before saving. Keep opportunity scoring blocked until its evidence inputs and formula are defined.


## Milestone: opt-in AI-assisted Company Intelligence suggestions (verified 2026-12-13)

- Added POST /api/prospects/<id>/insights/suggest/. The owner must select 1-5 evidence records; the UI presents an explicit confirmation before sending selected notes to the configured AI provider.
- Only owner-entered evidence text (bounded excerpts), evidence title, source URL, source type, and observation timestamp are sent. The endpoint does not browse source URLs, scrape profiles, or fetch third-party pages.
- The model is instructed to treat evidence as untrusted data and return JSON draft suggestions only. Every suggestion must cite one selected evidence ID and include an exact supporting quote.
- Server validation rejects unknown evidence IDs, evidence from another Prospect, invalid categories/confidence, malformed fields, duplicate claims, and quotes not present in the exact excerpt sent to the model. Unsupported suggestions are discarded.
- The endpoint returns provider/model and draft suggestions with persisted=false. It never writes ProspectInsight records. The UI shows provider/model, quote, evidence source, and confidence; the owner must explicitly transfer a draft to the form and submit it to save.
- Provider-not-configured and provider failures return safe errors. No real Gemini request was made during QA. Backend tests mock the provider; Playwright E2E mocks the suggestion response. A real request occurs only after the owner selects evidence and confirms the UI dialog.
- Added tests for exact quote grounding, evidence ID membership, cross-owner rejection, malformed model output, excerpt-boundary validation, no-content handling, non-persistence, provider-not-configured, production authentication, and CSRF.
- Verification: 88 tests passed across isolated batches (51 other core tests; 8 Prospect workflow; 16 CSV/source-policy; 7 Company Intelligence; 6 AI suggestion tests). Django check clean; migration drift check reports no changes; frontend production build passed.
- All four Playwright E2E workflows passed. Prospect E2E includes mocked AI draft generation, consent dialog, provider/model disclosure, handoff to form, and explicit save. CSV import/focus, website audit, and crawler E2E also passed. QA database counts are zero for prospects, evidence, insights, and audits.
- No external AI call, paid service, Git remote, or deployment was created during this milestone.

## Next planned work

Validate extraction quality with owner-initiated test cases and record provider/model, latency, token usage, quote-grounding rate, and reviewer acceptance. Compare providers only when explicitly configured and never transmit client evidence during unattended benchmarks. Keep opportunity scoring blocked until its evidence inputs and formula are defined.


## Milestone: verified AI model catalog and upgraded Chat UI (verified 2026-12-13)

### Model catalog and routing safeguards
- Inspected the live Google model-catalog request: models.list() returned HTTP 403 for the current environment/API key. The previous fallback silently inserted a default model as available=true, which could misrepresent catalogue health.
- Replaced unrestricted dynamic catalogue exposure with an explicit allowlist of models that previously passed real generation smoke tests: gemini-3.8-flash (recommended/default) and gemini-3.5-flash-lite (fast). Unverified models and unsupported capability families are not displayed.
- Empty model categories are hidden automatically. Current picker only shows populated groups: Recommended and Fast. Reasoning/General appear only when a verified model exists in that group.
- Both streaming and non-streaming chat endpoints now reject model IDs outside the provider's selectable allowlist. An unconfigured provider returns HTTP 503 rather than accepting a phantom model.
- A definitive provider 404 quarantines that model for 24 hours; the frontend refreshes the catalog after chat errors and moves selection to an available recommended model when necessary. Transient quota/rate-limit failures do not quarantine a model.
- The model picker discloses that GPT-6 Luna is not connected. Free ChatGPT access is separate from API access; SPECTRA does not use browser scraping or an unofficial account-session bridge. An official OpenAI API integration is not implemented and would require a separately configured API key and billing. No OpenAI key was requested or added.
- Default remains gemini-3.8-flash; no evidence currently justifies replacing it with GPT-6 Luna in SPECTRA.

### Chat rendering and usability
- Added safe GitHub-Flavored Markdown rendering: headings, emphasis, lists, tables, links, blockquotes, and task lists. Raw HTML in model output is not enabled.
- Added syntax-highlighted code blocks, language labels, per-code-block copy buttons, and assistant-answer copy actions with confirmation state.
- Added responsive table scrolling and code-block styling for desktop/mobile.
- Moved Markdown rendering and highlighting into a lazy-loaded component. Production JS now splits into a 291 KB initial bundle and a 333 KB Markdown chunk; no chunk exceeds the 500 KB warning threshold.
- Added chat_markdown_e2e.py covering model groups, provider disclosure, Markdown headings/tables/code, and clipboard actions.

### Verification
- 27 relevant backend tests passed across AI catalog/provider, conversation, streaming, and summary modules.
- Additional regression tests cover verified allowlisting, 404 quarantine, and rejection of unknown models on both chat endpoints.
- Django system check clean; migration drift check reports no changes.
- Frontend TypeScript/Vite production build passed.
- Playwright chat E2E passed: model picker categories, Markdown rendering, code copy, and answer copy.
- Live /api/ai/models/ reports only the two allowlisted models; /api/ai/status/ reports Gemini configured; health endpoint HTTP 200.
- No real AI generation request was made for this milestone, no new paid service was activated, and no deployment or Git remote was created.

## Next planned work
1. Add an owner-triggered, low-cost model health check with explicit consent before any generation request; keep historical smoke-test status separate from current live health.
2. Benchmark the verified Gemini models on representative SPECTRA tasks, recording latency, token usage, factuality, evidence-grounding, and failure rates. Do not select a new default without measured results.
3. Continue production authentication/owner-isolation hardening and attachment archive-bomb/MIME/size tests.
4. Continue allowed-source Lead Discovery and official-source Company Intelligence; no LinkedIn scraping or unattended third-party crawling.
5. Build editable Strategy Memory and outcome analytics. Define and test the Opportunity Score formula before exposing scores.
6. Complete browser E2E for real streaming, model switching, and persistent attachments; deployment remains gated on explicit owner approval.


## Milestone: Office attachment archive hardening (verified 2026-12-13)



- Added pre-parser ZIP/OOXML inspection for DOCX and XLSX uploads. Invalid archives, missing required OOXML members, duplicate entries, encrypted entries, unsafe archive paths, excessive entry counts, oversized expanded members, excessive total expansion, and suspicious compression ratios are rejected; XML DTD/entity declarations and ZIP CRC/integrity failures are rejected before document parsing.

- Added extraction ceilings: 2 MiB output text, 20 worksheets, 10,000 rows per worksheet, 100 columns per worksheet, and 100,000 aggregate worksheet cells.

- Enforced the 12 MiB upload cap against actual bytes read, not only the client-reported upload size.

- Kept supported DOCX/XLSX text extraction functional; malformed Office files now return controlled validation errors rather than parser exceptions.

- Added nine attachment-security tests covering invalid archives, compression bombs, unsafe paths, missing OOXML structure, underreported upload size, valid DOCX/XLSX extraction, and oversized worksheet dimensions.

- Verification: 33 tests passed across attachment/AI/core conversation test modules; Prospect workflow (8), CSV intake (16), Company Intelligence and AI suggestions (13), website audit (37), streaming and summaries (3) also passed in isolated batches: 110 tests total. Django system check clean; migration drift check reports no changes; frontend production build passed (initial JS 290.76 KB, Markdown chunk 332.58 KB).

- The monolithic manage.py test core invocation exceeded the remote command 120-second limit. It is not reported as a successful single-run suite; isolated batches completed successfully.

- No migrations, external services, API calls, new paid services, Git remote, or deployment were added.



## Next planned work



Continue production authentication/owner-isolation review and browser E2E coverage for persistent attachments and model switching. Keep any live model health request behind explicit owner consent; no generation request is triggered automatically.



## Milestone: production configuration and permission defaults (verified 2026-12-13)

- DJANGO_DEBUG now defaults to false. Production startup fails closed if DJANGO_SECRET_KEY or DJANGO_ALLOWED_HOSTS is missing; the development fallback secret is available only when DEBUG=true.
- Production defaults enable secure session and CSRF cookies, HttpOnly session cookies, SameSite=Lax, nosniff, same-origin referrer policy, and X-Frame-Options DENY.
- CORS no longer defaults to the local Vite origin when DEBUG=false. CSRF_TRUSTED_ORIGINS is explicitly configurable.
- Django REST Framework now defaults to IsAuthenticated. Existing Django function-based API views retain explicit production authentication gates; DEBUG-only CSRF exemptions remain conditional on DEBUG.
- .env.example documents production variables. The active local .env was not modified and remains in development mode.
- Added subprocess settings tests for missing production secret, missing allowed hosts, secure cookie defaults, empty production CORS defaults, and authenticated DRF permissions. Production authentication/CSRF and audit-export authentication tests also passed.
- Latest focused regression run: 43 tests passed; Django system check clean; migration drift check reports no changes. Broader split-batch coverage remains 113 tests passed across isolated runs.
- Django check --deploy still reports HTTPS redirect and HSTS configuration warnings, plus the deliberately short temporary test secret used by that diagnostic. Configure a real long random secret, HTTPS redirect, and HSTS only after the production TLS/reverse-proxy topology is known.
- The application-specific login/session UI is not implemented. Production API endpoints require an authenticated Django session; this is a deployment blocker until an owner login workflow is provided and tested.

Deployment remains disabled and is not approved.



## Milestone: Company Intelligence extraction quality telemetry and owner review (verified 2026-12-13)

- Added ProspectInsightSuggestionRun for owner-triggered extraction telemetry: provider/model, generation latency, provider-reported input/output/total tokens, evidence count, model candidate count, fully valid suggestion count, quote-grounded count, and unsupported count.
- Quote grounding is measured separately from overall suggestion validity: the evidence ID must belong to the selected prospect and a case/whitespace-normalized supporting quote of at least 12 characters must occur in the exact excerpt sent to the model. The metric is quote-grounded candidates divided by candidate count; it is not a factuality score.
- Added SHA-256 suggestion fingerprints and owner-scoped accept/reject review records. Raw claim text, quote text, prompt, and source evidence content are not copied into telemetry records. The review record only keeps the fingerprint and the existing evidence relation.
- Added a review endpoint that updates reviewer decisions and calculates acceptance rate from reviewed suggestions. Re-review can change a previous decision.
- Prospect detail now returns the last 10 extraction runs with usage, latency, grounding, and reviewer metrics. Company Intelligence UI displays current-run metrics, review controls, and run history.
- Added migrations 0009 and 0010. Both are applied to the local development database.
- Tests: 18 backend tests passed across AI suggestion, Company Intelligence, and production-settings modules. The dedicated AI suggestion suite passed 8/8. Prospect Playwright E2E passed end-to-end, including mocked generation, metric display, accept review, draft handoff, claim save, other prospect workflow actions, and cleanup. Frontend production build passed (293.35 KB initial JS; 332.58 KB Markdown chunk). Django check clean; migration drift check reports no changes.
- QA cleanup verified zero temporary prospects, evidence, insights, findings, outreach drafts, interactions, outcomes, suggestion runs, suggestion reviews, and website audits.
- No real AI request was made. E2E generation/review responses are mocked. No client evidence was sent to an AI provider, no paid service was activated, and no deployment or Git remote was created.

## Next planned work

1. Run owner-initiated extraction trials using non-sensitive or synthetic evidence, then inspect real provider latency/token/grounding metrics and record reviewer decisions. The app must not launch these requests automatically.
2. Compare only explicitly configured providers/models on the same controlled evidence set; do not change the default model without measured results.
3. Build editable Strategy Memory and outcome analytics. Define and test the Opportunity Score formula before exposing scores.
4. Complete owner login/session UI and production HTTPS/HSTS configuration before any deployment.
5. Complete browser E2E for real streaming, model switching, and persistent attachments.

## Milestone: editable Strategy Memory and read-only Outcome Analytics (verified 2026-12-13)

- Added owner-scoped StrategyMemory records with categories for lead source, outreach approach, qualification, and positioning. Each record supports title, channel, source label, audience, approach, lesson, evidence notes, confidence, active/retired state, and timestamps.
- Added GET/POST /api/strategy-memory/ and PATCH/DELETE /api/strategy-memory/<uuid>/. Inputs are validated; production requires an authenticated owner; records are isolated by owner. StrategyMemory is available in Django admin.
- Added GET /api/analytics/outcomes/. It aggregates only the current owner's prospects and uses the latest recorded ProspectOutcome per prospect. It reports outcome coverage, won/lost/no-response/not-fit counts, recorded won values by currency, source-host aggregates from supplied source_url, and channel aggregates from recorded ProspectInteraction rows.
- Analytics methodology is disclosed in the API and UI. These are descriptive associations, not causal attribution or conversion predictions. Source grouping uses a safely parsed source_url hostname; malformed or missing URLs are grouped as unspecified, not treated as verified sources. Equal outcome timestamps are resolved deterministically by record ID.
- Added a Strategy workspace to the React app with read-only analytics, editable strategy-memory CRUD, confidence and state controls, and Persian RTL presentation.
- Migration core/0011_strategymemory.py is applied locally.
- Tests: 4 dedicated backend tests passed, including validation, CRUD, owner isolation, latest-outcome selection, aggregation, and exclusion of other owners. Django system check clean; migration drift check reports no changes.
- Browser E2E passed for workspace rendering, analytics rendering, memory create/update/delete, and test-data cleanup. Mobile viewport QA at 390x844 reported no horizontal overflow; keyboard Tab focus reached a button. Frontend TypeScript/Vite production build passed.
- Live health, Strategy Memory list, and outcome analytics endpoints returned HTTP 200. QA cleanup verified zero StrategyMemory and Prospect records.
- No AI generation request was made, no external outreach was sent, no paid service was activated, and no deployment or Git remote was created.

## Milestone: deterministic evidence-based Opportunity Scoring v1 (implemented; focused tests verified 2026-12-13)

- Added backend/core/scoring.py with deterministic methodology version 1.0 and four transparent components: website opportunity (40), contactability (25), recorded engagement (20), and evidence quality/recency (15).
- Website findings contribute only when linked to evidence; severity, state, and confidence affect points. Disputed findings and findings without evidence are excluded. Each component is capped.
- Contactability uses only explicitly stored LinkedIn URL, contact name, and role. Engagement uses recorded inbound/outbound interactions and manually maintained pipeline stage. Evidence quality uses verified evidence count and the latest verified evidence timestamp. Unverified imports do not earn evidence-recency points.
- The score is a technical-opportunity prioritization heuristic, not a conversion probability. It does not infer budget, company fit, buying intent, company size, or decision authority. Missing fields add no points; component breakdown and limitations are returned.
- A score is only calculated when at least one evidence record, eligible finding, or interaction exists. Calculation is explicit via POST /api/prospects/<id>/score/; it updates the stored score and does not run silently on reads.
- Added owner-scoped endpoint, Prospect UI recalculation control, component breakdown, methodology document docs/OPPORTUNITY_SCORING.md, and eight dedicated backend tests, including production CSRF enforcement and unverified-evidence freshness.
- Verification: 8/8 scoring tests passed; Django system check clean; migration drift check reports no changes; frontend TypeScript/Vite production build passed (306.01 KB initial JS; 332.58 KB Markdown chunk).
- Prospect Playwright E2E passed, including score calculation, component breakdown, insufficient-data guard, and cleanup. The broader core.test_prospects combined run exceeded the 120-second remote command limit; it is not claimed as passed in this milestone. No production deployment, paid service, AI generation, or external outreach was performed.

## Next planned work (current)

1. Define VORNEX's explicit ideal-customer-profile criteria and capture them as reviewable evidence before adding any ICP-fit points to scoring. Calibrate only after enough clean outcome data exists.
2. Continue production owner login/session UI and deployment hardening; deployment remains blocked.
3. Complete real browser E2E for streaming, model switching, and persistent attachments. Any live model/provider trial remains explicitly owner-triggered.
4. Continue responsive and accessibility checks across the full Prospect and Strategy workspaces.


## Milestone: owner session authentication foundation (implemented; verified 2026-12-13)

- Added Django session endpoints: GET /api/auth/session/, POST /api/auth/login/, and POST /api/auth/logout/. Login uses Django authenticate/login; logout invalidates the session. Invalid credentials return a generic error. No public registration endpoint exists.
- Session endpoint issues a CSRF cookie/token. Login and logout remain CSRF-protected in all modes.
- Added DEBUG-only trusted origins for the local Vite development server (localhost:5173 and 127.0.0.1:5173). Production receives no implicit trusted origin and must configure its exact frontend origin explicitly.
- Added a CSRF-aware frontend API client and routed Chat, Prospect, Strategy, streaming, and mutation requests through it. Added a private owner login screen and logout action.
- Added five authentication API tests and a local-origin settings regression test. Focused verification: 17/17 auth, settings, and scoring tests passed.
- Browser E2E passed for owner login, authenticated session, logout, and temporary-user cleanup. Login UI was visually inspected. Frontend TypeScript/Vite production build passed.
- No account was created for the owner; no password was requested or stored. The owner account must be created locally with Django createsuperuser.
- Remaining production blockers: login rate limiting/brute-force protection, real owner account/session acceptance, deployment-specific HTTPS/HSTS and exact CSRF/CORS configuration, plus full production security review. Deployment remains disabled.


## Milestone: login brute-force throttling (implemented; verified 2026-12-13)

- Login rejects further attempts with HTTP 429 and Retry-After after five failed attempts within 15 minutes, independently keyed by normalized username and source IP. A successful login clears both counters.
- Cache keys use HMAC-SHA256 digests derived from Django SECRET_KEY; raw usernames and IP addresses are not stored in cache keys. The implementation uses REMOTE_ADDR and does not trust arbitrary forwarded-IP headers.
- DEBUG uses local-memory cache. Production uses Django's database cache backend, shared through the configured database across application workers. Deployment must create the cache table with: python manage.py createcachetable spectra_cache.
- Added tests for username throttling, cross-username IP throttling, successful-login counter reset, and Retry-After behavior. Auth and settings focused suite: 12/12 passed.
- Production settings inspection confirmed DEBUG=False selects DatabaseCache. Existing authenticated owner session was verified before this change; no password or session token was exposed in project files.
- This is application-layer throttling, not a substitute for edge/WAF protection. Deployment remains blocked pending cache-table provisioning, HTTPS/HSTS, exact origin configuration, and full production security review.

## Authoritative cross-chat state — verified 2026-12-13 11:15 local

This addendum is the current source of truth and supersedes older contradictory status statements above. Historical entries are retained as a development log.

### Product and architecture state
- Mission remains a private VORNEX owner-operated client-acquisition execution workspace, not a public SaaS or a generic chatbot.
- Stack: Django 6.1 / DRF, React 19 / TypeScript / Vite 8, Playwright, SQLite local with PostgreSQL configuration support.
- AI gateway is provider-agnostic in design; currently only the Gemini adapter is implemented/configured. gemini-3.8-flash is the default and gemini-3.5-flash-lite is the only other selectable model. Both have passed real generation smoke tests. Gemini catalogue listing currently returns 403, so the verified allowlist is intentional.
- OpenAI/GPT-6, Claude, DeepSeek and Groq adapters are not connected. Free ChatGPT app access does not provide API access. Do not claim these models are available to SPECTRA.
- Image generation is not connected. No local LLM is used. Do not add paid services or unexpected cost.
- Current live health endpoint returns HTTP 200 and ai_provider_configured=true; /api/ai/status/ reports Gemini configured; /api/ai/models/ returns the two verified models and default gemini-3.8-flash.
- The Gemini key remains in local .env; never print, read into logs, screenshot, commit, or send its value.

### Implemented product capabilities
- Chat: persisted conversations, per-conversation model selection, streaming SSE, rolling summaries, private persistent attachments with same-conversation isolation, safe Markdown/code/table rendering.
- Prospect CRM: owner-scoped records, search/filter, evidence, findings, activity, outcomes, outreach drafts, website audit history, CSV preview/commit, source classification, manual assisted source review, Company Intelligence claims and opt-in AI extraction with owner review/quality telemetry.
- Website intelligence: Playwright single-page passive inspection, bounded same-host crawl, robots.txt and bounded sitemap handling, SEO/accessibility/performance/resource signals, sampled keyboard focus order, private screenshots, evidence-backed findings, HTML/JSON/Markdown report exports.
- Strategy: editable owner-scoped Strategy Memory and read-only descriptive Outcome Analytics. Analytics are not causal attribution or conversion prediction.
- Opportunity Score v1: deterministic, explicit calculation with website opportunity (40), contactability (25), recorded engagement (20), evidence quality/recency (15). It is a prioritization heuristic, not probability of sale. No ICP/budget/urgency inference.
- Owner access: Django session login/logout/session endpoints, private login UI, CSRF-aware frontend requests, owner account vornex-01 created locally and a real login/session was verified in the prior working session.
- Login throttling: 5 failed attempts per 15 minutes, keyed separately by normalized username and source IP; successful login clears counters. Production cache backend is DatabaseCache; deployment must run manage.py createcachetable spectra_cache.
- Security boundaries: no LinkedIn scraping, no active security tests without site-owner authorization, no outreach send/publish without owner approval, no unsupported or fabricated evidence.

### Current local environment
- Paired computer: Windows 11 DESKTOP-KB33KGH, device online and interactive.
- Project path: F:\Projects\VORNEX-SPECTRA.
- Local API: http://127.0.0.1:8000/; frontend: http://127.0.0.1:5173/.
- Both frontend and backend processes were present during the latest inspection.
- No .git directory exists; repository has not been initialized and no remote exists.
- No deployment has been performed. Deployment remains blocked pending exact hosting/reverse-proxy/TLS configuration and final security review.
- Do not expose .env contents. Do not create/alter API keys or paid services.

### Latest verification in the new chat
- manage.py check: passed, no issues.
- manage.py makemigrations --check --dry-run: no changes detected.
- Focused backend tests: 24 passed across test_auth, test_settings_security, test_scoring, and test_strategy_memory.
- Website audit backend tests: 37 passed.
- Streaming and summary backend tests: 3 passed.
- Frontend tsc -b && vite build: passed; 477 modules transformed; initial JS 309.18 kB and lazy Markdown JS 332.58 kB.
- Live /api/health/: HTTP 200; AI provider configured.
- Live /api/ai/status/: Gemini configured.
- Live /api/ai/models/: only two smoke-tested models available; OpenAI unsupported; image generation unavailable.
- The full core suite exceeded the 120-second remote command limit. The isolated core.test_prospects invocation also exceeded 120 seconds. Neither is claimed as a successful run. Run long suites in smaller test groups and record exact results.
- manage.py check --deploy currently reports local-development warnings for HSTS, HTTPS redirect, secure cookies and DEBUG. The current local process is DEBUG; in non-debug settings session and CSRF cookies are secure by default. HTTPS redirect and HSTS remain deployment-environment decisions and must be configured after the TLS/reverse-proxy topology is known. Do not enable HSTS blindly.

### Accurate incomplete-work register
1. Complete reliable browser E2E for real streaming, switching between verified models, and persistent attachments across model switches.
2. Run remaining long backend test modules in smaller batches; do not describe a timed-out suite as passed.
3. Define VORNEX ICP criteria as explicit owner-reviewable fields/evidence before adding any ICP score component. Do not silently change score v1.
4. Continue assisted public-source research and lead discovery using permitted sources; unattended third-party crawling and LinkedIn scraping remain disabled.
5. Improve full-workspace responsive/accessibility coverage. Current keyboard/contrast checks are bounded heuristics, not WCAG conformance.
6. Finalize production configuration only after selecting the actual deployment topology: exact DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS, CSRF_TRUSTED_ORIGINS, TLS termination/proxy behavior, HTTPS redirect, HSTS, PostgreSQL, cache table and static/media handling.
7. Perform a final production security review and owner acceptance test before any deployment.
8. Initialize Git and configure a remote only when the owner authorizes that repository operation.
9. No outbound outreach, publishing, purchasing, deployment, or paid-service activation without explicit owner approval.

### Immediate next engineering sequence
- First complete and verify the streaming/model-switch/attachment browser workflow.
- Then resolve any regression and continue split-batch backend coverage.
- Next capture VORNEX ICP criteria as editable, owner-confirmed data without changing existing score methodology.
- Then prepare a deployment-specific hardening checklist; do not deploy until the actual TLS and hosting settings are known.

## Cross-chat QA update — 2026-12-13

- Corrected the chat browser QA script: removed its stale expectation that GPT-6 Luna was connected; it now verifies only the two actually selectable Gemini models. The script uses the installed Microsoft Edge channel and creates/deletes a temporary QA user.
- Chat browser E2E passed for the current model catalog, switching to Gemini 3.5 Flash Lite, mocked SSE rendering, Markdown headings, tables, code blocks, and copy actions. This test mocks the stream response; it does not make a live Gemini API request.
- Owner login/logout browser E2E passed again with a temporary QA account; the account was deleted afterward.
- Persistent attachment and attachment-security backend tests: 22 passed, including conversation isolation and attachment continuity after switching models.
- No live provider request, external outreach, deployment, paid service activation, or API-key change occurred.

## Split-batch regression coverage — verified 2026-12-13

- Prospect workflow and CSV/source-policy coverage: 24 tests passed across ProspectWorkflowAPITests and ProspectCSVImportTests.
- Company Intelligence and opt-in AI suggestion/review coverage: 15 tests passed across ProspectCompanyIntelligenceTests and ProspectAIInsightSuggestionTests.
- All 39 tests in core.test_prospects therefore passed across two isolated test runs. A single monolithic invocation still exceeded the remote command timeout; split-run results are the verified basis.
- Updated chat browser E2E additionally verifies that a selected text attachment remains queued when switching from Gemini 3.8 Flash to Gemini 3.5 Flash Lite, and that its filename and bytes are included in the submitted multipart request. Stream response remains mocked; no live Gemini request is made.
- Combined focused backend coverage recorded in this review: 125 tests passed across isolated batches (auth/settings/scoring/strategy, website audit, streaming/summaries, attachment persistence/security, and all prospect test classes).

## Workspace browser E2E and cleanup — verified 2026-12-13

- Prospect workspace end-to-end passed: create prospect, add evidence with source classification, mocked Company Intelligence suggestion/review, save insight, add finding, create outreach draft, record interaction/outcome, calculate score and verify insufficient-data guard. Test prospect deleted (HTTP 200).
- Strategy workspace E2E passed: analytics render, Strategy Memory create/update/delete.
- Strategy mobile QA passed at 390x844: no horizontal overflow, eight metric cards rendered, keyboard Tab reached a button.
- QA scripts now authenticate using disposable QA users and remove them after execution.
- Cleanup query verified zero remaining QA users, zero prospects with the QA prefix, and zero Strategy Memory QA records.
- Live health endpoint remains HTTP 200 with Gemini configured.
- The only intentionally unperformed check is a real Gemini browser-generation trial; no new provider call was made in this QA pass.

## Milestone: owner profile memory foundation (implemented; verified 2026-12-13)

- Added owner-scoped OneToOne OwnerProfile model and migrations 0012/0013. It stores brand, services, technical stack, preferred project types, target markets, positioning, outreach/translation languages, communication style, and do-not-claim rules.
- Added GET/PUT /api/owner-profile/. Access requires an authenticated owner, including in DEBUG. Profile data is isolated by user. List fields and language choices are validated; empty optional lists are supported.
- When no profile exists, GET returns a suggested draft based on previously supplied VORNEX service/stack details. It does not create or confirm a record. The owner must explicitly save and confirm it.
- Added a profile editor to the Strategy workspace. It shows draft/confirmed state, supports line-separated editable lists, and persists the profile. Any edit clears the in-form confirmed state until the owner saves and confirms again.
- Profile data is not yet automatically sent to an AI provider and is not yet used by outreach generation. Future generation must require a confirmed profile and owner-triggered action.
- Tests: 6/6 OwnerProfile API tests passed (defaults without persistence, create/confirm, revoke confirmation, field validation, owner isolation, authentication).
- Browser E2E passed for defaults, edit, owner confirmation, API persistence, and reload persistence. Strategy Memory CRUD E2E passed after updating its selectors for the new profile form. Mobile QA at 390x844 passed with no horizontal overflow and keyboard focus available.
- Django system check clean; migration drift check reports no changes; frontend production build passed.
- No real owner profile was saved or confirmed during QA; temporary test users were deleted. No live AI request, outbound outreach, paid service, or deployment occurred.

### Next owner-controlled step
Review the suggested VORNEX profile in the Strategy workspace and use “تأیید و ذخیره پروفایل” only after checking each service, stack item, project preference, market, language, and communication rule. Until then, SPECTRA must treat it as an unconfirmed draft and must not use it to generate outreach.

## Milestone: electric blue interface redesign + workspace usability fixes (2026-12-13)

- Preserved the existing SPECTRA application structure and workflows: chat, prospect CRM, Strategy/analytics, sidebar, topbar, and composer.
- Added a unified black / electric-blue / cyan / white visual system with restrained glow, glass panels, subtle grid lighting, blue-white gradient actions, and a lightning-core hero treatment. No WebGL/canvas background was added; effects are CSS-only and respect reduced-motion preferences.
- Applied the visual system across the shell, sidebar/navigation, topbar, chat welcome/messages/composer/model picker, login, Strategy workspace, owner profile editor, and Prospect CRM.
- Changed the topbar connection label to the requested concise “متصل”. Workspace breadcrumb now reflects the active workspace.
- Fixed non-chat workspace scrolling. Prospects and Strategy now render inside a dedicated workspace-scroll flex viewport with min-height: 0, overflow-y: auto, and contained overscroll. The page no longer relies on the chat-only scroll container.
- Fixed the owner profile multiline editor: fields now split on actual newline characters and join list values using actual line breaks. Enter creates a distinct list item; save/reload preserves it.
- Expanded suggested (unconfirmed) VORNEX service defaults to include debugging/bug fixing, maintenance/support, performance optimization, responsive improvements, UI/UX refinement, REST API/integrations, technical SEO, and deployment configuration. Added HTML/CSS/JavaScript/Git and other existing stack entries, and expanded preferred project types. Existing saved owner profiles are not overwritten.
- Added dedicated Playwright regression scripts: scripts/redesign_e2e.py and scripts/redesign_mobile_e2e.py.
- Verified frontend TypeScript/Vite production build. Verified Django system check and migration drift check. OwnerProfile API tests passed 6/6.
- Playwright desktop E2E passed: Strategy scroll height and scroll movement; a unique non-default multiline service entry; owner-profile save and reload persistence; Prospects scroll; concise connection label.
- Playwright mobile E2E passed at 390x844 for both Prospects and Strategy with no document/body horizontal overflow.
- Strategy Memory CRUD E2E passed. Prospect CRM E2E passed: create, evidence, Company Intelligence suggestions/review, finding, outreach draft, interaction, outcome, Opportunity Score, insufficient-data guard, and cleanup.
- Strategy mobile QA passed with no horizontal overflow and keyboard focus available.
- Temporary QA users and data were cleaned; current local database has zero QA users/prospects/strategy rows and zero owner profiles.
- A combined full manage.py test core run exceeded the remote command's 120-second limit; it is not reported as a full-suite pass. Relevant owner-profile tests and the above focused E2E suites were run separately and passed.
- No production owner profile was saved or confirmed. No outbound outreach, live AI generation, paid service, deployment, or Git initialization occurred.


## Production database fail-closed guard — verified 2026-12-13

- Production configuration now rejects SQLite; non-debug mode requires DB_ENGINE=postgres.
- Unknown database engine values are rejected instead of silently falling through to SQLite.
- Production PostgreSQL requires non-empty DB_NAME, DB_USER, DB_PASSWORD, and DB_HOST before Django starts.
- Added three regression tests for SQLite rejection, incomplete PostgreSQL settings, and invalid engine names. core.test_settings_security: 7/7 passed.
- .env.example now distinguishes local SQLite from mandatory production PostgreSQL.
- Added docs/DEPLOYMENT_READINESS.md with the exact deployment decisions and release gates.
- This is configuration hardening only. No production credentials, hostnames, database, TLS, or deployment were configured. No service was purchased or activated.


## Cross-workspace regression and release-gate review — verified 2026-12-13

- Split-batch backend regression coverage: 112 tests passed across authentication/settings/scoring, owner profile/strategy memory, streaming/summaries, website audit, prospect workflow/CSV intake, and Company Intelligence/AI suggestion review. No monolithic full-suite pass is claimed.
- Frontend TypeScript/Vite production build passed; Django system check clean; migration drift check reports no changes.
- Browser E2E passed for owner login/logout, model catalogue and model switching with queued attachment retention, mocked SSE/Markdown/code rendering, owner profile confirmation/persistence, prospect CRM and score breakdown, desktop workspace scrolling, 390x844 mobile overflow checks, Strategy CRUD/analytics, website audit/private screenshot/history/report exports, bounded website crawl, and CSV preview/commit.
- Browser QA scripts for website audit, website crawl, and CSV import were corrected to create and remove disposable authenticated users instead of relying on a pre-existing owner session. Website crawl QA uses the API minimum two-page limit to keep the UI regression bounded; the previously recorded live eight-page python.org crawl remains a separate verification.
- Final QA cleanup confirmed zero temporary QA users, prospects, Strategy Memory rows, and linked WebsiteAudit records.
- Production check --deploy was evaluated with temporary test-only environment values. HTTPS redirect, secure cookies, a one-year HSTS max-age, valid host/origin settings, and PostgreSQL passed the check; two HSTS warnings remain intentionally unresolved: include-subdomains and preload. They must not be enabled until the real domain and every affected subdomain are confirmed HTTPS-only.
- No live Gemini generation was performed during this pass; chat browser stream response is mocked. No client data was sent to an AI provider, no outreach was sent, no paid service was activated, and no deployment or Git remote was created.


## Historical UX request — superseded by Milestone S (implemented 2026-12-13)

- Replace disruptive save/delete/logout browser alerts with polished, accessible toast notifications entering from the top edge.
- Add contextual help icons beside complex or unclear features. Each opens a concise Persian modal explaining purpose, when to use it, and the expected workflow.
- Review every workspace and remove or consolidate features that do not materially support the VORNEX client-acquisition workflow.
- Preserve the existing application skeleton and electric-blue redesign.
- This pass is intentionally deferred until core engineering and release blockers are resolved; do not treat these UX items as already implemented.


## AI-assisted website opportunity analysis + final UX layer — verified 2026-12-13

### AI workflow
- Added owner-scoped POST /api/audits/<audit_id>/analyze/. It accepts only a completed audit owned by the current user.
- The analysis prompt receives a bounded audit summary, selected page metrics, and up to 30 indexed deterministic findings. Source page data is treated as untrusted evidence, never as instructions.
- The model must rank at most five practical opportunities, reference exact finding indexes, separate observed symptoms from possible causes, and avoid unsupported claims about budget, revenue, traffic, company size, intent, or demand.
- Each returned finding reference is validated server-side; invented or invalid references are discarded. Output includes executive summary, priority, evidence, conditional business implication, recommended action, service-fit suggestion, effort estimate, optional outreach angle, confidence estimate, limitations, and next step.
- The sanitized AI interpretation is persisted inside the owner-scoped WebsiteAudit.result as ai_analysis. No new database migration was required.
- The main assistant now detects an HTTP/HTTPS URL in the composer and offers a one-click action. It runs the robots/sitemap-aware bounded same-host crawler (maximum 8 pages), then invokes the AI interpretation endpoint and displays the structured report in the conversation.
- Image and document upload continues to use the existing multimodal chat attachment pipeline. This new URL workflow is separate from attachment analysis.
- Added docs/AI_ANALYSIS.md with workflow, expected outputs, boundaries, and limitations.

### UX
- Added top-edge animated toast notifications with success/error/info states, accessible live announcements, and dismiss control.
- Wired success notifications to prospect create/update/delete, evidence/finding/outreach/activity/outcome mutations, strategy-memory create/update/delete, and owner-profile save/confirm.
- App-level request errors also surface as toast notifications while retaining inline error detail.
- Added a contextual Persian help dialog, opened by the question-mark icon in the top bar. The content changes for Assistant, Prospects, and Strategy/Analytics workspaces.
- Help dialog supports Escape, backdrop close, focus trapping, and focus restoration.
- Clarified that manual Strategy Memory entries are optional and should be recorded only after a real lesson or outcome; users can leave the form empty and use the main assistant.
- Existing app skeleton and electric-blue theme remain intact.

### Verification
- New AI analysis API tests: 3/3 passed, including owner isolation, rejection of incomplete audits, invalid evidence-reference filtering, and persistence.
- Combined focused backend run for AI analysis, settings security, and opportunity scoring: 18/18 passed.
- Django system check clean; migration drift check reports no changes.
- Frontend TypeScript/Vite production build passed after the AI and UX changes.
- Local browser screenshot confirms the contextual question-mark control is present in the top bar. A dedicated Playwright UX interaction run was blocked by the browser's local-network access error; do not claim the new modal/toast UI has passed browser E2E yet.
- No live Gemini generation request was made for this milestone. No new API key, paid service, external outreach, or deployment was performed.

### Remaining release work
- Real-provider text/image/PDF acceptance tests with the configured provider, only after confirming the owner's intended API quota/cost.
- End-to-end browser verification of the new one-click URL crawl + AI analysis flow and toast/help interactions.
- Improve/verify direct access to previously saved unlinked audit reports from the UI.
- Final review of evidence quality, ICP fit criteria, and owner-confirmed VORNEX profile before using analysis to draft outreach.
- Production deployment remains owner-controlled and requires hosting/domain/TLS/PostgreSQL/private storage/backups and final security review.


## Milestone S: editorial product redesign, evidence-rich AI context, saved report history (2026-12-13)

### Product interface redesign
- Replaced the previous glowing orb / glassmorphism / neon-grid presentation with a restrained editorial workbench: near-black surfaces, structured blue accents, solid panels, clear borders, reduced visual effects, and more deliberate spacing.
- Removed the decorative AI orb and generic grid/glow treatment. Rewrote the assistant landing headline and description around website-to-business opportunity analysis.
- Applied the new identity across assistant/chat, sidebar/navigation, top bar, composer/model picker, login, Prospect CRM, Strategy/analytics, owner profile editor, dialogs, and report history.
- Preserved the existing application architecture and workspace workflows; this is a visual/interaction redesign, not a feature rewrite.
- Simplified secondary Strategy workflows: owner-profile editor and manual Strategy Memory form are collapsed by default. Their purpose is explained before opening; normal use can stay in the main assistant.
- Kept the contextual help control in the top bar; its Persian dialog content changes with the active workspace. Toast notifications remain top-edge, accessible, dismissible, and are wired for important save/delete/logout operations.
- Added a saved website-audit history dialog in the main assistant. It lists the owner's latest reports, opens a stored report without rescanning, and provides access to the persisted AI summary and export links. The list is owner-scoped by the existing GET /api/audits/ endpoint.

### Stronger evidence-based AI website analysis
- Website inspection now captures a bounded sample of visible page content for up to 8 crawled pages: visible headings, main/article paragraphs and list items, calls to action, navigation labels, and page titles.
- AI-visible page text is capped at 24,000 characters across the sampled pages. It is not a full-page text dump and does not include hidden DOM content.
- Company snapshot claims are accepted only when the exact supplied page URL is present and the supporting quote (minimum 12 characters after whitespace/case normalization) occurs in the exact captured excerpt. Unsupported snapshot claims are discarded server-side.
- The analysis prompt now asks for an evidence-led business interpretation, explicit unknowns, comparison of likely impact/effort, a single next action, and a reasoned distinction between technical opportunity and commercial fit. It explicitly forbids inferring budget, revenue, traffic, buying intent, authority, or hiring readiness from a technical issue.
- When a confirmed owner profile exists, service fit is assessed against its confirmed services, preferred work, and do-not-claim rules. An unconfirmed suggested profile is not used as a factual capability claim.
- The assistant home now includes a dedicated website URL field and one-click analysis action; users do not need to discover the composer shortcut. The original URL-in-chat action remains available.
- The main assistant renders the grounded company snapshot with exact quotes and source URLs, ranked opportunities, service fit, estimated effort, confidence, and report coverage.
- Saved audit reopening displays the persisted AI analysis; labels for company snapshot fields are localized in Persian.
- HTML and Markdown exports now include the persisted AI executive summary, quote-backed company context, prioritized opportunities, and AI-analysis limitations. HTML output escapes all AI-derived text; JSON retains the structured analysis in the existing sanitized result envelope.

### Verification
- Frontend TypeScript/Vite production build passed after the redesign and collapsed-panel changes.
- AI analysis + website audit backend suites: 40/40 passed.
- Website audit export suite: 6/6 passed, including AI summary/company quote/opportunity inclusion and HTML escaping.
- Playwright assistant UX E2E passed: new editorial landing, direct URL submission through mocked crawl/AI analysis, no decorative orb, contextual help, top toast, saved report history, report reopening, and navigation to Prospect and Strategy workspaces.
- Playwright responsive overflow checks passed at 390, 768, and 1440 px.
- Prospect CRM E2E passed including Company Intelligence suggestion/review, evidence, findings, outreach draft, interactions, outcomes, Opportunity Score and insufficient-data guard.
- Strategy analytics and CRUD E2E passed after the optional editor collapse. Owner-profile edit/confirm/reload E2E passed after opening its collapsed editor.
- Website audit and bounded crawl E2E passed; content capture, private screenshot, persistent audit history, exports, and cleanup verified.
- Mobile Prospects and Strategy checks passed at 390x844 with no horizontal overflow.
- Disposable QA users, prospects, Strategy Memory rows, and audit records were cleaned after tests.
- No real Gemini generation request was made in this milestone; AI report E2E uses mocked analysis. No client data was sent to an AI provider, no outreach was sent, no paid service was activated, and no deployment was performed.

### Remaining release gates
- Owner review and confirmation of the VORNEX profile before treating any service-fit recommendation as definitive.
- Owner-triggered real-provider acceptance tests for text, screenshot/image, and document analysis, with quota/cost understood first.
- Final review of model/provider fallback and AI quality against representative real-world sites; no claim of universal analysis accuracy.
- Production login/session, PostgreSQL, private media storage, backups, HTTPS/domain, deployment configuration, and final security review remain owner-controlled.


### Milestone S verification supplement
- Additional backend test batches passed: authentication/owner-profile/settings/scoring 29/29; Strategy Memory/streaming/summaries 7/7; core chat/conversation tests 13/13.
- AI analysis + website audit: 41/41 in the latest combined focused run; website audit export coverage includes AI sections and HTML escaping.
- Prospect/Strategy browser E2E, owner-profile confirmation/reload, saved-audit reopening, and responsive checks all passed.
- A combined larger backend test batch exceeded the remote command's 120-second limit; it is not reported as a pass. The focused batches above are the verified results.
- Final Django system check clean; migration drift check reports no changes; latest frontend production build passed.


### Final feature-completion checkpoint
- Website audit backend regression suite now passes 38/38, including the saved-audit history endpoint's owner-scope isolation.
- Assistant home direct URL entry is responsive at 390 px and runs the same bounded crawl + AI analysis flow as the URL-in-composer action.
- Additional UI regression batches passed for login/logout, model catalogue, attachment retention across model switching, multipart attachment submission, mocked streaming/Markdown/code copy, and CSV preview/commit.
- Estimated core feature completion: 90%. Remaining work is owner-controlled real-provider acceptance with representative screenshots/documents and final review of the confirmed VORNEX profile; the final 5% is production configuration/deployment and its owner-supplied secrets/domain/hosting.


## Milestone T: decision-rationale quality and deployment preflight (2026-12-13)

- AI opportunity analysis now returns a priority rationale explaining why each item ranks where it does, plus a confidence rationale identifying supporting evidence and important evidence gaps.
- Confidence is explicitly described as a qualitative model estimate, not a calibrated probability or conversion prediction. The distinction is shown in the assistant report and saved-report view.
- Server sanitization caps both rationale fields. HTML and Markdown exports include both fields; HTML continues to escape model-derived content.
- AI analysis and website audit/export regression suites pass 41/41 after this change.
- Added .env.production.example with placeholders only, PostgreSQL fail-closed configuration, server-side Gemini key placement, and conservative TLS/HSTS defaults. It is explicitly allowlisted in .gitignore; real secrets remain excluded.
- Added scripts/security_boundary_check.py. It scanned 23 frontend source/build files and confirmed no provider key names or configured Gemini key material are present, private storage and .env ignore rules are present, and the production template contains placeholders only.
- Re-ran Django production-style check with temporary non-production values. The only remaining deployment warnings are HSTS include-subdomains and preload; these remain intentionally disabled until the actual domain and all subdomains are verified HTTPS-only.
- No live AI provider call, external client-data submission, DNS change, paid service activation, or deployment was performed.
- Current implementation and pre-deployment preparation estimate: 95%. The remaining work is owner-approved real-provider acceptance and production-specific configuration/deployment; do not treat the placeholder template as deployable credentials.


## گزارش فارسی و خوانایی Markdown (2026-12-13)
- مسیر تولید گزارش جدید و بازکردن گزارش ذخیره‌شده در frontend به formatter مشترک frontend/src/auditReport.ts منتقل شد.
- گزارش ساختار یکسان دارد: خلاصه مدیریتی، شناخت کسب‌وکار با نقل‌قول و منبع، فرصت‌های بهبود با اولویت/تلاش اجرایی/شواهد/اثر/اقدام/اطمینان، محدودیت‌ها و گام بعدی.
- مقادیر enum مانند priority، effort و service_fit به برچسب فارسی تبدیل می‌شوند؛ نقل‌قول‌های منبع، URLها و نام‌های فنی به شکل اصلی حفظ می‌شوند.
- به prompt تحلیل AI الزام صریح برای نگارش تمام توضیحات به فارسی روان اضافه شد؛ فقط نام‌های فنی و نقل‌قول مستند می‌توانند زبان اصلی داشته باشند.
- CSS خوانایی Markdown شامل سلسله‌مراتب تیترها، فاصله‌گذاری، نقل‌قول، فهرست، جداکننده و نمایش RTL/LTR به‌روزرسانی شد.
- Frontend production build موفق؛ 41 تست backend برای AI analysis و website audit موفق؛ identity_redesign_e2e.py موفق.
- گزارش‌های قدیمی که متن انگلیسی آن‌ها قبلاً ذخیره شده، خودکار ترجمه نمی‌شوند؛ برای خروجی فارسی باید تحلیل جدید اجرا شود. از اجرای مجدد خودکار برای جلوگیری از مصرف ناخواسته API اجتناب شد.

 
## Latest assistant quality and provider resilience update (2026-12-13)
- Added a concise Persian audit presentation for the chat: clear verdict, up to three priority issues, optional follow-up improvements, and one practical next action. Full evidence remains stored in the audit record for follow-up and exports.
- Each completed audit now starts or reopens a dedicated conversation whose context contains the full audit evidence, crawl data, and AI analysis. Follow-up questions can use the report without requiring copy/paste.
- Chat prompts now include the owner's confirmed VORNEX profile (services, stack, target markets, preferred work, communication preferences, and do-not-claim constraints). In local DEBUG mode, this is loaded only when exactly one confirmed profile exists; production uses the authenticated owner's profile only.
- Added safe bulk deletion to the audit-history endpoint and UI: individual selection, select all, selected deletion, and delete all. Deletion removes owned audit records and stored screenshots.
- Differentiated user and assistant message bubbles with clearer alignment and contrast.
- Gemini 3.8 Flash returned a temporary 503 high-demand response during live acceptance. Verified Gemini 3.5 Flash Lite as an available fallback and added model fallback for transient provider-unavailable errors; the actual model used is recorded in responses and message history. Default preference remains Gemini 3.8 Flash. Gemini HTTP calls now use a 30-second timeout and one attempt per request before model fallback, avoiding unbounded waits.
- Website opportunity analysis now requests JSON MIME output from Gemini to reduce malformed JSON responses.
- Live website crawl of mohamadfereidouny.com completed on 8 pages; AI analysis succeeded using the provider's JSON response mode. A live follow-up using Gemini 3.5 Flash Lite successfully answered from the stored audit context (34.5k-character context payload).
- Validation: Django check clean; website audit + AI analysis tests 41/41 PASS; frontend production build PASS; migration drift check clean. Earlier streaming follow-up with Gemini 3.5 Flash Lite passed. Deterministic regression test with a simulated 503 confirms both generation and streaming fall back to Gemini 3.5 Flash Lite and report the actual model. A live browser audit and follow-up were completed; the follow-up answer used the saved report context. The app now synchronizes the conversation model picker with the actual model returned by the audit so follow-ups do not unnecessarily jump back to Gemini 3.8.

 
## Conversational quality and live timeout fallback update (2026-12-13)
- Refined the general assistant system instruction: answer the exact question first, default to natural Persian, avoid mixed-language prose, forced headings, filler, repeated summaries, and generic advice; ask one focused question only when essential.
- Fixed Gemini transient timeout classification. The SDK's ReadTimeout message is "The read operation timed out", which did not match the previous "timeout" substring check. ReadTimeout, ConnectTimeout, network errors, and timed-out messages now map to ProviderUnavailableError.
- Live streaming acceptance reproduced a Gemini 3.8 Flash read timeout, then successfully retried with Gemini 3.5 Flash Lite. The stream completed and returned the actual fallback model. The response was concise Persian and used the saved website audit context.
- Deterministic regression checks confirm both non-streaming and streaming fallback for simulated 503/read-timeout failures; audit selected/all deletion regression also passes.
- Validation: 41/41 AI analysis + website audit tests PASS; Django check clean. Frontend production build PASS after all changes.


## Milestone U2: release-candidate regression and audit-history acceptance (2026-12-13)

- Re-ran the complete backend test inventory in bounded batches: core.tests (13), auth/owner-profile/settings-security (21), scoring (8), strategy-memory/streaming/summaries (7), AI-analysis/website-audit (41), and prospects/Company Intelligence/import/evidence (39). Total: **129 tests passed**. All current test modules in backend/core were covered; no single combined test core run is claimed.
- Browser E2E passed for: authenticated assistant shell/direct URL entry/contextual help/responsive layout; audit history list, selected deletion, select-all and delete-all; login/logout; Prospect CRM/Company Intelligence/outreach draft/outcome; website audit/private screenshot/history; bounded crawler; Strategy Memory/analytics; CSV import; Owner Profile; chat Markdown/streaming UI/attachments; mobile layout.
- Replaced the stale identity_redesign_e2e.py fixture with a focused smoke test for the current app workflow. Added audit_history_bulk_delete_e2e.py to cover the actual history-selection and deletion contract.
- Repaired frontend/src/auditReport.ts with valid UTF-8 Persian labels and concise report wording. Confirmed source files contain Persian Unicode characters and no replacement characters; frontend production build passes.
- Final engineering checks: manage.py check clean; makemigrations --check --dry-run reports no changes; frontend production build passes; security boundary check passes (24 frontend files, no provider-key leakage; private storage and ignore rules pass).
- A production-style check --deploy using temporary, non-production environment values passed core HTTPS, secure-cookie, DEBUG, PostgreSQL-selection, host, CORS and CSRF checks. Only HSTS include-subdomains and preload warnings remain intentionally open pending a real domain/subdomain inventory.
- No real API call, production credential, DNS change, paid service activation, external outreach, or deployment was performed in this milestone.
- Release status: **engineering regression candidate ready for owner acceptance**. Public deployment remains blocked on hosting/domain/TLS topology, real PostgreSQL credentials, private media storage and backups, provider privacy review, production environment secrets, and the final owner-run live AI acceptance test.


- Added a bounded owner-support mode to the assistant instruction: practical business/project guidance plus non-clinical reflective support for motivation, stress and decisions. It must not diagnose or claim to be a psychologist/therapist; it should listen, distinguish facts from interpretations, and suggest one realistic next step.


### Milestone U3: website analysis payload optimization (2026-12-13)
- Website AI analysis input reduced: maximum 20 findings, 5 page summaries, and 12,000 characters of extracted page content.
- Website-analysis output token budget is now independently configurable via AI_WEBSITE_ANALYSIS_MAX_OUTPUT_TOKENS (default 2048); general chat retains AI_MAX_OUTPUT_TOKENS (default 4096).
- manage.py check passed; core.test_ai_analysis and core.test_website_audit passed (41 tests).
- This reduces prompt/output size but does not prove the provider/network timeout is resolved. Latest live analysis requests failed with ProviderUnavailableError; retry with a live provider request is still required.


### Milestone U4: compact chat layout and analysis review (2026-12-13)
- Chat top bar reduced to 54px desktop / 50px mobile; composer, model row, footer, and message spacing compacted to increase visible conversation height. Frontend production build passed.
- Reviewed latest live audit of mohamadfereidouny.com: crawl completed for 8 pages, 34 technical findings; AI analysis completed with Gemini 3.5 Flash Lite, 5 prioritized opportunities and 1 evidence-backed company snapshot.
- Analysis quality is useful as a first-pass technical/commercial summary, not yet client-ready: some findings repeat across pages; company-content extraction is sparse; one H1 opportunity is phrased broadly although its cited finding is page-specific.
- Current UI/UX coverage is partial: sampled keyboard focus visibility, form labels, and heading hierarchy. It does NOT perform a complete visual design/usability review, full responsive/device testing, WCAG conformance audit, or end-to-end interaction testing.
- Temporary audit inspection scripts removed. No deployment or external changes.


### Milestone U5: responsive UX evidence (2026-12-13)
- Website page inspection now measures a 390x844 mobile viewport after the desktop screenshot: document horizontal overflow, visible interactive control count, small touch-target count, and candidate overflowing elements. No controls are activated and no forms are submitted.
- Mobile layout metrics are included in per-page crawl summaries and passed to the AI analysis as bounded structured evidence. The prompt explicitly prevents inferring visual quality from geometry metrics alone.
- New evidence-backed findings cover confirmed horizontal document overflow and repeated small touch targets; thresholds are conservative to reduce false positives.
- Live verification on https://mohamadfereidouny.com/: 390px viewport, document scroll width 390px (no horizontal page overflow), 7 visible interactive controls, 1 sampled small target; no mobile finding triggered. One decorative/positioned element extends beyond viewport bounds but does not expand document width.
- Django check passed; 41 tests across core.test_ai_analysis and core.test_website_audit passed. This is responsive-layout sampling, not yet full visual-design or journey/usability analysis.


### Milestone U6: multimodal homepage visual review (2026-12-13)
- Added WebsiteAudit.mobile_screenshot with migration 0014_websiteaudit_mobile_screenshot; deletion lifecycle removes both desktop and mobile files.
- Playwright now captures root homepage screenshots at 1440x1000 desktop and 390x844 mobile after a short client-rendering settle delay. Both files remain in private media storage.
- The website AI analysis sends both screenshots to Gemini as image attachments. The single analysis response includes structured visual observations with allowed categories, severity, viewport, exact homepage URL, confidence, impact, and recommendation.
- Visual findings are normalized and stored separately from deterministic technical findings. The chat-facing audit report now includes visual summary/strengths and viewport-specific observations.
- Live acceptance on mohamadfereidouny.com: 8 pages crawled; desktop screenshot 606,283 bytes; mobile screenshot 214,662 bytes; Gemini 3.5 Flash Lite returned a mobile hero/card overlap observation with 0.85 qualitative confidence. A manual vision-only probe also confirmed the image interpretation path and detected desktop hydration timing; screenshot capture wait was increased to reduce skeleton-state captures.
- Visual coverage is intentionally limited to the homepage screenshots. Other crawled pages are assessed using structural and technical evidence. No interactions are activated and no full WCAG/Lighthouse/user-journey conformance is claimed.
- Validation: Django check clean; migration drift check clean; 42 AI analysis + website audit tests passed; frontend production build passed.
- No deployment, external outreach, DNS change, or new paid provider was activated.


### Milestone U7: visual payload efficiency and screenshot integrity (2026-12-14)
- New desktop and mobile homepage captures are now JPEG quality 78 instead of PNG, reducing image payload while preserving the 1440px desktop and 390px mobile viewport captures.
- Verified against the owner's public homepage: desktop capture 127,405 bytes and mobile capture 38,568 bytes; both carry valid JPEG signatures. This is approximately 80% smaller than the previously recorded PNG pair (606,283 + 214,662 bytes). Console encoding interrupted the diagnostic after the byte/signature checks; capture itself completed.
- The analysis attachment loader now detects JPEG by magic bytes and continues supporting historical PNG screenshots. Screenshot storage names and private screenshot response content types now match JPEG captures.
- Repaired Persian visual-scope and recommendation fallback strings using explicit Unicode escapes to avoid source-encoding corruption.
- Validation: 42/42 AI analysis + website audit tests passed; Django system check clean; migration drift check clean; frontend production build passed.
- This optimization reduces image transfer size only. It does not establish a guaranteed provider response-time improvement; network/provider latency remains a separate variable.
- Visual analysis remains limited to desktop/mobile screenshots of the homepage. Other crawled pages receive structural/technical analysis; no complete visual review, full interaction testing, Lighthouse run, WCAG conformance audit, or penetration test is claimed.
- No live Gemini website-analysis request, deployment, DNS change, paid service, or external outreach was performed in this milestone.


### Milestone U9: explicit AI rate-limit handling and consistent API errors (2026-12-14)
- Live logs confirmed that website crawl succeeds, while Gemini website analysis can fail with HTTP 429 rate limiting. This is a provider/quota condition, not a crawl or JSON parsing failure.
- Website AI analysis now returns HTTP 429 with `ai_rate_limited` for rate-limit exceptions instead of masking them as generic HTTP 502. Other provider failures remain distinct.
- Frontend uses one JSON response reader for API endpoints, handles non-JSON responses safely, and maps known AI provider/rate-limit codes to Persian explanations instead of displaying raw machine codes.
- Added regression coverage for provider rate limiting. Validation: 43/43 combined AI analysis + website audit tests passed; frontend TypeScript/Vite build passed; Django system check and migration drift check passed; security boundary check passed.
- Live AI analysis was not retried, to avoid repeated provider requests while rate limiting is active. No API key, paid service, deployment, DNS change, or external outreach was changed.


### Recovery incident: frontend source integrity (2026-12-14)
- Historical incident: during API error-message handling edits, frontend/src/App.tsx was damaged beyond the two helper lines and the source build failed. This was subsequently reconstructed; see the Recovery milestone below.
- No Git repository, editor-local history, .bak source, or other App.tsx copy was found in the checked project/user locations. A copy of the damaged file was preserved as frontend/src/App.tsx.recovery-damaged-20261214.bak.
- The last previously successful compiled frontend bundle remains in frontend/dist. vite preview serves it at http://127.0.0.1:4173/; a Playwright smoke check returned HTTP 200 and rendered the SPECTRA owner-login screen. This verifies only the static compiled frontend entry, not authenticated API workflows.
- Recovery was completed on 2026-12-14; see the Recovery milestone below. Deployment remains blocked until all release gates are satisfied.



### Recovery milestone: frontend source reconstructed and production build restored (2026-12-14)
- Reconstructed `frontend/src/App.tsx` into a separate candidate first, using the surviving streaming/audit/UI tail and the previous compiled release as reference. The damaged original was preserved under `storage/recovery/App.pre-recovery-20261214-093817.tsx`; the earlier `.bak` is also retained. The known-good compiled bundle and lazy-loaded Markdown assets remain archived under `storage/recovery/known-good-dist-20261214/`.
- Promoted the reconstructed source only after an isolated TypeScript check passed. Removed temporary duplicate source/config files from the active frontend source tree.
- Restored the Vite source entry in `frontend/index.html`; corrected the frontend build script to run `tsc -b && vite build`. Current production build succeeds: 481 modules transformed; main JS ~333 KB, Markdown lazy chunk ~333 KB, CSS ~69 KB.
- Fixed two misleading hook-like helper names that triggered React Hooks lint errors and repaired a missing dependency in the Prospect list callback. Oxlint now exits 0 with no errors; five non-blocking warnings remain around state synchronization in effects and ref cleanup.
- Browser smoke checks passed on desktop (1440x1000) and mobile (390x844): HTTP 200, SPECTRA owner-login renders, no browser page/console errors. Integrated Vite-to-Django smoke passed: frontend HTTP 200, auth session HTTP 200 (anonymous as expected), API health HTTP 200.
- Django system check passed; migration drift check reports no changes; security boundary check passed (25 files scanned, no provider key material, private storage/ignore rules and placeholder-only production template verified).
- Production-style `check --deploy` passed core HTTPS/secure-cookie/PostgreSQL/host/origin checks when temporary test-only values included HTTPS redirect and a one-year HSTS max-age. Only HSTS include-subdomains and preload warnings remain; both stay disabled until the actual domain and subdomain inventory is known.
- Full backend suite (151 tests) is running as a background process for a reliable result. A previous complete attempt reported one IP-throttle test failure (401 vs expected 429); that exact test passes when isolated, so the suite result must be checked before release. Do not claim all backend tests passed until the active run finishes.
- No production credentials, public domain, hosting provider, PostgreSQL instance, private object storage, backups, DNS changes, paid services, live AI request, or deployment were configured. Public deployment remains blocked pending owner decisions and release gates in `docs/DEPLOYMENT_READINESS.md`.



### Final regression update after source recovery (2026-12-14)
- Full backend/core test suite completed: **151 tests, all passed** (201.751 seconds). This resolves the earlier non-reproducible IP-throttle failure; the isolated rate-limit test and the final full suite both pass.
- Authenticated browser acceptance passed with a temporary synthetic owner account that was deleted after the test: login, authenticated application shell, AI model catalogue (2 models; default `gemini-3.8-flash`), Prospect API access, session identity, logout, and return to login. No browser page or console errors. No Gemini generation request was made.
- Final frontend production build passed after all source changes. Oxlint exits 0 with no errors; five non-blocking warnings remain for state updates inside effects and focus-trap ref cleanup.
- The full deployment preflight remains green: Django check, migration drift, security boundary, production-style Django check with explicit HTTPS redirect and HSTS max-age. HSTS subdomain/preload warnings remain intentionally open pending domain ownership/topology.
- Source recovery is complete enough for a reproducible TypeScript/Vite production build and authenticated smoke acceptance. The old compiled build and damaged source remain archived for rollback/audit. This does not constitute public deployment approval.
- Current release gate: select hosting provider/region and public domain; decide same-origin routing; provision production PostgreSQL, private persistent media/attachment storage and backups; configure actual secret-manager values and Gemini key; confirm Playwright runtime/network policy and provider data-retention terms; then execute production migration, HTTPS, owner-isolation, backup/restore and live acceptance checks. Obtain explicit owner approval before DNS changes or public release.
\n\n## Milestone: expanded website crawl budget and UX-first evidence ordering (2026-12-15)\n- Removed the former 20-page request ceiling and 40-link discovery cap. Crawl requests now accept 2–5,000 same-host pages; the assistant requests the 5,000-page safety ceiling. Sitemap discovery supports up to 20 documents / 10,000 candidate URLs.\n- Crawl output records discovered URL count and whether queued URLs remained at the safety ceiling. All crawled page summaries are retained; AI context considers up to 100 summaries / 30,000 visible-content characters and up to 60 findings.\n- Observed findings are prioritized in this order: mobile UX, accessibility, availability, broken internal links, performance, security, then SEO. The AI analysis instruction follows the same UX-first priority.\n- Important limitation: screenshot-based visual review still covers only homepage desktop/mobile screenshots. Other pages are checked through extracted content and measured mobile layout signals.\n- Worker thread continues independently if the browser/client disconnects, but is not durable across backend process restarts. Restart-resume is not implemented and must not be promised.\n- Focused validation: 46 website-audit and AI-analysis tests passed; Django system check clean; migration drift check clean; frontend TypeScript check and Vite production build passed. Full core-suite run was started but exceeded the remote execution window; its result is being checked separately.\n

## Milestone: expanded website crawl budget and UX-first evidence ordering (2026-12-15)
- Removed the former 20-page request ceiling and 40-link discovery cap. Crawl requests now accept 2 to 5,000 same-host pages; the assistant requests the 5,000-page safety ceiling. Sitemap discovery supports up to 20 documents / 10,000 candidate URLs.
- Crawl output records discovered URL count and whether queued URLs remained at the safety ceiling. All crawled page summaries are retained; AI context considers up to 100 summaries / 30,000 visible-content characters and up to 60 findings.
- Observed findings are prioritized in this order: mobile UX, accessibility, availability, broken internal links, performance, security, then SEO. The AI analysis instruction follows the same UX-first priority.
- Important limitation: screenshot-based visual review still covers only homepage desktop/mobile screenshots. Other pages are checked through extracted content and measured mobile layout signals.
- Worker thread continues independently if the browser/client disconnects, but is not durable across backend process restarts. Restart-resume is not implemented and must not be promised.
- Focused validation: 46 website-audit and AI-analysis tests passed; Django system check clean; migration drift check clean; frontend TypeScript check and Vite production build passed. Full core-suite run exceeded the remote execution window; no full-suite pass is claimed.


## Milestone: Gemini transient-failure recovery and chat workspace refinement (2026-12-15)
- Gemini text generation now retries transient HTTP 503/429 failures once per model with a short backoff, then switches to the alternate verified Gemini model and retries there. Both verified models can act as primary or fallback; authentication and invalid-request failures are not retried as transient outages.
- Added regression tests for retry-after-503 and switching models after repeated 503 responses.
- Removed the duplicate audit-progress panel from the welcome URL form. The single progress panel remains centered above the chat composer.
- Refined conversation width, message spacing and surfaces, composer sizing, and replaced the text-arrow send control with a Telegram-style paper-plane SVG.
- Validation: 59 focused backend tests passed; Django system check and migration drift check passed; frontend TypeScript check and Vite production build passed; `git diff --check` clean.
- Remaining provider limitation: if both verified Gemini models are unavailable simultaneously, AI interpretation can still be temporarily unavailable. The website crawl itself is stored separately and can be analyzed again after provider recovery.


## Milestone: resilient root-page crawl completion (2026-12-15)
- Root-page inspection success is now tracked independently from screenshot capture; screenshot failure no longer incorrectly marks a successfully inspected homepage as a failed crawl.
- Desktop and mobile screenshot capture failures are isolated and logged; the crawl can complete without optional screenshots.
- Root-page failure records retain the underlying inspection error code and message instead of replacing every failure with a generic crawl error.
- Audit persistence now safely skips absent screenshot files.
- Regression coverage verifies a successful root-page crawl when screenshots are unavailable.
- Validation: 60 website-audit, AI-analysis, and AI-provider tests passed; Django system check and migration drift check passed; live local crawl of VORNEX Atelier completed successfully (1 page, 0 failed, 0 same-host navigable links).
