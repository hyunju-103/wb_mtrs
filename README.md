# MTRS Country Readiness Assessment

A Streamlit decision-support workspace for a Medium-Term Revenue Strategy (MTRS), with task-based Home, Country Questionnaire, Assessor Review and Assessment Report navigation. **Prototype; not an official or validated classification tool.**

## Launch locally

Python 3.11 or 3.12 recommended.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## GitHub / Streamlit Community Cloud

1. Create an authorized repository and upload the contents of this directory (including the hidden `.streamlit` folder). Keep `app.py`, `assessment.py`, `mtrs_framework.py`, `questionnaire.json`, and `requirements.txt` at the repository root. **Include `frontend/index.html` and `backend.py`**, which are required by the shared HTML interface.
2. In Streamlit Community Cloud, create an app from your GitHub repository. Set branch to `main`, main file path to `app.py`, and select Python 3.11 or 3.12 if offered.
3. Deploy. Use **Load example** in the Home page’s Current Assessment panel to explore the fictional case, or **New assessment** to start blank.
4. Confirm institutional authorization and application access controls before any deployment. The supplied source documents were labeled Official Use Only. This package does not include the original DOCX/PPTX, but it includes the source questionnaire text and original numeric framework. Do not publish the repository or app publicly or enter non-public country information without approval. A private repo alone does not establish approved hosting or suitable app access controls.

## Workflow

- **Assessment Report**: approach and timing cards, review coverage, eight decision areas, key constraints, action roadmap and evidence/rationale. Counts refer to workflow completion, never country readiness. Missing answers are explicitly unresolved or unreviewed.
- **Country Questionnaire and Assessor Review**: profile; 36 questions in the 12 original sections; country responses with institution and source reference; separate assessor review; eight consolidated decision areas; independent approach and timing decisions; final rationale and action register; optional diagnostic scores; export.
- The reform, strategy, capacity and action tables are editable. Edits are retained in the current browser session while navigating. Save a JSON snapshot before ending the session or refreshing; no durable server-side storage is provided.
- Import JSON from this tool or the previous numeric prototype. Legacy numeric responses are retained only in the diagnostic module; no qualitative findings are inferred. Imported decisions require fresh assessor confirmation.
- Excel export includes the decision, 36-question working table, decision areas, action plan, registers, quality checks and diagnostic details. Formula-like text is escaped. JSON is the editable backup format.

## Methodology and deliberate design decisions

Sources: user-supplied questionnaire dated 2026-10-22, 31-slide MTRS Readiness Assessment deck and the supplied `mtrs_framework.py` / Streamlit prototype. The deck (slides 22, 24–28, 30) explicitly requires professional judgment, not scores or counts, to select the approach and timing. Therefore the default decision workflow implements the six-step qualitative guide, with independent manual decisions. The eight-area mapping from questionnaire sections is an implementation mapping, not a source-provided scoring crosswalk. Area tags (Strength, Manageable gap, Launch constraint, Unresolved) and the finalization checklist are UI aids, not official classifications or approval rules.

The original `mtrs_framework.py` is retained unchanged. Its six need questions, ten readiness dimensions, RF/RI, weights, evidence-confidence calculation, context, gates and pathway logic are exposed in the optional diagnostic module. Thresholds and weights are illustrative, not empirically validated. A UI-layer guard in `assessment.py` distinguishes unknown from failed critical gates, withholds advisory pathway output until 50% numeric response coverage, valid need/RF/RI/overall indices and all six gates assessed, and ignores an election-block flag if no election is reported. This coverage threshold is an added prototype safeguard, not an official MTRS rule. Unknown responses are never plotted as zero. The numerical module does not modify any qualitative decision.

The fictional demo contains deliberately incomplete evidence and a draft decision, not a real country assessment. Finalization is a local checklist and assessor acknowledgment, not institutional certification. No external data, credentials, APIs, or real country assessments are bundled. No authentication or role-based permissions are implemented in the application; Navigation groups are display choices, not an access-control boundary. No database, multi-user collaboration or automatic evidence verification is provided.

## Tests

```bash
python -m unittest discover -s tests -v
python -m py_compile app.py backend.py assessment.py mtrs_framework.py
```

The assessment engine and source syntax were checked in the build environment. Streamlit itself could not be installed there because network access to the package index was unavailable, so browser rendering and live Streamlit interactions require validation after installing dependencies. Recommended smoke test: load demo, edit a questionnaire response, switch views, save and re-import JSON, add and edit a register row, download Excel, and verify that an empty diagnostic does not produce a recommendation.

## v4 — Shared HTML / Streamlit workspace

- `frontend/index.html` is the actual interface loaded by a Streamlit custom component. `preview.html` is a byte-identical copy for opening locally. The standalone preview starts with fictional data; the deployed component starts blank. Use Load example to compare the same state. Streamlit's own toolbar and iframe viewport can vary with deployment.
- The SOE palette is retained, with a full-width navy title band, clear blue active tabs, and a light workspace background. The redesigned questionnaire has a section progress overview, direct section and question navigation, a focused question panel, guidance beside it, and Previous/Next buttons. The policy overview uses prominent decision cards and consistent status colors.
- Python handles diagnostics, import validation, completeness checks and finalization, and Excel generation. These backend actions require the deployed app; local HTML supports qualitative input, navigation, live policy display and JSON backup.
- No permanent storage, authentication, or external data access. Do not expose restricted content publicly. The example is fictional and incomplete by design.
- Browser preview checks: desktop navigation, question jumps, response retention, and mobile overflow. Nine assessment tests and Python compilation passed. Live Streamlit hosting is not tested in this build environment.

## v5 — Home and task-based navigation

- Home is the default page in both the standalone preview and Streamlit. It displays country response, evidence review and area completion separately, a four-stage workflow including the six assessor steps, and the distinct approach and timing outputs. Resume assessment jumps to the first outstanding workflow item (not a readiness score).
- Main navigation: Home, Country Questionnaire, Assessor Review, Assessment Report. Report downloads and import are under Assessment Report → Download & import. Main labels are 17 px, secondary labels 15 px, questionnaire section labels 15 px. All existing workflows, data schema and backend actions are retained.
- Standalone preview starts with fictional data; deployed app starts blank. The Home design and navigation are shared.

## v6 layout and scrolling

The masthead contains only the title and subtitle. New assessment and Load example are in Home; JSON save/import and Excel export are in Assessment Report → Download & import. The host header/toolbar is hidden where Streamlit permits; platform-managed overlays may vary. The iframe reports its content height using ResizeObserver instead of a fixed viewport height. Streamlit owns vertical scrolling. Standalone HTML uses native document scrolling. Update both `app.py` and `frontend/index.html` together.

## v7 — Native scrolling in HTML previews

The v6 iframe test only simulated a host that honors Streamlit height messages. A fixed-height preview iframe does not honor those messages; v6 incorrectly disabled its own scrollbar. v7 never hides native vertical scrolling, and `preview.html` explicitly disables the Streamlit bridge even inside a third-party iframe. The deployed frontend retains automatic height reporting; its native scrollbar is not suppressed. HTML and Streamlit share the same design, with a single build flag to distinguish their hosting modes. Update `frontend/index.html` (or replace the entire package). Preview mode uses fictional data and supports JSON export, while Python backend operations require Streamlit.

## v8 — deployment recovery and bounded scrolling

The reported Community Cloud error is generic; the live logs and repository were unavailable. This release is a defensive repair, not a confirmed root-cause diagnosis. The host validates all required files before registering its component, keeps startup failures visible and logged, and imports the backend only when needed. Excel dependencies load only for Excel exports. The dashboard retains the v7 design and assessment engine. The deployed iframe sends a single bounded 880px frame height and uses native vertical scrolling inside it; the outer host also permits scrolling for smaller windows. This intentionally replaces the v6/v7 continuous auto-resize mechanism.

Upload all ZIP contents to the repository root (including `frontend/index.html` and `.streamlit/config.toml`), with `app.py` as the entry point. From the Community Cloud workspace open the app menu → Reboot. If the generic error remains, open Manage app / Cloud logs and capture the first error or traceback. Do not delete the app solely to troubleshoot this error. Save any current assessment as JSON before rebooting.

Local syntax and backend tests can be run with `python -m py_compile app.py backend.py assessment.py mtrs_framework.py` and `python -m unittest discover -s tests -v`. Live Streamlit is not available in this build environment.


## v9 scroll fix
The host iframe fills the viewport (`100dvh` with `100vh` fallback). The dashboard has a real internal overflow-y scroll region with its own visible scrollbar, independent of the outer iframe scrolling attribute. Navigation resets the internal scroll position. No document-height resize loops or changes to the assessment engine. Replace both app.py and frontend/index.html together.
