# Validation report

## Executed on supplied workbook

Offline rules (not LLM), fixed reference date 2026-12-07:
- 30 signals; 24 relevant classifications; 23 unique relevant opportunities.
- 10 qualified, 10 nurture, 4 review, 1 expired, 1 duplicate, 4 definitively not relevant (status counts sum to 30).
- 30/30 segment, owner and status agreement against a provisional sample-informed manual reference, including blank expected owners. Not independent model accuracy.
- 30/30 literal evidence checks; offline rules preserve full original signal as evidence. This does not establish semantic correctness.
- 16 automated tests passed; see `outputs/test_results.txt`.
- Actual live model requests: 0. Mock HTTP model tests: passed (structured response and cache); model failure fallback test passed.
- Browser screenshot and rendered JavaScript smoke test passed: 30 rows, filters, 4 review items, lead selection, fallback owner; no JS exceptions.
- Local HTTP API tests passed: health endpoint, upload supplied workbook, classify unseen fictional signal. Direct browser navigation to localhost was blocked by the build environment policy, so UI and HTTP integration were checked separately, not as one complete live browser run. Streamlit was syntax-checked, not run; dependency installation failed in this environment.

## User validation required

1. Run the primary local UI on your own machine and check workbook upload, filters, export and live mode.
2. Configure a genuine multilingual LLM; verify its JSON and original-language quotations.
3. Process all 30, record mode counts, mismatches and examples; report results honestly. Evaluate unseen signals and preserve their expected labels before generating predictions.
4. Review the following ambiguous calls with a sales owner if possible: S-017 (network-side waste heat), S-018 (residential), S-020 (vague enquiry), S-024 (missing deadline). Weight calibration is unvalidated.
5. Create screenshots or a screen recording of the actual AI run.

## Sources

The original fictional workbook and original interview brief are included unchanged. The public Danfoss category references in `config/sources.json` were inspected on 14 December 2026. They support solution-family suggestions, not specific product fit, sizing or numerical claims. No web enrichment of fictional organisations was performed.
