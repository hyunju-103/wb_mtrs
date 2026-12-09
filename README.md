# MTRS Country Readiness Assessment

A Streamlit decision-support workspace for a Medium-Term Revenue Strategy (MTRS), with separate Policy and Analyst views. **Prototype; not an official or validated classification tool.**

## Launch locally

Python 3.11 or 3.12 recommended.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## GitHub / Streamlit Community Cloud

1. Create an authorized repository and upload the contents of this directory (including the hidden `.streamlit` folder). Keep `app.py`, `assessment.py`, `mtrs_framework.py`, `questionnaire.json`, and `requirements.txt` at the repository root.
2. In Streamlit Community Cloud, create an app from your GitHub repository. Set branch to `main`, main file path to `app.py`, and select Python 3.11 or 3.12 if offered.
3. Deploy. Open **Demo / reset** in the sidebar, acknowledge replacement, and select **Load fictional example** to explore the workflow. Use **Start blank assessment** for an authorized new case.
4. Confirm institutional authorization and application access controls before any deployment. The supplied source documents were labeled Official Use Only. This package does not include the original DOCX/PPTX, but it includes the source questionnaire text and original numeric framework. Do not publish the repository or app publicly or enter non-public country information without approval. A private repo alone does not establish approved hosting or suitable app access controls.

## Workflow

- **Policy View**: approach and timing cards, review coverage, eight decision areas, key constraints, action roadmap and evidence/rationale. Counts refer to workflow completion, never country readiness. Missing answers are explicitly unresolved or unreviewed.
- **Analyst View**: profile; 36 questions in the 12 original sections; country responses with institution and source reference; separate assessor review; eight consolidated decision areas; independent approach and timing decisions; final rationale and action register; optional diagnostic scores; export.
- The reform, strategy, capacity and action tables are editable. Click **Save table** before switching pages. Ordinary fields update when committed (e.g., Enter or focus change). Save a JSON snapshot before ending the session or refreshing; no durable server-side storage is provided.
- Import JSON from this tool or the previous numeric prototype. Legacy numeric responses are retained only in the diagnostic module; no qualitative findings are inferred. Imported decisions require fresh assessor confirmation.
- Excel export includes the decision, 36-question working table, decision areas, action plan, registers, quality checks and diagnostic details. Formula-like text is escaped. JSON is the editable backup format.

## Methodology and deliberate design decisions

Sources: user-supplied questionnaire dated 2026-10-22, 31-slide MTRS Readiness Assessment deck and the supplied `mtrs_framework.py` / Streamlit prototype. The deck (slides 22, 24–28, 30) explicitly requires professional judgment, not scores or counts, to select the approach and timing. Therefore the default decision workflow implements the six-step qualitative guide, with independent manual decisions. The eight-area mapping from questionnaire sections is an implementation mapping, not a source-provided scoring crosswalk. Area tags (Strength, Manageable gap, Launch constraint, Unresolved) and the finalization checklist are UI aids, not official classifications or approval rules.

The original `mtrs_framework.py` is retained unchanged. Its six need questions, ten readiness dimensions, RF/RI, weights, evidence-confidence calculation, context, gates and pathway logic are exposed in the optional diagnostic module. Thresholds and weights are illustrative, not empirically validated. A UI-layer guard in `assessment.py` distinguishes unknown from failed critical gates, withholds advisory pathway output until 50% numeric response coverage, valid need/RF/RI/overall indices and all six gates assessed, and ignores an election-block flag if no election is reported. This coverage threshold is an added prototype safeguard, not an official MTRS rule. Unknown responses are never plotted as zero. The numerical module does not modify any qualitative decision.

The fictional demo contains deliberately incomplete evidence and a draft decision, not a real country assessment. Finalization is a local checklist and assessor acknowledgment, not institutional certification. No external data, credentials, APIs, or real country assessments are bundled. No authentication or role-based permissions are implemented in the application; Policy/Analyst is a display choice, not an access-control boundary. No database, multi-user collaboration or automatic evidence verification is provided.

## Tests

```bash
python -m unittest discover -s tests -v
python -m py_compile app.py assessment.py mtrs_framework.py
```

The assessment engine and source syntax were checked in the build environment. Streamlit itself could not be installed there because network access to the package index was unavailable, so browser rendering and live Streamlit interactions require validation after installing dependencies. Recommended smoke test: load demo, edit a questionnaire response, switch views, save and re-import JSON, save a register row, download Excel, and verify that an empty diagnostic does not produce a recommendation.

## v2 — SOE-style interface

- Navy title band (#002244), blue active navigation (#009FDA / #0071BC), semantic green/amber/red status colors, and full-width section descriptions.
- Policy and Analyst views switch at the top; the sidebar is collapsed by default (expand it for save/import and fictional demo/reset).
- Government questionnaire and evidence review now display one question at a time. Twelve section buttons and question buttons allow direct navigation; Previous / Next also cross section boundaries. Section counts show entries, not readiness. Answers are retained in the active session; register tables must be saved explicitly.
- Eight decision areas have direct navigation and sequential buttons. The original evidence-based decision logic and numeric diagnostic remain separate and unchanged.
- The standalone HTML preview is for design testing, with editable qualitative forms and JSON export. Full numeric analysis, finalization, Excel export and JSON import are in the Streamlit app.
- Verification: nine assessment-engine unit tests passed; Python source compiles. Chromium preview navigation, response retention, decision-to-policy propagation, and mobile-width layout checks passed. Streamlit itself was not installed in the build environment, so deployed browser rendering remains unverified. Some native Streamlit controls differ from the HTML preview.
