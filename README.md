# HydronicS Lead Intelligence Assistant

[Live interactive demo](https://manish-sdu.github.io/HydronicS-Lead-Intelligence-Assistant/) ·
[Interview guide](docs/INTERVIEW_GUIDE.md) ·
[Validation evidence](docs/VALIDATION.md)

**Purpose:** turn scattered fictional sales signals into an explained, routed and reviewable lead card. It is a standalone Case A prototype for the Danfoss Climate Solutions / HydronicS interview process.

This is an independent, unofficial demonstration using only the supplied fictional data. It does not send outreach, call Danfoss systems or claim to be an official Danfoss product.

## Start here (Windows PowerShell)

1. Extract the ZIP to a normal folder. Open PowerShell in that folder (the folder containing `webapp.py`). Python 3.10+ is required; 3.11 or 3.12 recommended.
2. To see the existing results without installing anything, double-click `demo.html`. It is an interactive **offline snapshot**, not live AI.
3. For the working local application:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe webapp.py
```

Open http://127.0.0.1:8765/ if your browser does not open automatically. Ctrl+C stops the server. The lead desk puts qualified leads first, with one-click status/segment/search filters, the assigned owner and next step. Use **Add signal** to classify a new signal or import a workbook; **Export leads** downloads the filtered queue. Open the disclosures for score reasoning and source evidence.

On macOS/Linux replace `py` with `python3`, and `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

## Mandatory before interview: run real AI

The precomputed outputs are a rule-based baseline and must never be described as LLM results. The Python classification adapter and cache were tested against a mock server. The separate, optional WebLLM assistant runs real inference in your browser to explain reports and suggest edits to sales plans; it does not classify signals or replace the Python adapter.

### Option 1: local model, no API key

Install Ollama from https://ollama.com/ and run:

```powershell
ollama pull qwen2.5:7b
ollama run qwen2.5:7b
```

Exit the interactive model prompt with `/bye` (keep the Ollama service running). In the project terminal:

```powershell
$env:LLM_ENDPOINT = 'http://localhost:11434/v1'
$env:LLM_MODEL = 'qwen2.5:7b'
.\.venv\Scripts\python.exe webapp.py
```

A small local model is a starting point, not a validated recommendation for this task. If it fails JSON/evidence checks, select a stronger instruction model available on your hardware. Model download and inference depend on your computer. The endpoint must support OpenAI-style chat completions and JSON object response format.

### Option 2: existing compatible API access

Set `LLM_ENDPOINT` to the provider's OpenAI-compatible base URL, `LLM_MODEL` to an available model ID, and `LLM_API_KEY` to your own key in the shell. Never put a real key in this project. Provider availability, JSON support, costs and free quotas vary. A ChatGPT subscription does not automatically include API access. Only use fictional records; the selected external endpoint receives them.

### Validate a model and create measured results

In the app, select **Live LLM / cache**, tick **Bypass LLM cache**, and first classify one unseen fictional signal. Inspect the origin (`LLM live`), source quotations, reason, assigned owner and score. If it says `Offline fallback after LLM failure`, the live AI call did not succeed. Fix the endpoint/model/quota/JSON issue first. The pipeline stops making further live requests after a failure and routes remaining fallback outputs to review.

Then use the CLI to produce a separate full AI results folder and evaluate it:

```powershell
.\.venv\Scripts\python.exe run.py --mode llm --force --out outputs/ai_run
.\.venv\Scripts\python.exe evaluate.py --results outputs/ai_run/results.json --out outputs/ai_run/evaluation.json
```

Inspect mismatches and counts of `LLM live`, `LLM cache` and fallback. Don't report a mixed run as pure model performance. Check the original evidence and interpretations manually, especially S-004, S-017, S-018, S-020 and S-024. Cache stores only validated classification objects, keyed by complete signal, model, endpoint, prompt and offer hints. Scoring and routing are recomputed. Re-run in the app without bypassing cache for the interview, and process at least one new fictional signal live. Full runs are sequential and may be slow on CPU; do not make a full live batch the critical path of a ten-minute demo.

The local dashboard starts with the shipped offline snapshot on each browser reload. Reprocess in LLM mode to load your cached results. To make a separate backup with genuine model outputs, preserve the shipped `outputs` first, copy your actual AI result/evaluation files into a separate project copy, run `build_demo.py`, and clearly label the model origin; edit the static method note if necessary. Screenshots of your actual AI run are also sufficient.

## Optional Streamlit interface

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-streamlit.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit implementation is included but could not be runtime-tested in the build environment (package unavailable). The dependency-light browser app is the recommended demo interface and was tested at the HTTP API and rendered JavaScript levels separately.

## Reproduce the offline run and tests

```powershell
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe evaluate.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe build_demo.py
```

`outputs/results.json` retains all 30 original records, original text and evidence. `all_signals.csv` is the audit/export view; `qualified_leads.csv` includes only qualified records. `summary.json` and `evaluation.json` contain measured offline results. The manual baseline was informed by the entire sample and is not independent ground truth. Tests include unseen synthetic signals and a mocked LLM service; they do not demonstrate multilingual model quality.

## Architecture

`read_workbook` → `heuristic` or `llm_assess` → strict schema and verbatim evidence checks → deterministic deadline parsing, score and routing → conservative duplicate grouping → status/next action → browser or Streamlit interface.

The browser dashboard is generated from `docs/dashboard_template.html`. `build_demo.py` writes both `demo.html` and the GitHub Pages entry point, `index.html`. The header logo and ICO favicon are served from `assets/`. Danffy uses the original PNG artwork in `assets/danffy/`, with subtle launcher motion that respects reduced-motion preferences.

- **Overview:** switch lead activity between Source and Day. Select a status, intent, source, day or market to filter the other charts in place. Select again to remove a filter, or use Reset. Each chart retains its own alternatives. Danffy advances to the next pending plan within the selection, then open tasks. Red dates are within 14 days of the analysis reference date. Preview matching records without leaving the report; use the arrows to browse and Escape to close.
- **Workflow:** select a stage count to preview its records or the Reviewed ring for decision history. Reviewed includes approvals and rejections, not just finished tasks. Approval creates a **To do** task or a **Ready to send** draft. Copying does not send an email or complete the task. Confirming a duplicate links both records without another task or budget. Rejection removes a plan from open work without disqualifying its lead.
- **Personalised queue:** Danffy fits a small regularized logistic regression in the browser using approvals (including edited approvals) and rejections of active leads. Market, buying intent and source influence the order within drafts and follow-ups after deadline ordering. The overview recommendation follows that queue. Expand the learning summary to see each factor. This models review preferences, not sales outcomes. It never changes the lead score, sends outreach or bypasses review. Undo removes an example; completing or reopening a task does not add one.
- **Danffy's recommendation:** the Overview card shows the next action, owner and available deadline and project budget. Danffy blinks, gestures and follows the pointer within the card. Hover or focus the controls to trigger a gesture. CSS moves clipped portions of the original illustrations; reduced-motion mode keeps them still.
- **Ask Danffy:** select the Overview shortcut or the assistant's third tab. Ask in English or Danish (e.g. "Who has the most pending work?" or "Sammenlign markeder"), or select a report. Local keyword matching chooses a predefined report. Calculations use the full current dataset, independent of Overview filters. Select a bar to inspect records and review pending plans. Starred report types stay in this browser and refresh from current data; questions and report contents are not saved. CSV exports the underlying rows. PDF opens the browser print dialog.
- **Queue insights:** expand the alert above Learning to inspect pending active leads received at least 14 days ago, the busiest assigned workload when it is at least twice the lightest open workload, or a change of at least three active signals between the last two seven-day periods. Dates use the dataset reference date. Plan evidence includes the scoring rationale. These calculations work without AI.
- **Optional local AI:** in Ask Danffy choose Qwen 2.5 Instruct 0.5B (~300 MB) or 1.5B (~900 MB, allow ~2 GB GPU memory), select **Enable AI** and wait for **Ready**. WebLLM uses WebGPU in a browser worker. Use HTTPS or localhost with a supported GPU and hardware acceleration. Each model downloads separately from jsDelivr, Hugging Face and GitHub; browser caching can reduce later downloads. No API key, paid inference service or ChatGPT subscription is required. Use **Stop** or **Turn off** to release the worker before switching models. Reloading leaves AI off.
- **Model storage:** WebLLM stores downloaded models in the browser profile's Cache Storage for the site, not the Downloads folder. **Turn off** releases the running model but keeps the files. In Ask Danffy, turn AI off, select a cached size and choose **Remove … download** to delete its model files from that browser without clearing decisions, saved reports or the other model. Enable it again to download a fresh copy.
- **Plan suggestions:** in Queue, select Drafts or Follow-ups. **Suggest next step** previews an internal task. Eligible drafts also offer **Personalise email**, which generates a project question inside a standard email. The local model uses the signal text, intent and solution area. Check the preview against Evidence, choose **Use suggestion** to replace the editable field, and approve separately. Leaving the plan during generation stops the worker. Deadlines, mandatory checks and email eligibility remain rule-based.
- **Sales outcomes:** expand a completed active lead in Activity to record Won or Lost independently of task completion. The CSV includes the outcome. After 20 recorded outcomes, Activity shows the historical win rate as a rough baseline for comparable future opportunities, not a calibrated deal probability or revenue prediction. This minimum is a display threshold, not a guarantee of accuracy. Undoing a decision removes its outcome.
- **Report summaries:** select a report and ask "Summarise this for a sales meeting". Summaries use report metrics and the first chart entry. Recognized ranking questions such as "Which project has the largest budget?" use dashboard results and suggested actions directly, without generating prose.
- **AI limits:** the browser uses the matched report (or current report for follow-ups), up to 12 chart entries and the preceding exchange on that report. Questions and report data are not posted to a model API. The dashboard calculates figures and ranked results; generated text is advisory, can be wrong and cannot execute actions. Verify against the chart. If loading fails, the normal reports still work.
- **Report scope:** budgets are disclosed project values on qualified leads, not revenue. Workload combines pending plans and approved open tasks. Pipeline gaps count rejected plans first, then other exclusions, not confirmed lost deals. Deadlines use the dataset reference date. The weekly report separates deadlines from outstanding checks and other active tasks. Sparklines show signal intake over the matching receipt dates, not changes in historical pipeline value.
- **Danffy's question:** select the speech bubble beside Danffy to open a suggested report for the current workspace. The figures use the full dataset, just like Ask Danffy. Select Danffy himself for the queue, or dismiss the bubble until reload.
- **Find learning:** select **Try learning** beside **Review plan** on Overview. After eligible decisions it shows **Learning** and the training example count. This opens the next eligible draft or follow-up with the factors expanded. Refreshing the `#danffy-learning` link reopens the panel; closing it returns to the normal dashboard.
- **Start over:** select **Reset decisions → Reset all** in Learning or Danffy's Activity view. This clears decisions, unsaved edits, task history, sales outcomes, confirmed links and learned preferences for the current dataset in this browser. The original signals remain intact.
- **Chart insights:** teal shows qualified signals within each intent and source total. Hover or use Tab to see qualification rates, intent shares, market budgets and team workload without filtering. Status cards, the donut and its legend highlight together.
- **Danffy:** the bottom-corner assistant always waves with a question mark. On lead cards the pose follows the recommended or selected lead: chart for qualified or nurture, wrench for review required, expired or duplicate, and wave for not relevant or no matching lead.
- **Approval queue:** open Danffy in the corner. The badge and ring count pending plans across the full dataset. Click a bar to filter by deadlines, checks, drafts or follow-ups; click again to clear. The small ring beside a plan shows priority out of 100. Expand **Evidence** or **Email draft** to review details, then edit, approve or reject. Only qualified, outreach-allowed non-tenders without unresolved checks get a draft. Duplicate and expired items are internal checks, not new opportunities.
- **Similar leads:** expand this section in Danffy's queue or the Leads panel to compare up to three active projects in the same market. Select a match to inspect its current workflow and next step. The browser builds a binary TF-IDF index from the current dataset, ranks descriptions by cosine similarity and adds 0.2 for shared buying intent. Without matching intent, similarity must reach 0.1. Shared terms and intent explain the ranking. The section stays hidden without matches. This is local retrieval, not a prediction of sales success; it does not change rule-based priority or outreach eligibility.
- **Signals received:** Ask Danffy plots dated signal counts for the selected report. Each bar shows its date range and count, including empty intervals. The last interval ends on the latest receipt date.
- **Approved email:** confirm the customer email before approval. Bundled fictional leads use non-deliverable `.example` addresses; replace these for actual delivery. Enter a recipient when one is missing. The internal owner's address is never substituted. Select **Email** beside a ready draft in Activity or lead details to open the recipient, subject and approved message in your mail app. Review and send there, then mark complete manually. Use **Copy draft** if no mail handler is configured.
- **Activity:** the chart separates unchanged approvals from approvals with edits. Both count toward the approval rate. Inspect decisions, copy approved drafts or undo a decision. Decision time measures the last visit to a plan, not time saved. Approval changes the dashboard and CSV, never the underlying classification, workbook, CRM or email system. Rejection leaves the source lead unchanged. Decisions on the bundled sample are stored in this browser's local storage (including recipient edits); avoid sensitive information. Manual and uploaded datasets are session-only. Reprocessing a workbook resets the session queue.
- **Hydronics markets:** switch between lead shares and disclosed qualified project budgets. Missing budgets are excluded, not treated as zero. Export the selection as CSV or use Print report to print or save the overview as a PDF.
- **Leads:** combine status, segment, owner, source and search filters independently of the overview. Export includes all matching pages.
- **Follow-ups:** priority shows approved open tasks before pending decisions. Filter by workflow stage, then select a record to review, complete or reopen it. The Tasks done ring counts completed tasks out of all created tasks; click it to reset the stage filter. Danffy’s Activity history shows completion and reopening times. Undo removes the decision and its task history, restoring the original record.
- **Team:** switch between active leads (Qualified, Review required or Nurture) and open tasks by owner. Completing a task reduces workload without removing the lead. Follow-ups and Team export the selected view, including workflow stage, completion date and confirmed duplicate link where applicable.

- `src/ingestion.py`: workbook schema and immutable source fields.
- `src/classifier.py`: offline rules and live LLM adapter; `src/schemas.py`: validation.
- `src/business.py`: dates, scoring, routing, duplicate grouping and next actions.
- `src/pipeline.py`: orchestration, review, exports and origin labels.
- `config/scoring.json`: adjustable scoring weights and thresholds.
- `config/sources.json`: public Danfoss category references verified 14 Dec 2026; no numerical claims or product selection.
- `prompts/classification_v1.txt`: system prompt; `data/evaluation_baseline.csv`: provisional sample-based expectations.
- `webapp.py`, `demo.html`: local app and standalone snapshot; `app.py`: Streamlit alternative.

## Business decisions and limits

- Use 7 December 2026 as the supplied reference date; do not use the interview date for sample priorities.
- Commercial building scope is individual offices, hotels, hospitals, schools and labs, even if connected to district heating. Network-side waste heat (S-017) is review-required; residential-only (S-018) and vague S-020 are provisionally Not relevant plus review, not definitive rejection.
- S-024 is relevant and high score, but missing deadline requires review. S-011 is expired, not irrelevant. S-008/S-016 merge conservatively without summing values; the raw duplicate stays auditable.
- For known country and segment, route exactly; for uncovered country use the workbook fallback; missing country, multiple owners or uncovered segment in an otherwise covered country requires review.
- Scoring is a heuristic policy, not a probability of conversion. Information quality can lower sparse high-value opportunities, so calibration with sales is needed. A project budget is not Danfoss revenue.
- Evidence validation verifies literal substrings, not whether the model's reasoning actually follows. The LLM can still misinterpret data. No automated outreach, real enrichment of fictional firms, real CRM integration, scraping, fine-tuning, or claims of production readiness.
- Deadline parser covers the sample's explicit English/German formats plus ISO; other languages/formats require expansion. Offline multilingual patterns are deliberately narrow. Duplicate detection is sample-sized, conservative pair matching; false merges/splits remain possible. No authentication or database; local loopback use only. Never expose the local prototype to the public internet.
- Scoring weights can be edited in config; the dashboard bar labels show the original 35/25/25/15 demonstration policy, so adjust its display if changing weight maxima.

See `docs/INTERVIEW_GUIDE.md` for the ten-minute sequence and suggested answers, and `docs/VALIDATION.md` for testing evidence and what remains.
