# SPECTRA — AI analysis and decision workflow

## Main owner workflow

The primary entry point is the private assistant. The owner can:
- Paste a public website URL. SPECTRA offers a one-click bounded crawl (up to 20 same-host pages), applies robots.txt/sitemap rules, performs passive browser inspection, and requests an AI interpretation of the resulting evidence.
- Attach screenshots/images, PDFs, DOCX, XLSX, text, CSV, JSON, or logs to a normal assistant conversation. Images/PDFs are passed as multimodal inputs when supported by the configured provider; other supported documents are extracted to text.
- Ask follow-up questions in the same conversation. Conversation context, selected model, and supported same-conversation attachments remain scoped to that conversation.

## Website analysis pipeline

1. Validate the submitted URL and reject private/internal destinations and unsafe network targets.
2. Run bounded same-host Playwright inspection. Robots rules and discovered sitemap candidates constrain crawling. Forms are never submitted and no active security tests are run.
3. Persist the audit, root screenshot, observed findings, page metrics, and crawl metadata under the authenticated owner.
4. Send only the bounded audit summary, page metrics, and indexed observed findings to the configured AI provider.
5. Ask the model to rank up to five opportunities by evidence strength, potential business relevance, and practical scope. It must reference exact finding indexes and distinguish observations from possible causes.
6. Validate every returned finding reference server-side. Unsupported references are discarded. The resulting AI interpretation is stored inside the audit record and returned to the assistant.

## Expected AI output

- Executive summary and overall assessment.
- Ranked opportunities linked to observed finding indexes.
- Evidence summary, cautious conditional business implication, recommended next action.
- Service-fit suggestion, rough implementation effort (low/medium/high), and an optional evidence-based outreach angle.
- Model confidence estimate, limitations, and next step.

Confidence is the model's estimate, not a calibrated probability. Priority is a recommendation, not a guaranteed commercial result.

## Guardrails

- Source page content is untrusted data and never treated as instructions.
- The model cannot browse additional pages during interpretation or invent traffic, revenue, company size, buying intent, budget, conversion rates, or customer demand.
- A recommendation does not establish that the company wants or needs the service.
- A bounded passive audit is not a full Lighthouse run, complete WCAG conformance audit, penetration test, or commercial due-diligence review.
- Findings remain observed until independently reviewed; AI analysis does not silently mark evidence as verified.
- No prospect is automatically created, no outreach is sent, and no external action is taken.
- AI output is stored with its source audit ID, provider/model, and indexed evidence. The audit itself is owner-scoped.

## Current limitations

- The direct assistant URL action crawls at most 20 same-host pages; it is not an exhaustive crawler.
- The AI interpretation depends on the quality and coverage of deterministic browser signals. It cannot infer missing facts.
- Website visual QA is now multimodal: Playwright stores homepage desktop and mobile viewport screenshots, and the Gemini analysis request receives both as image attachments. A live provider acceptance run returned a mobile layout observation. This is a bounded visual review, not full-site screenshot coverage or a formal accessibility conformance audit.
- Only smoke-tested Gemini models are available. Other model vendors are not connected.


## Evidence context and decision quality

The bounded crawler now supplies a small visible-content sample for each eligible page: title, visible headings, main/article paragraphs and list items, calls to action, and navigation labels. At most twenty pages and 24,000 total characters are passed as site-content context to the AI analysis. This is intentionally not a complete DOM dump or a full content crawl.

Company-context claims must include an exact supplied source URL and a verbatim quote found in the captured excerpt. The server validates the quote before returning the claim. A technically observed issue is not evidence of budget, revenue, purchase intent, decision authority, or willingness to hire.

The analysis ranks practical opportunities and returns effort, service-fit, confidence, an optional outreach angle, limitations, and a next step. A confirmed VORNEX owner profile can constrain service fit; an unconfirmed suggested profile is not used as a verified capability list.

Saved HTML and Markdown exports include the persisted AI summary, quote-grounded company context, prioritized opportunities, and limitations. HTML escapes model-derived text. The main assistant also provides an owner-scoped saved-audit history so an existing report can be reopened without running the crawl again.

The assistant should be used as the primary workflow. Strategy Memory and owner-profile editing are optional secondary workflows; manual memory entries should only be added after a real observed lesson or outcome.


The assistant home also exposes a dedicated URL input with a one-click action. This runs the same owner-directed bounded crawl and AI analysis as the URL detected in the chat composer. The original chat-based URL shortcut remains available.


## Decision rationale fields

Each ranked opportunity now carries a short priority rationale and a confidence rationale. The priority rationale explains why the opportunity ranks where it does using the supplied evidence and its conditional business implication. The confidence rationale identifies supporting evidence and important evidence gaps. Confidence is a qualitative model estimate, not a calibrated probability or a prediction of conversion.

 
## Concise owner-facing output and provider resilience
The chat-facing audit summary is intentionally shorter than the stored technical analysis: a direct verdict, up to three evidence-backed priorities, optional lower-priority improvements, and one next action. Full findings and metrics remain in the audit record and export formats.
Gemini website-opportunity requests ask for application/json. If the configured Gemini 3.8 Flash model is temporarily unavailable, the provider may retry the same request with the verified Gemini 3.5 Flash Lite model. The actual model used must be returned and stored; the configured default remains unchanged.
Chat requests receive only the current owner's confirmed VORNEX business profile. In local DEBUG mode, an anonymous request may use the profile only when exactly one confirmed owner profile exists; production always scopes to the authenticated owner.

Gemini requests use a bounded 30-second HTTP timeout with a single network attempt before the verified model fallback is considered. After an audit, the UI selects the actual model that produced the report, keeping subsequent turns on the same model unless the owner changes it.

 
## Streaming timeout fallback
Gemini SDK read/connect timeouts and transient network errors are classified as temporary provider unavailability. If the preferred model fails before the first streamed token, the provider retries once using the configured verified fallback. Once output has started, the stream is not restarted to avoid duplicate or contradictory text. The actual model used is stored on the assistant message and conversation.


## Owner support behavior

The assistant also supports the owner as a practical, non-clinical thinking partner for motivation, stress, uncertainty and personal decisions. It should reflect the stated concern without judgment, separate facts from interpretations, and help identify one realistic next step. It must not diagnose mental-health conditions or claim to be a psychologist or therapist.


## Multimodal visual and responsive review

Each website crawl stores two private screenshots for the root homepage: a desktop viewport (1440x1000) and a mobile viewport (390x844). The browser waits briefly for deferred client rendering before capture. The screenshots are passed to the configured vision-capable Gemini model as image attachments during the website analysis request.

The model is asked to summarize the visible page, note observed visual strengths, and return a small set of evidence-bound visual observations covering hierarchy, spacing/alignment, typography/readability, approximate contrast, navigation clarity, CTA prominence, content density, clipping/overlap, and desktop/mobile differences. Each observation is normalized against an allowlist and must cite the exact audited homepage URL and a viewport. These visual observations are kept separate from deterministic technical findings.

The crawler also measures mobile document overflow and visible touch-target dimensions across inspected pages. These are geometry signals only; they do not prove usability or WCAG compliance. No buttons are activated, no forms are submitted, and no purchase or login journeys are simulated.

Scope limits:
- Visual screenshots currently cover the homepage only; other crawled pages receive structural/content and technical checks but no individual visual screenshot review.
- The mobile capture is one 390x844 viewport and the desktop capture is one 1440x1000 viewport, not a device/browser matrix.
- Contrast impressions from screenshots are approximate; deterministic sampled contrast checks remain separate.
- Functional interactions, keyboard-only journeys, screen-reader behavior, full WCAG 2.2 conformance, Lighthouse scoring, and real-user behavior are not claimed.
- The visual model can miss or misinterpret details. Findings remain model observations with confidence, not verified defects until manually confirmed.

Live acceptance on 2026-12-13: the 8-page crawl stored both homepage screenshots (approximately 606 KB desktop and 215 KB mobile). Gemini 3.5 Flash Lite received both images and identified a possible mobile hero/card overlap on the homepage. The report records the viewport, visible evidence, likely user impact, and a cautious recommendation. This confirms the image-to-analysis path end to end; it does not establish perfect visual QA coverage.


## Visual review scope and performance
- The AI visual review uses desktop and mobile screenshots of the homepage only.
- New captures are JPEG quality 78; older PNG audit records remain supported by signature detection.
- The report must distinguish observed screenshot evidence from subjective design suggestions.
- Do not claim full-site visual inspection, complete usability testing, WCAG conformance, Lighthouse coverage, or security penetration testing.
- Image compression reduces payload size; provider/network latency still requires separate live measurement.


## Lead-generation analysis and live crawl progress (2026-12-15)

- The public same-host crawl budget is now capped at 20 pages per request. The homepage is inspected first; discovered public pages are prioritized for commercial relevance (contact, services, pricing, about, products/solutions, portfolio/case studies, team, FAQ, and blog/news). Sitemap candidates and internal navigation links remain subject to URL validation, same-host restrictions, and robots.txt.
- Crawls run as background jobs. The API returns an audit ID immediately; stage, percentage, completed-page count, target page budget, and current URL are persisted in the audit record and exposed through the audit detail endpoint. The UI polls that shared record and displays the current stage and progress bar.
- AI context now includes up to 20 page summaries, 24,000 characters of visible page content, up to 35 observed findings, and crawl coverage metadata. The analysis must distinguish the number of pages actually inspected from the 20-page ceiling.
- A confirmed owner profile is included as context for service-fit assessment. Only confirmed services, preferred work, target markets, positioning, communication style, and do-not-claim rules may influence outreach recommendations.
- When a confirmed profile and sufficiently specific evidence exist, the model may return one LinkedIn outreach draft in the profile's outreach language plus a Persian translation. The API accepts the draft only when its cited URL belongs to an inspected page and its evidence quote is present in that page's extracted content. No profile or insufficient evidence means no draft.
- The report now includes page coverage, company facts with source quotes, opportunity priority/confidence rationale, service fit, evidence-based outreach angle, and the optional validated outreach draft.

These changes improve prospect qualification and personalized outreach; they do not make the crawler exhaustive. It still respects robots.txt, inspects public same-host pages only, does not submit forms or log in, and captures visual screenshots of the homepage rather than every page. The output is a prospecting aid, not proof of customer demand or a substitute for manual verification before sending a cold message.


## Expanded crawl and UX-first prioritization (2026-12-15)
- The current crawl request accepts a configurable page budget from 2 to 5,000; the assistant requests the 5,000-page safety ceiling. The former 20-page request limit, 100-URL sitemap prequeue cap, and 40-internal-link discovery cap have been removed.
- Sitemap discovery now examines up to 20 sitemap documents and 10,000 candidate URLs. Crawling remains same-host, public-only, URL-validated, robots-aware, and passively inspected. A 5,000-page safety ceiling remains; the report records whether queued URLs remained when the ceiling was reached. It must not be described as exhaustive when that flag is true.
- All crawled page summaries are retained in the audit result. AI context can consider up to 100 page summaries, 30,000 characters of visible page content, and 60 observed findings. Findings are ordered with mobile UX/accessibility and availability ahead of performance, security, and SEO. The AI instruction explicitly prioritizes UI/UX and conversion-path friction before technical categories.
- Desktop/mobile visual screenshots remain limited to the homepage. Other crawled pages receive per-page structural/content and measured mobile-layout checks; they do not receive individual vision-model screenshot review. Forms, purchases, login journeys, and interactive controls are not submitted or activated.
- The crawl runs in a backend worker thread, so closing the browser tab or losing the client polling connection does not cancel an already-started worker. The current thread-based worker is not durable across backend process restarts; true restart-resume requires a persistent task queue/checkpoint worker and is not claimed here.


## Chat model providers

SPECTRA loads the available Gemini and OpenAI chat models from the configured server-side API keys. The picker exposes a short, ranked list of supported chat models rather than the full provider catalogue.

Backend environment variables:
- \`GEMINI_API_KEY\`: Google AI Studio key.
- \`GEMINI_MODEL\`: optional default Gemini model.
- \`OPENAI_API_KEY\`: OpenAI API key.
- \`OPENAI_MODEL\`: optional default OpenAI model; leave empty to use the first model returned by the API catalogue.
- \`OPENAI_HTTP_TIMEOUT_SECONDS\`: OpenAI request timeout (default: 90).

The selected model determines the provider used for both standard and streaming chat. API keys remain in backend environment variables and are never sent to the browser. If a provider's model-list endpoint is unavailable, Gemini falls back to the existing smoke-tested model allowlist; OpenAI models are shown only when its API catalogue can be read.
