# 10-minute live demo — Case A

Use this as a rehearsal outline, not a memorised script. The brief requests no slides. Bring laptop, screenshot backup and preferably record your own genuine model run. Keep total candidate work within the requested 4–6 hours. Be transparent about use of AI coding assistance and what you personally verified/changed.

## Before the interview

- [ ] Extract ZIP, install requirements, run `webapp.py` and open browser.
- [ ] Connect real model; confirm one previously unseen input says `LLM live`.
- [ ] Run all 30 in LLM mode, evaluate and inspect mismatches. Keep offline and model results separate.
- [ ] Rehearse on cache; test without network if using a local model. Record actual screen backup.
- [ ] Review code in `src/`, especially prompt, schema, score and routing; be ready to modify a rule live.
- [ ] Prepare one example of a model mistake and your response. Do not claim a mistake occurred if it did not.
- [ ] Decide what you would change with more time. Stop at six hours as requested.

| Time | Show | Say |
|---|---|---|
| 0:00–0:45 | Dashboard | “The bottleneck is converting noisy signals into trustworthy actions, not generating more text.” |
| 0:45–1:30 | Method tab / code | “AI interprets multilingual unstructured text. Rules calculate priority, deadline and ownership.” |
| 1:30–3:00 | Sample results | Show 30 signals, qualified/nurture/review statuses, actual run mode. Disclose cache if used. |
| 3:00–4:30 | S-008 | Hospital tender, 13 days, score explanation, Claire Martin, €2.8m project value and S-016 corroboration. |
| 4:30–6:30 | S-011, S-014, S-024, S-020 | Expired; Italy fallback; missing closing date; insufficient scope. Explain review before action. |
| 6:30–7:30 | New signal | Fresh LLM classification (bypass cache). Show exact evidence and deterministic owner. If live fails, say so and show backup. |
| 7:30–8:30 | Method / evaluation | Show actual offline and genuine LLM results separately. Explain evidence checks and provisional baseline. |
| 8:30–10:00 | Close | Explain pilot, scale, privacy, trade-offs and what you deliberately did not build. |

## Suggested opening

“I focused on the operational gap between raw signals and qualified, assigned opportunities. I built a hybrid assistant: a language model interprets the messy multilingual input; deterministic logic owns the business decisions. The salesperson gets a ranked lead card with its evidence, reason and next action. Ambiguous, duplicate or expired records are not treated as ready for outreach.”

Use the first-person claim only after you have run and understood the system yourself, and disclose AI assistance where appropriate.

## Questions

**Hallucinations?** Strict structured output; no generated owner, budget or date; verbatim evidence checks; no automatic sending; human review. A quote alone does not establish semantic truth.

**Trust the score?** Visible fit/intent/urgency/information points. Thresholds are assumptions, not conversion probabilities. Test calibration with sales; don't treat total project investment as sales revenue.

**What about 1,000 signals weekly / 10 languages?** Queue/batch processing and cache, CRM-backed ownership, reliable multilingual extraction with evaluation per language, versioned prompts and scoring, duplicate candidates with reviewer decisions, source licensing/privacy, audit trails and pilot metrics. Volume itself is not the main challenge.

**Why not RAG or agents?** The supplied business context is very small. Direct context is enough; use retrieval only if the technical catalogue grows. No autonomous email actions. Public source catalogue is reference guidance rather than enrichment of fictional firms.

**What if the model fails?** Explicit offline fallback and review, circuit breaker after failure, cache of successful validated responses, no false presentation of fallback as AI.

**Why score S-024 high yet review?** Relevant explicit tender but no closing date. Priority and actionability are separate; obtain the deadline before outreach.

**What would you improve?** Start with a sales pilot and more independently labelled multilingual signals, improve duplicate matching and date extraction, collect feedback then calibrate weights, integrate approved CRM workflow and permissioned sources.

**What did you learn?** Choose one actual observation from your own run, including a failure or adjustment; do not invent empirical outcomes.

## One good business question

“For signals spanning commercial buildings and district energy, should territory ownership follow the primary customer/project scope or the specific solution being procured?”

## Demo fallback

Open `demo.html` directly if Python fails. This snapshot was generated from offline rules, so it demonstrates the workflow, not live model output. Use your own screenshots/recording of a successful LLM run to demonstrate AI if network or model access fails. `dashboard.png` is a genuine offline screenshot included as a visual backup.
