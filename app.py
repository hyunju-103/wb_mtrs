"""Streamlit host: MTRS dashboard v9, with an independent scroll surface."""
from pathlib import Path
import importlib.util
import json
import logging
import sys
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="MTRS Readiness | Country Assessment", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
logger = logging.getLogger("mtrs")

# Check the deployment before hiding the host chrome. Missing uploads now
# produce an actionable message rather than a component-registration crash.
required = ("frontend/index.html", "backend.py", "assessment.py", "mtrs_framework.py", "questionnaire.json")
missing = [name for name in required if not (ROOT / name).is_file()]
if missing:
    logger.error("Incomplete MTRS deployment: %s", missing)
    st.error("Incomplete MTRS deployment. Upload the entire v9 ZIP contents to the repository root, including subfolders.")
    st.code("\n".join(missing), language="text")
    st.stop()

try:
    import assessment as A
    component = components.declare_component("mtrs_dashboard", path=str(ROOT / "frontend"))
except Exception as exc:
    logger.exception("MTRS startup failed")
    st.error("MTRS startup failed. The following diagnostic identifies the failed startup step.")
    st.code(f"{type(exc).__name__}: {exc}", language="text")
    st.stop()

st.markdown('''<style>
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer, [data-testid="stAppDeployButton"] {display:none!important;}
.block-container,[data-testid="stMainBlockContainer"]{max-width:none!important;width:100%!important;padding:0!important;}
[data-testid="stMain"]{overflow-y:auto!important;overflow-x:hidden!important;min-height:0!important;}
[data-testid="stVerticalBlock"]{gap:0!important;}
[data-testid="stCustomComponentV1"] iframe, iframe[title$=".mtrs_dashboard"], iframe[title="mtrs_dashboard"]{width:100%!important;height:100vh!important;height:100dvh!important;display:block;border:0!important;}
</style>''', unsafe_allow_html=True)

for key, value in (("reply", {}), ("last_request", None), ("approved", None)):
    if key not in st.session_state:
        st.session_state[key] = value

try:
    msg = component(reply=st.session_state.reply, key="mtrs_full_html", default=None)
except Exception as exc:
    logger.exception("MTRS component could not render")
    st.error("The dashboard component could not start. Verify that frontend/index.html was uploaded.")
    st.code(f"{type(exc).__name__}: {exc}", language="text")
    st.stop()

if isinstance(msg, dict) and isinstance(msg.get("id"), str) and msg["id"] != st.session_state.last_request:
    st.session_state.last_request = msg["id"]
    try:
        if len(json.dumps(msg, ensure_ascii=False).encode()) > 5_000_000:
            raise ValueError("Assessment exceeds 5 MB.")
        # Do not load Excel dependencies when starting the dashboard.
        from backend import handle
        st.session_state.reply, st.session_state.approved = handle(msg, st.session_state.approved)
    except Exception as exc:
        logger.exception("MTRS request failed: %s", msg.get("action"))
        if isinstance(exc, ModuleNotFoundError):
            detail = f"Missing dependency: {exc.name}. Check requirements.txt and rebuild the app."
        elif isinstance(exc, ValueError):
            detail = str(exc)
        else:
            detail = f"{type(exc).__name__}: request failed. Check Cloud logs for details."
        st.session_state.reply = {"id": msg["id"], "action": msg.get("action"), "error": detail}
    st.rerun()
