"""Streamlit host for the shared HTML front end."""
from pathlib import Path
import json
import streamlit as st
import streamlit.components.v1 as components
from backend import handle
st.set_page_config(page_title='MTRS Readiness | Country Assessment',page_icon='📊',layout='wide',initial_sidebar_state='collapsed')
st.markdown('''<style>
/* Remove the host chrome, not the document scroll container. */
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], #MainMenu, footer, [data-testid="stAppDeployButton"] {display:none!important;}
.block-container,[data-testid="stMainBlockContainer"]{max-width:none!important;width:100%!important;padding:0!important;}
[data-testid="stMain"]{overflow-y:auto!important;overflow-x:hidden!important;min-height:0!important;}
[data-testid="stVerticalBlock"]{gap:0!important;}
[data-testid="stCustomComponentV1"] iframe, iframe[title$=".mtrs_dashboard"], iframe[title="mtrs_dashboard"]{width:100%!important;display:block;border:0!important;}
</style>''',unsafe_allow_html=True)
component=components.declare_component('mtrs_dashboard',path=str(Path(__file__).with_name('frontend')))
for k,v in [('reply',{}),('last_request',None),('approved',None)]:
 if k not in st.session_state: st.session_state[k]=v
msg=component(reply=st.session_state.reply,key='mtrs_full_html',default=None)
if isinstance(msg,dict) and isinstance(msg.get('id'),str) and msg['id']!=st.session_state.last_request:
 st.session_state.last_request=msg['id']
 try:
  if len(json.dumps(msg,ensure_ascii=False).encode())>5_000_000: raise ValueError('Assessment exceeds 5 MB.')
  st.session_state.reply,st.session_state.approved=handle(msg,st.session_state.approved)
 except Exception as exc:
  st.session_state.reply={'id':msg['id'],'action':msg.get('action'),'error':str(exc) if isinstance(exc,ValueError) else 'Request failed; verify assessment and retry.'}
 st.rerun()
