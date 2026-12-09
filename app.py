import io
import json
import re
from copy import deepcopy
from html import escape
from datetime import date
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import assessment as A
import mtrs_framework as F

st.set_page_config(page_title='MTRS Readiness | Country Assessment', page_icon='📊', layout='wide', initial_sidebar_state='collapsed')
NAVY='#002244'; BLUE='#0071BC'; MUTED='#4C5A68'; GREEN='#00796B'; AMBER='#8A5D00'; RED='#B12F2F'; GREY='#76828F'
COLORS={'Strength':GREEN,'Manageable gap':AMBER,'Launch constraint':RED,'Unresolved':GREY,'Not assessed':GREY,'Comprehensive MTRS':GREEN,'Phased MTRS':AMBER,'Focused entry point / preparatory work':RED,'Not decided':GREY}
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700&display=swap');
html,body,[data-testid="stAppViewContainer"] {font-family:"Open Sans","Segoe UI",sans-serif;color:#1c2530;}
.block-container {max-width:1280px;padding-top:3.4rem;padding-bottom:3rem;}
[data-testid="stSidebar"] {background:#f5f7fa;border-right:1px solid #e1e6ec;}
h1,h2,h3 {color:#002244;letter-spacing:-.015em;}
[data-testid="stMarkdownContainer"] p {line-height:1.55;}
.st-key-titleband {background:#002244;padding:16px 22px 14px;border-radius:4px;}
.st-key-titleband [data-testid="stHorizontalBlock"] {align-items:center;}
.band-k {font-size:11.5px;color:#7FDBFF;font-weight:700;letter-spacing:.08em;text-transform:uppercase;}
.band-t {font-size:26px;line-height:1.2;color:white;font-weight:700;margin:4px 0;}
.band-meta {font-size:12px;color:#d8e9f4;}
.st-key-titleband [role="radiogroup"] {gap:0!important;justify-content:flex-end;}
.st-key-titleband [role="radiogroup"] label {background:#163b5d!important;color:white!important;border:1px solid #53718b;padding:8px 13px!important;border-radius:2px;}
.st-key-titleband [role="radiogroup"] label p {color:white;font-weight:600;}
.st-key-titleband [role="radiogroup"] label:has(input:checked) {background:#0071bc!important;border-color:#009fda;}
.st-key-titleband [role="radiogroup"] label>div:first-child,.st-key-mainnav [role="radiogroup"] label>div:first-child,.st-key-sectionnav [role="radiogroup"] label>div:first-child,.st-key-questionnav [role="radiogroup"] label>div:first-child {opacity:0!important;position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;}
.st-key-mainnav {border-bottom:1px solid #e1e6ec;}
.st-key-mainnav [role="radiogroup"] {gap:0!important;}
.st-key-mainnav [role="radiogroup"] label {padding:10px 13px 9px!important;margin:0!important;border-bottom:3px solid transparent;border-radius:0!important;}
.st-key-mainnav [role="radiogroup"] label p {font-size:13.5px;color:#4c5a68;font-weight:600;}
.st-key-mainnav [role="radiogroup"] label:has(input:checked) {border-color:#009fda;}
.st-key-mainnav [role="radiogroup"] label:has(input:checked) p {color:#002244;}
.st-key-sectionnav button[kind=primary],.st-key-questionnav button[kind=primary]{background:#002244;border-color:#002244;color:white;}
.st-key-sectionnav button {min-height:54px;font-size:12px;}
.st-key-questionnav button {font-size:12px;}
.st-key-sectionnav {background:#f5f7fa;padding:12px;border:1px solid #e1e6ec;border-radius:4px;}
.st-key-sectionnav [role="radiogroup"],.st-key-questionnav [role="radiogroup"] {gap:5px!important;}
.st-key-sectionnav [role="radiogroup"] label,.st-key-questionnav [role="radiogroup"] label {border:1px solid #d5dfe8;background:white;padding:6px 9px!important;border-radius:3px;margin:0!important;}
.st-key-sectionnav [role="radiogroup"] label p,.st-key-questionnav [role="radiogroup"] label p {font-size:12px;font-weight:600;}
.st-key-sectionnav [role="radiogroup"] label:has(input:checked),.st-key-questionnav [role="radiogroup"] label:has(input:checked) {background:#002244;border-color:#002244;}
.st-key-sectionnav [role="radiogroup"] label:has(input:checked) p,.st-key-questionnav [role="radiogroup"] label:has(input:checked) p {color:white;}
[role="radiogroup"] label:focus-within {outline:2px solid #009fda;outline-offset:2px;}
[data-testid="stMetric"] {background:#f0f7fb;border:0;border-radius:4px;padding:15px;min-height:100px;}
[data-testid="stMetricValue"] {color:#002244;font-weight:700;font-size:30px;}
[data-testid="stMetricLabel"] {color:#4c5a68;font-weight:600;}
.section-kicker {font-size:11.5px;font-weight:700;letter-spacing:.08em;color:#0071bc;text-transform:uppercase;margin-bottom:3px;}
.hero {margin:5px 0 15px;}
.hero h2 {font-size:22px;margin:0 0 5px;}
.hero p {color:#4c5a68;margin:0;line-height:1.55;font-size:14px;max-width:none;}
.decision-card {border:0;border-radius:4px;padding:18px;min-height:150px;background:var(--wash);}
.decision-card .k {font-size:12px;color:#4c5a68;font-weight:700;}
.decision-card .v {font-weight:700;color:#002244;font-size:25px;line-height:1.2;margin:9px 0;}
.decision-card .d {font-size:13px;color:#4c5a68;line-height:1.5;}
.area-row {border-bottom:1px solid #e1e6ec;padding:12px 0;display:flex;justify-content:space-between;gap:12px;align-items:center;}
.area-row span:first-child {font-weight:600;color:#002244;font-size:13px;}
.area-row span:last-child {font-size:12px;font-weight:700;white-space:nowrap;}
.question-head {border-left:3px solid #009fda;padding:5px 0 5px 13px;margin:4px 0 8px;}
.question-head h3 {font-size:18px;line-height:1.45;margin:4px 0;color:#002244;}
[data-testid="stExpander"], [data-testid="stVerticalBlockBorderWrapper"] {border-color:#e1e6ec;border-radius:4px;}
[data-testid="stButton"] button,[data-testid="stDownloadButton"] button {border-radius:3px;font-weight:600;}
@media(max-width:640px){.block-container{padding-left:1rem;padding-right:1rem}.decision-card{min-height:0}.area-row{flex-wrap:wrap}.band-t{font-size:21px}}
</style>''',unsafe_allow_html=True)

if 'assessment' not in st.session_state: st.session_state.assessment=A.empty()
if 'generation' not in st.session_state: st.session_state.generation=0
D=st.session_state.assessment
P=D['profile']; DEC=D['decision']; DIAG=D['diagnostic']

# Navigation keys persist independently of Streamlit widget cleanup.
POLICY_PAGES=['Overview','Priority actions','Evidence & rationale']
ANALYST_PAGES=['1 · Profile','2 · Questionnaire','3 · Evidence review','4 · Consolidate','5 · Decision & actions','6 · Diagnostic scores','7 · Export']
SHORT=['Context','Ownership','Tax reforms','Absorption','Planning','Strategies','Timing','Management','Data & analysis','Legal','Stakeholders','M&E']

def nav(name, options, label, fmt=None):
 state='nav_'+name; widget='navwidget_'+name
 if st.session_state.get(state) not in options: st.session_state[state]=options[0]
 if st.session_state.get(widget) not in options: st.session_state[widget]=st.session_state[state]
 def changed(): st.session_state[state]=st.session_state[widget]
 return st.radio(label,options,format_func=fmt or str,horizontal=True,label_visibility='collapsed',key=widget,on_change=changed)

def jump(name,value):
 st.session_state['nav_'+name]=value
 st.session_state['navwidget_'+name]=value

def step_question(group,section_id,question_id):
 jump('section_'+group,section_id)
 jump('question_'+group,question_id)

def choose_section(group, section_id):
 # The section radio callback runs before the next script render.
 jump('section_'+group,section_id)
 jump('question_'+group,A.SECTIONS[section_id-1]['questions'][0]['id'])

def replace(data):
 st.session_state.assessment=data
 st.session_state.generation+=1
 for k in list(st.session_state):
  if k.startswith(('field_','table_','navwidget_','nav_')): del st.session_state[k]
 st.rerun()

def field(record, key, label, options=None, kind='text', prefix='', default='', **kwargs):
 widget=f"field_{st.session_state.generation}_{prefix}_{key}"
 val=record.get(key,default)
 if options is not None and val not in options: val=options[0]
 if widget not in st.session_state: st.session_state[widget]=val
 def change():
  v=st.session_state[widget]
  if record.get(key,default)!=v:
   record[key]=v
   if prefix!='diag' and not prefix.startswith('diag_'): A.invalidate(D)
 if options is not None and kind=='radio': return st.radio(label,options,key=widget,on_change=change,horizontal=True,**kwargs)
 if options is not None: return st.selectbox(label,options,key=widget,on_change=change,**kwargs)
 if kind=='area': return st.text_area(label,key=widget,on_change=change,**kwargs)
 if kind=='toggle': return st.toggle(label,key=widget,on_change=change,**kwargs)
 if kind=='number': return st.number_input(label,key=widget,on_change=change,**kwargs)
 return st.text_input(label,key=widget,on_change=change,**kwargs)

def hero(k,title,desc):
 st.markdown(f'<div class="hero"><div class="section-kicker">{escape(k)}</div><h2>{escape(title)}</h2><p>{escape(desc)}</p></div>',unsafe_allow_html=True)

def card(label,value,description,accent=NAVY):
 st.markdown(f'<div class="decision-card" style="--accent:{accent};--wash:{ {AMBER:"#fdf5e6",GREEN:"#e5f5f3",RED:"#fbe9e9"}.get(accent,"#eaf6fc")}"><div class="k">{escape(label)}</div><div class="v">{escape(value)}</div><div class="d">{escape(description)}</div></div>',unsafe_allow_html=True)

def area_row(name,status):
 st.markdown(f'<div class="area-row"><span>{escape(name)}</span><span style="color:{COLORS.get(status,GREY)}">● {escape(status)}</span></div>',unsafe_allow_html=True)

def display_text(value):
 st.write(value or 'Not recorded.')

def table_editor(name,title,description):
 st.markdown('#### '+title); st.caption(description+' Select Save table to commit changes before moving on.')
 cols=A.REGISTERS[name]; rows=D['registers'][name]
 df=pd.DataFrame(rows,columns=cols).fillna('').astype(str)
 version_key=f'table_version_{name}'
 if version_key not in st.session_state: st.session_state[version_key]=0
 version=st.session_state[version_key]
 config={}
 if name=='capacity':
  config={'Rating':st.column_config.SelectboxColumn('Rating',options=['Adequate','Limited','Unknown']),'Source of capacity':st.column_config.SelectboxColumn('Source of capacity',options=['Within government','Mainly external','Both','Unknown'])}
 if name=='actions':
  config={'Sequence':st.column_config.SelectboxColumn('Sequence',options=['Before launch','During implementation','Before reassessment']),'Status':st.column_config.SelectboxColumn('Status',options=['Planned','In progress','Completed','Blocked'])}
 with st.form(f'table_{st.session_state.generation}_{name}_{version}'):
  edited=st.data_editor(df,num_rows='fixed' if name=='capacity' else 'dynamic',hide_index=True,use_container_width=True,column_config=config,disabled=['Capacity area'] if name=='capacity' else [],key=f'table_{name}_{version}_editor')
  save=st.form_submit_button('Save table',type='primary')
 if save:
  D['registers'][name]=edited.fillna('').astype(str).to_dict('records'); A.invalidate(D); st.session_state[version_key]+=1; st.rerun()

def file_name(): return re.sub(r'[^A-Za-z0-9_-]+','_',P.get('country') or 'country').strip('_') or 'country'

def safe_cell(x):
 return "'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x

def exports():
 r=[]
 for s in A.SECTIONS:
  for q in s['questions']:
   i=q['id']; c=D['client'].get(i,{}); a=D['review'].get(i,{})
   r.append({'Section':s['name'],'Question ID':i,'Question':q['text'],'Client status':c.get('status',A.CLIENT[0]),'Client explanation':c.get('explanation',''),'Responsible institution':c.get('institution',''),'Evidence reference':c.get('reference',''),'Underlying condition':a.get('condition',''),'Confirmed response':a.get('status',A.REVIEW[0]),'Rationale and gaps':a.get('rationale',''),'Follow-up action':a.get('followup','')})
 areas=[{'Decision area':n,**D['areas'].get(k,{})} for k,n,_ in A.AREAS]
 dx=A.diagnostic(D); diagrows=[]
 for module,qs in [('Need',F.NEED_QUESTIONS)]+[(d['name'],d['questions']) for d in F.DIMENSIONS]:
  for q,text,core in qs:
   diagrows.append({'Module':module,'Question ID':q,'Question':text,'Core':core,'Response':DIAG['responses'].get(q,''),'Evidence':DIAG['evidence'].get(q,''),'Note':DIAG['notes'].get(q,'')})
 sheets={'Decision':pd.DataFrame([{'Country':P.get('country'),'Assessor':P.get('assessor'),'Institution':P.get('institution'),'Date':P.get('date'),'Demo':P.get('demo'),'Status':A.decision_status(D),**DEC}]),'Working table':pd.DataFrame(r),'Decision areas':pd.DataFrame(areas),'Action plan':pd.DataFrame(D['registers']['actions'],columns=A.REGISTERS['actions']),'Reform register':pd.DataFrame(D['registers']['reforms'],columns=A.REGISTERS['reforms']),'Strategy register':pd.DataFrame(D['registers']['strategies'],columns=A.REGISTERS['strategies']),'Capacity inventory':pd.DataFrame(D['registers']['capacity'],columns=A.REGISTERS['capacity']),'Quality checks':pd.DataFrame({'Open issue':A.issues(D)}),'Diagnostic only':pd.DataFrame(diagrows),'Diagnostic scores':pd.DataFrame([{'Dimension':d['name'],'Stage':d['stage'],'Weight':DIAG['weights'][d['id']],**dx['dimensions'][d['id']]} for d in F.DIMENSIONS]),'Diagnostic context':pd.DataFrame([{'Factor':t,'Response':DIAG['context'].get(k,'Unknown')} for k,t in F.CONTEXT_QUESTIONS]),'Diagnostic summary':pd.DataFrame([{'Need':dx['need']['score'],'RF':dx['rf'],'RI':dx['ri'],'Overall':dx['overall'],'Coverage':dx['confidence']['coverage'],'Evidence':dx['confidence']['evidence'],'Confidence':dx['confidence']['level'],'Quick':DIAG['quick'],'Use evidence':DIAG['use_evidence'],'Advisory pathway':(dx['recommendation'] or {}).get('key','Withheld')}])}
 out=io.BytesIO()
 from openpyxl.styles import Font, PatternFill, Alignment
 from openpyxl.utils import get_column_letter
 with pd.ExcelWriter(out,engine='openpyxl') as writer:
  for name,df in sheets.items():
   df=df.apply(lambda c:c.map(safe_cell)); df.to_excel(writer,sheet_name=name,index=False); ws=writer.sheets[name]; ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
   for c in ws[1]: c.fill=PatternFill('solid',fgColor='002244'); c.font=Font(color='FFFFFF',bold=True); c.alignment=Alignment(wrap_text=True)
   for j,col in enumerate(df.columns,1): ws.column_dimensions[get_column_letter(j)].width=min(65,max(16,len(str(col))+3, min(65,max([len(str(v)) for v in df[col]]+[0]))))
   for row in ws.iter_rows(min_row=2):
    for cell in row: cell.alignment=Alignment(vertical='top',wrap_text=True)
 return out.getvalue()

with st.sidebar:
 st.markdown('### MTRS Readiness'); st.caption('COUNTRY ASSESSMENT TOOL'); st.divider()
 st.markdown('**Assessment workspace**'); st.write(P.get('country') or 'New country assessment')
 if P.get('demo'): st.warning('Fictional demonstration data')
 cc=A.counts(D); st.progress(cc['reviewed']/36,text=f"Review progress · {cc['reviewed']}/36")
 st.caption('Progress is not a readiness score.')
 st.divider(); st.markdown('**Save / resume**')
 st.download_button('Save assessment (.json)',json.dumps(D,ensure_ascii=False,indent=2),file_name=f'MTRS_{file_name()}.json',mime='application/json',use_container_width=True)
 up=st.file_uploader('Import assessment',type=['json'],help='Supports this tool and the previous numeric prototype.')
 if st.button('Load assessment',disabled=up is None,use_container_width=True):
  try:
   if up.size>5_000_000: raise ValueError('File exceeds 5 MB.')
   replace(A.normalize(json.loads(up.getvalue())))
  except (ValueError,TypeError,UnicodeError) as e: st.error(str(e))
 with st.expander('Demo / reset'):
  st.caption('These replace the current workspace. Save your JSON first.')
  confirm=st.checkbox('I have saved any work I need',key='reset_confirm')
  if st.button('Load fictional example',disabled=not confirm,use_container_width=True): replace(A.demo())
  if st.button('Start blank assessment',disabled=not confirm,use_container_width=True): replace(A.empty())
 st.divider(); st.caption('Session-based workspace. No database. Use only approved hosting and authorized data.')

with st.container(key='titleband'):
 l,r=st.columns([2.15,1])
 with l:
  st.markdown(f'<div class="band-k">Medium-Term Revenue Strategy</div><div class="band-t">MTRS Readiness Dashboard</div><div class="band-meta">{escape(P.get("country") or "New country assessment")} · {escape(A.decision_status(D))}</div>',unsafe_allow_html=True)
 with r: view=nav('view',['Policy View','Analyst View'],'Workspace')

if view=='Policy View':
 with st.container(key='mainnav'): tab=nav('policy_page',POLICY_PAGES,'Policy navigation')
 c=A.counts(D)
 if tab=='Overview':
  hero('MTRS READINESS & TIMING','How and when should the country start?','An executive summary of the assessor’s evidence-based judgment. Approach and timing are independent decisions, not the output of a score.')
  st.caption(f"{P.get('country') or 'Country not specified'}  ·  {P.get('date') or 'Date not set'}  ·  {A.decision_status(D)}")
  if P.get('demo'): st.warning('Illustrative fictional country — not a real country assessment.')
  a,b=st.columns(2)
  with a: card('Recommended approach',DEC.get('approach',A.APPROACH[0]),A.APPROACH_DESC.get(DEC.get('approach'),'Complete the evidence review and record professional judgment.'),COLORS.get(DEC.get('approach'),GREY))
  with b: card('Recommended timing',DEC.get('timing',A.TIMING[0]),A.TIMING_DESC.get(DEC.get('timing'),'Timing depends on country-specific constraints and the launch conditions.'),{A.TIMING[1]:GREEN,A.TIMING[2]:AMBER,A.TIMING[3]:RED}.get(DEC.get('timing'),BLUE))
  st.write(''); ms=st.columns(4)
  for col,label,val in zip(ms,['Country responses','Assessor reviewed','Evidence gaps flagged','Decision areas assessed'],[f"{c['submitted']}/36",f"{c['reviewed']}/36",str(c['unresolved']),f"{c['areas']}/8"]): col.metric(label,val)
  l,r=st.columns([1.2,1])
  with l:
   st.subheader('Eight decision areas'); st.caption('Assessor classifications — not computed from response counts.')
   for k,n,_ in A.AREAS: area_row(n,D['areas'].get(k,{}).get('status',A.AREA_STATUS[0]))
  with r:
   st.subheader('Decision rationale'); display_text(DEC.get('rationale')); st.markdown('**Scope and entry point**'); display_text(DEC.get('scope')); st.markdown('**Launch conditions**'); display_text(DEC.get('conditions'))
   st.markdown('**Key constraints**')
   constraints=[(n,D['areas'].get(k,{})) for k,n,_ in A.AREAS if D['areas'].get(k,{}).get('status') in ['Launch constraint','Manageable gap']]
   if not constraints: st.caption('No constraints recorded yet; this does not mean no constraints exist.')
   for n,x in constraints: st.markdown('**'+n+'**'); display_text(x.get('gaps'))
  st.subheader('Priority actions'); st.caption('Actions before launch and during implementation')
  if D['registers']['actions']: st.dataframe(pd.DataFrame(D['registers']['actions'],columns=A.REGISTERS['actions']),hide_index=True,use_container_width=True)
  else: st.caption('No actions recorded yet.')
  st.button('Open assessment workspace →',on_click=jump,args=('view','Analyst View'),type='primary')
 elif tab=='Priority actions':
  hero('REFORM PRIORITIES & SEQUENCING','What needs to happen next?','Separate actions needed before launch, during implementation and before reassessment. Each action should have a responsible institution and milestone.')
  for phase in ['Before launch','During implementation','Before reassessment']:
   st.subheader(phase); rows=[x for x in D['registers']['actions'] if x.get('Sequence')==phase]
   if rows: st.dataframe(pd.DataFrame(rows).drop(columns=['Sequence'],errors='ignore'),hide_index=True,use_container_width=True)
   else: st.caption('No actions recorded for this phase.')
  other=[x for x in D['registers']['actions'] if x.get('Sequence') not in ['Before launch','During implementation','Before reassessment']]
  if other: st.subheader('Sequence not assigned'); st.dataframe(pd.DataFrame(other),hide_index=True,use_container_width=True)
  st.subheader('Indicative milestones'); display_text(DEC.get('milestones'))
 else:
  hero('EVIDENCE & POLICY RATIONALE','Why this recommendation?','Review the consolidated evidence, open questions, and the quality checks supporting the decision.')
  st.subheader('Evidence review coverage by decision area')
  st.caption('Question counts measure review progress, not substantive readiness.')
  coverage=[]
  for k,n,sections in A.AREAS:
   ids=A.area_ids(sections); statuses=[D['review'].get(q,{}).get('status',A.REVIEW[0]) for q in ids]
   coverage.append((n,sum(x in A.REVIEW[1:4] for x in statuses),statuses.count(A.REVIEW[-1]),statuses.count(A.REVIEW[0])))
  fig=go.Figure()
  for j,label,color in [(1,'Confirmed (Yes / Partial / No)',BLUE),(2,'Insufficient information','#D5A04B'),(3,'Unreviewed','#DCE4EC')]:
   fig.add_bar(name=label,y=[x[0] for x in coverage],x=[x[j] for x in coverage],orientation='h',marker_color=color,hovertemplate='%{y}: %{x} questions<extra>'+label+'</extra>')
  fig.update_layout(barmode='stack',height=390,margin=dict(l=5,r=10,t=8,b=5),xaxis=dict(title='Number of questions',dtick=1),yaxis=dict(autorange='reversed'),legend=dict(orientation='h',y=-.25),paper_bgcolor='white',plot_bgcolor='white')
  st.plotly_chart(fig,use_container_width=True)
  for k,n,_ in A.AREAS:
   x=D['areas'].get(k,{})
   with st.expander(n):
    for key,label in [('strengths','Strengths'),('gaps','Gaps / constraints'),('foundation','Existing foundation'),('implications','Implications / priority actions'),('phase','Before launch or during implementation'),('support','Support needed')]: st.markdown('**'+label+'**'); display_text(x.get(key))
  st.subheader('Unresolved evidence'); display_text(DEC.get('unresolved'))
  for q in A.QUESTIONS:
   x=D['review'].get(q,{})
   if x.get('status')==A.REVIEW[-1]: st.markdown(f'**{q}** — {A.QUESTIONS[q]}'); display_text(x.get('followup'))
  st.subheader('Final quality check')
  for x in A.issues(D): st.write('• '+x)
  if not A.issues(D): st.success('All required fields completed. Professional review remains essential.')
else:
 with st.container(key='mainnav'): page=nav('analyst_page',ANALYST_PAGES,'Analyst navigation')
 if page.startswith('1'):
  hero('Analyst view / setup','Country profile','Identify the assessment team, respondent and assessment date. Begin with a blank assessment or load a fictional example from the sidebar.')
  x,y=st.columns(2)
  with x: field(P,'country','Country',prefix='profile'); field(P,'institution','Respondent institution',prefix='profile')
  with y: field(P,'assessor','Assessor / team',prefix='profile'); field(P,'date','Assessment date (YYYY-MM-DD)',prefix='profile')
  st.subheader('Assessment workflow')
  st.markdown('**Government respondent → Specialist assessor → Consolidated findings → Approach + timing → Action plan**')
  st.write('The official questionnaire is descriptive and evidence-seeking. The specialist reviews and confirms the evidence, consolidates eight decision areas, then records an approach and timing. The optional numeric diagnostic preserves the earlier prototype for analytical exploration only.')
  st.caption('Source: supplied questionnaire (2026-10-22), assessment slide deck and numeric prototype. The English interface preserves source terminology.')
  st.button('Start questionnaire →',type='primary',on_click=jump,args=('analyst_page',ANALYST_PAGES[1]))
 elif page.startswith('2') or page.startswith('3'):
  review=page.startswith('3'); group='review' if review else 'client'
  hero('Analyst view / '+('steps 1–2' if review else 'country questionnaire'),'Evidence review and working table' if review else 'Government questionnaire','Confirm the underlying condition against evidence. Insufficient information is not No or Partial.' if review else 'Provide concise factual information, the responsible institution and supporting evidence. For descriptive questions, use Descriptive response.')
  def completed(qid):
   item=D[group].get(qid,{})
   return item.get('status',A.REVIEW[0] if review else A.CLIENT[0])!=(A.REVIEW[0] if review else A.CLIENT[0]) or (not review and bool(item.get('explanation','').strip()))
  c=A.counts(D); done=c['reviewed'] if review else c['submitted']
  st.progress(done/36,text=f"{done} of 36 questions {'reviewed' if review else 'answered'} · {done/36:.0%} complete")
  section_id=st.session_state.get('nav_section_'+group,1)
  with st.container(key='sectionnav'):
   st.caption('ASSESSMENT SECTIONS · 12 topics · Select any section to jump directly')
   for offset in (0,6):
    tabs=st.columns(6,gap='small')
    for j,col in enumerate(tabs):
     si=offset+j+1; qs=A.SECTIONS[si-1]['questions']; n=sum(completed(q['id']) for q in qs)
     col.button(f"{si:02d} {SHORT[si-1]} · {n}/{len(qs)}",key=f'section_btn_{group}_{si}',type='primary' if si==section_id else 'secondary',on_click=choose_section,args=(group,si),use_container_width=True)
  section=A.SECTIONS[section_id-1]; ids=[q['id'] for q in section['questions']]
  st.markdown(f"### {section_id:02d} · {section['name']}")
  i=st.session_state.get('nav_question_'+group,ids[0]); i=i if i in ids else ids[0]
  with st.container(key='questionnav'):
   cols=st.columns([1]*len(ids)+[max(1,6-len(ids))],gap='small')
   for qi,col in zip(ids,cols): col.button(qi+(' ✓' if completed(qi) else ''),key=f'qbtn_{group}_{qi}',type='primary' if qi==i else 'secondary',on_click=step_question,args=(group,section_id,qi),use_container_width=True)
  item=D[group].setdefault(i,{})
  ordered=[(sec['id'],q['id']) for sec in A.SECTIONS for q in sec['questions']]
  pos=ordered.index((section_id,i))
  main,guide=st.columns([2,1],gap='medium')
  with main:
   with st.container(border=True):
    st.markdown(f'<div class="question-head"><div class="section-kicker">{i} · QUESTION {pos+1} OF 36</div><h3>{escape(A.QUESTIONS[i])}</h3></div>',unsafe_allow_html=True)
    if review:
     client=D['client'].get(i,{})
     st.caption('Country response: '+client.get('status',A.CLIENT[0])); display_text(client.get('explanation'))
     st.caption('Institution: '+(client.get('institution') or 'Not recorded')+' | Evidence: '+(client.get('reference') or 'Not recorded'))
     if i in ['Q3.1','Q6.1','Q8.1']:
      reg={'Q3.1':'reforms','Q6.1':'strategies','Q8.1':'capacity'}[i]; st.dataframe(pd.DataFrame(D['registers'][reg],columns=A.REGISTERS[reg]),hide_index=True,use_container_width=True)
     field(item,'condition','Underlying condition being evaluated',prefix=group+i,help='Especially important for descriptive or negatively framed questions.')
     field(item,'status','Confirmed response',A.REVIEW,prefix=group+i,kind='radio')
     field(item,'rationale','Rationale and gaps',kind='area',prefix=group+i,height=90)
     field(item,'followup','Follow-up action / evidence request',kind='area',prefix=group+i,height=75)
    else:
     field(item,'status','Country response',A.CLIENT,prefix=group+i,kind='radio')
     field(item,'explanation','Explanation / factual information',kind='area',prefix=group+i,height=100)
     x,y=st.columns(2)
     with x: field(item,'institution','Responsible institution',prefix=group+i)
     with y: field(item,'reference','Evidence reference / link',prefix=group+i)
     if i=='Q3.1': table_editor('reforms','Major reform history','Distinguish adoption, implementation, sustainability and results.')
     if i=='Q6.1': table_editor('strategies','Existing reform initiatives','Capture ownership, scope and actual implementation.')
     if i=='Q8.1': table_editor('capacity','Capacity inventory','Use adequate / limited / unknown and record whether capacity is internal or external.')
   st.caption('Answers are retained in this session when navigating. Save register tables explicitly; download JSON to resume in a later session.')
   prev,space,nxt=st.columns([1,2,1])
   if pos>0: prev.button('← Previous',on_click=step_question,args=(group,*ordered[pos-1]),use_container_width=True)
   else: prev.button('← Profile' if not review else '← Questionnaire',on_click=jump,args=('analyst_page',ANALYST_PAGES[0 if not review else 1]),use_container_width=True)
   space.caption(f"Section {section_id} of 12 · Question {pos+1} of 36")
   if pos<len(ordered)-1: nxt.button('Next question →',on_click=step_question,args=(group,*ordered[pos+1]),type='primary',use_container_width=True)
   else: nxt.button('Continue to '+('findings' if review else 'review')+' →',on_click=jump,args=('analyst_page',ANALYST_PAGES[3 if review else 2]),type='primary',use_container_width=True)
  with guide:
   with st.container(border=True):
    st.markdown('#### How to answer')
    st.write('Confirm the substance of the condition against evidence.' if review else 'Use concise factual responses and evidence where available.')
    for tip in (['Confirm documentary evidence and actual implementation.','Explain the rationale for the category.','Record follow-up where information is insufficient.'] if review else ['For open-ended questions, select Descriptive response.','Identify the responsible institution.','Provide supporting document references.','Not available is distinct from No.']): st.caption('• '+tip)
   with st.container(border=True):
    st.markdown('#### In this section')
    for qi in ids: st.write(f"**{qi}** — "+('Current' if qi==i else 'Completed' if completed(qi) else 'Open'))
    st.caption('Progress indicates responses entered, not readiness.')
  if review:
   with st.expander('Full working table'):
    st.dataframe(pd.DataFrame([{'Question':q,'Client response':D['client'].get(q,{}).get('status',A.CLIENT[0]),'Client evidence':D['client'].get(q,{}).get('reference',''),'Confirmed response':D['review'].get(q,{}).get('status',A.REVIEW[0]),'Rationale':D['review'].get(q,{}).get('rationale',''),'Follow-up':D['review'].get(q,{}).get('followup','')} for q in A.QUESTIONS]),hide_index=True,use_container_width=True)
 elif page.startswith('4'):
  hero('Analyst view / step 3','Consolidate eight decision areas','Weigh the significance of each finding. A missing political mandate can matter more than multiple technical gaps. Do not count Yes, Partial and No to assign readiness.')
  with st.container(key='sectionnav'):
   area_key=nav('area',[a[0] for a in A.AREAS],'Decision area',lambda k:dict(zip([a[0] for a in A.AREAS],['Context','Ownership','Experience','Strategies','Capacity','Data','Legal','Stakeholders']))[k])
  k,n,sections=next(a for a in A.AREAS if a[0]==area_key); x=D['areas'].setdefault(k,{})
  st.subheader(n)
  ids=A.area_ids(sections); st.caption('Related questionnaire references: '+', '.join(ids))
  with st.expander('Review related evidence',expanded=True):
   st.dataframe(pd.DataFrame([{'Question':q,'Confirmed response':D['review'].get(q,{}).get('status',A.REVIEW[0]),'Rationale':D['review'].get(q,{}).get('rationale',''),'Follow-up':D['review'].get(q,{}).get('followup','')} for q in ids]),hide_index=True,use_container_width=True)
  field(x,'status','Assessor classification (manual)',A.AREA_STATUS,prefix='area_'+k)
  l,r=st.columns(2)
  with l:
   field(x,'strengths','Main strengths',kind='area',prefix='area_'+k,height=100); field(x,'foundation','Existing processes / foundations',kind='area',prefix='area_'+k,height=100); field(x,'phase','Address before launch or during implementation?',kind='area',prefix='area_'+k,height=100)
  with r:
   field(x,'gaps','Key gaps / constraints',kind='area',prefix='area_'+k,height=100); field(x,'implications','Implications and priority actions',kind='area',prefix='area_'+k,height=100); field(x,'support','External support / capacity development',kind='area',prefix='area_'+k,height=100)
  area_pos=[a[0] for a in A.AREAS].index(k)
  prev,nxt=st.columns(2)
  if area_pos>0: prev.button('← Previous area',on_click=jump,args=('area',A.AREAS[area_pos-1][0]))
  if area_pos<7: nxt.button('Next area →',type='primary',on_click=jump,args=('area',A.AREAS[area_pos+1][0]))
  else: nxt.button('Continue to decision →',type='primary',on_click=jump,args=('analyst_page',ANALYST_PAGES[4]))
 elif page.startswith('5'):
  hero('Analyst view / steps 4–6','Approach, timing and final decision','Record the assessor’s professional judgment. The two recommendations can differ, and critical constraints can outweigh favorable findings.')
  l,r=st.columns(2)
  with l:
   field(DEC,'approach','Step 4 · Recommended approach',A.APPROACH,prefix='decision'); st.caption(A.APPROACH_DESC.get(DEC.get('approach'),'Select after reviewing ownership, capacity and foundations.'))
  with r:
   field(DEC,'timing','Step 5 · Recommended timing',A.TIMING,prefix='decision'); st.caption(A.TIMING_DESC.get(DEC.get('timing'),'Assess acute conditions, budget cycles and ongoing reform programs.'))
  for key,label in [('rationale','Rationale and key evidence'),('scope','Scope and entry point'),('conditions','Priority actions and enabling conditions'),('milestones','Next steps and indicative milestones'),('unresolved','Unresolved evidence gaps (state none if justified)')]: field(DEC,key,label,kind='area',prefix='decision',height=95)
  table_editor('actions','Action roadmap','Assign responsible institutions, sequencing and milestones.')
  st.subheader('Final quality check'); issues=A.issues(D)
  if issues:
   for issue in issues: st.write('• '+issue)
  else: st.success('Required review and decision fields are complete.')
  st.caption('Finalization requires explicit assessor confirmation. Editing qualitative inputs reopens the decision.')
  if st.button('Finalize assessment',type='primary',disabled=bool(issues) or DEC.get('approved',False)): DEC['approved']=True; st.rerun()
  if DEC.get('approved') and st.button('Reopen assessment'): DEC['approved']=False; st.rerun()
  st.write(A.decision_status(D))
 elif page.startswith('6'):
  hero('Analyst view / optional diagnostic','Numeric diagnostic — separate from policy decision','The original prototype’s maturity scores, need, formulation readiness, implementation readiness, weights and gates. Illustrative, not validated country thresholds; never automatically changes the policy recommendation.')
  sub=st.radio('Diagnostic navigation',['Results','Need','Readiness dimensions','Context & timing','Settings'],horizontal=True,key='diag_page')
  dx=A.diagnostic(D)
  if sub=='Settings':
   field(DIAG,'quick','Quick version (core questions only)',kind='toggle',prefix='diag',default=False); field(DIAG,'use_evidence','Record evidence strength',kind='toggle',prefix='diag',default=True)
   st.caption('Original weights are normalized over scored dimensions. Zero weight excludes a dimension from weighted indices.')
   for d in F.DIMENSIONS: field(DIAG['weights'],d['id'],d['name'],kind='number',prefix='diag_weights',default=d['weight'],min_value=0,max_value=50,step=1)
   st.write(f"Total weight: {sum(DIAG['weights'].values())}")
  elif sub in ['Need','Readiness dimensions']:
   if sub=='Need': qs=F.NEED_QUESTIONS; labels=F.NEED_LABELS; module='Need'; st.caption('Need is distinct from readiness.')
   else:
    dim=st.selectbox('Dimension',F.DIMENSIONS,format_func=lambda d:d['name'],key='diag_dim'); qs=dim['questions']; labels=F.READINESS_LABELS; module=dim['id']; st.caption(dim['help'])
   for q,text,core in F.shown_questions(qs,DIAG['quick']):
    st.markdown('**'+text+'**'); x,y=st.columns(2)
    with x: field(DIAG['responses'],q,'Maturity response',labels,prefix='diag_q')
    with y:
     if DIAG['use_evidence']: field(DIAG['evidence'],q,'Evidence strength',F.EVIDENCE_LABELS,prefix='diag_e')
    field(DIAG['notes'],q,'Evidence / note',prefix='diag_note')
   if module=='TRK':
    field(DIAG,'track','Track record',F.TRACK_OPTIONS,prefix='diag'); field(DIAG,'landscape','Reform landscape',F.LANDSCAPE_OPTIONS,prefix='diag')
  elif sub=='Context & timing':
   st.caption('Context changes advisory pathway and timing, not scores.')
   for q,t in F.CONTEXT_QUESTIONS:
    if q=='ctx_election_block' and DIAG['context'].get('ctx_election')!='Yes': continue
    field(DIAG['context'],q,t,F.CONTEXT_OPTIONS,prefix='diag_context')
  else:
   fmt=lambda x:'—' if x is None else f'{x:.0f}'
   ms=st.columns(5)
   for c,l,v in zip(ms,['Need','Formulation (RF)','Implementation (RI)','Overall readiness','Evidence confidence'],[fmt(dx['need']['score']),fmt(dx['rf']),fmt(dx['ri']),fmt(dx['overall']),dx['confidence']['level']]): c.metric(l,v)
   st.progress(dx['confidence']['coverage'],text=f"Numeric response coverage: {dx['confidence']['coverage']:.0%}")
   rows=[{'Dimension':d['name'],'Stage':d['stage'],'Score':dx['dimensions'][d['id']]['score'],'Coverage':f"{dx['dimensions'][d['id']]['answered']}/{dx['dimensions'][d['id']]['shown']}"} for d in F.DIMENSIONS]
   available=[x for x in rows if x['Score'] is not None]
   if available:
    fig=go.Figure(go.Bar(x=[x['Score'] for x in available],y=[x['Dimension'] for x in available],orientation='h',marker_color=[{'green':GREEN,'amber':AMBER,'red':RED}[F.traffic_light(x['Score'])] for x in available],text=[f"{x['Score']:.0f}" for x in available],textposition='auto'))
    fig.update_layout(height=max(300,44*len(available)),margin=dict(l=5,r=20,t=15,b=30),xaxis=dict(range=[0,100],title='Illustrative maturity index'),yaxis=dict(autorange='reversed'),plot_bgcolor='white',paper_bgcolor='white'); fig.add_vline(x=F.AMBER,line_dash='dot',line_color=GREY); fig.add_vline(x=F.GREEN,line_dash='dot',line_color=GREY); st.plotly_chart(fig,use_container_width=True)
   else: st.info('No numeric responses yet. Unanswered dimensions are not plotted as zero.')
   st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
   if len(available)==len(F.DIMENSIONS):
    names=[d['id'] for d in F.DIMENSIONS]; values=[dx['dimensions'][n]['score'] for n in names]
    radar=go.Figure(go.Scatterpolar(r=values+values[:1],theta=names+names[:1],fill='toself',line_color=BLUE,fillcolor='rgba(0,159,218,.15)'))
    radar.update_layout(height=390,margin=dict(l=30,r=30,t=20,b=20),polar=dict(radialaxis=dict(range=[0,100])),showlegend=False)
    st.subheader('Readiness profile'); st.plotly_chart(radar,use_container_width=True)
    st.caption(' · '.join(f"{d['id']} = {d['name']}" for d in F.DIMENSIONS))
   elif available: st.caption('Radar profile appears after all ten dimensions have at least one answered item.')
   st.subheader('Critical gates'); st.dataframe(pd.DataFrame([{'Gate':g['name'],'Status':'Unresolved' if g['status'] is None else 'Met' if g['status'] else 'Not met'} for g in dx['gates']]),hide_index=True,use_container_width=True)
   rec=dx['recommendation']
   if rec:
    st.subheader('Original model — advisory pathway'); st.write(F.PATHWAYS[rec['key']]['title'])
    for t in rec['reasons']+rec['timing']+rec['notes']+rec['prep']: st.write('• '+t)
    st.markdown('**First wave (illustrative)**'); st.write(rec['first_wave'])
    for n,s,actions in rec['constraints']: st.write(f'{n} ({s:.0f}/100): '+ '; '.join(actions))
   else: st.info('Advisory pathway withheld until at least 50% numeric response coverage, both readiness stages, need and all critical gates can be evaluated. This is an added safety guard, not a source threshold.')
   with st.expander('Method and evidence requests'):
    st.write('Dimension index = 100 × sum of answered maturity scores / (4 × answered items). Weighted readiness = sum of weighted available dimension scores / sum of available weights. N/I is excluded from scoring; coverage is separate. Evidence confidence is the original prototype’s coverage/evidence measure, not a probability or confidence interval.')
    lookup={q:t for q,t,_ in F.NEED_QUESTIONS}; lookup.update({q:t for d in F.DIMENSIONS for q,t,_ in d['questions']})
    for q in dx['confidence']['not_informed']: st.write('• '+lookup[q])
 else:
  hero('Analyst view / export','Download the decision record','Export the working table, country responses, eight decision areas, action plan and separate numeric diagnostic. Save JSON to resume later.')
  st.write(A.decision_status(D)); st.download_button('Download assessment workbook (.xlsx)',exports(),file_name=f'MTRS_{file_name()}_assessment.xlsx',mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',type='primary'); st.download_button('Download editable session (.json)',json.dumps(D,ensure_ascii=False,indent=2),file_name=f'MTRS_{file_name()}.json',mime='application/json')
  st.caption('The workbook is a decision record, not an official certification. Imported decisions must be finalized again by the assessor.')
st.divider(); st.caption('MTRS readiness assessment · Decision support, not an automatic country classification · No confidential data on unapproved hosting.')
