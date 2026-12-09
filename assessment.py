"""Qualitative assessment workflow. No score determines the policy decision."""
import json
from pathlib import Path
from copy import deepcopy
from datetime import date
import mtrs_framework as F

SECTIONS = json.loads(Path(__file__).with_name('questionnaire.json').read_text(encoding='utf-8'))
QUESTIONS = {q['id']: q['text'] for s in SECTIONS for q in s['questions']}
AREAS = [
 ('context','Country context and timing',[1,7]),
 ('ownership','Political commitment and government ownership',[2]),
 ('experience','Reform experience and medium-term planning',[3,5]),
 ('strategy','Existing strategies and diagnostics',[6]),
 ('capacity','Reform management and institutional capacity',[4,8]),
 ('data','Data and analytical capacity',[9]),
 ('legal','Legal and institutional arrangements',[10]),
 ('stakeholder','Stakeholder engagement and monitoring',[11,12]),
]
CLIENT = ['Not answered','Yes','Partly','No','Not available','Descriptive response']
REVIEW = ['Unreviewed','Yes','Partial','No','Insufficient information']
AREA_STATUS = ['Not assessed','Strength','Manageable gap','Launch constraint','Unresolved']
APPROACH = ['Not decided','Comprehensive MTRS','Phased MTRS','Focused entry point / preparatory work']
TIMING = ['Not decided','Start now','Start after targeted preparation','Defer and reassess']
APPROACH_DESC = {
 APPROACH[1]:'Credible ownership, workable coordination, reform and planning experience, sufficient capacity or a realistic plan, and manageable remaining gaps.',
 APPROACH[2]:'Maintain a broader direction; begin with manageable priorities, consolidate reforms and progressively address institutional, data and capacity constraints.',
 APPROACH[3]:'Address major constraints through ownership-building, coordination, diagnostics and a focused roadmap toward a later MTRS.'}
TIMING_DESC = {TIMING[1]:'Favorable timing, sufficient ownership and no major constraint undermining the process.',TIMING[2]:'Specify targeted preparation, responsible institutions, duration and launch conditions.',TIMING[3]:'Continue focused reform or preparation where feasible; set triggers for reassessment.'}
CAPACITY = ['Tax policy','Tax administration','Customs administration','Revenue forecasting','Legal drafting','Data and analytics','ICT','Project management','Monitoring and evaluation']
REGISTERS = {
 'reforms':['Reform','Period','Lead institution','Adoption status','Implementation status','Sustainability','Main result','Evidence','Main implementation constraint'],
 'strategies':['Strategy / initiative','Scope','Lead institution','Approval status','Period','Implementation status','Government ownership','Evidence'],
 'capacity':['Capacity area','Rating','Source of capacity','Evidence / gaps'],
 'actions':['Priority action','Responsible institution','Sequence','Indicative milestone / timeframe','Launch or reassessment condition','Status']}
DECISION_FIELDS = ['rationale','scope','conditions','milestones','unresolved']

def empty():
 return {'schema_version':2,'profile':{'country':'','assessor':'','institution':'','date':str(date.today()),'demo':False},'client':{},'review':{},'areas':{},'decision':{'approach':APPROACH[0],'timing':TIMING[0],'approved':False},'registers':{'reforms':[],'strategies':[],'capacity':[{'Capacity area':x,'Rating':'Unknown','Source of capacity':'Unknown','Evidence / gaps':''} for x in CAPACITY],'actions':[]},'diagnostic':{'responses':{},'evidence':{},'notes':{},'context':{},'weights':{d['id']:d['weight'] for d in F.DIMENSIONS},'quick':False,'use_evidence':True,'landscape':F.LANDSCAPE_OPTIONS[0],'track':F.TRACK_OPTIONS[0]}}

def area_ids(sections):
 return [q['id'] for s in SECTIONS if s['id'] in sections for q in s['questions']]

def counts(d):
 c=d['client']; r=d['review']
 return {'submitted':sum(c.get(q,{}).get('status',CLIENT[0])!=CLIENT[0] or bool(c.get(q,{}).get('explanation','').strip()) for q in QUESTIONS),'reviewed':sum(r.get(q,{}).get('status',REVIEW[0])!=REVIEW[0] for q in QUESTIONS),'resolved':sum(r.get(q,{}).get('status') in REVIEW[1:4] for q in QUESTIONS),'unresolved':sum(r.get(q,{}).get('status')==REVIEW[-1] for q in QUESTIONS),'areas':sum(d['areas'].get(k,{}).get('status',AREA_STATUS[0])!=AREA_STATUS[0] for k,_,_ in AREAS)}

def issues(d):
 """Quality checklist; not a readiness classification."""
 r=d['review']; dec=d['decision']; c=counts(d); out=[]
 if not d['profile'].get('country','').strip(): out.append('Identify the country.')
 if not d['profile'].get('assessor','').strip(): out.append('Identify the assessor / team.')
 if c['reviewed']<len(QUESTIONS): out.append(f"Review the remaining {len(QUESTIONS)-c['reviewed']} questions.")
 missing=[q for q in QUESTIONS if r.get(q,{}).get('status') in REVIEW[1:] and not r.get(q,{}).get('rationale','').strip()]
 if missing: out.append('Record review rationale: '+', '.join(missing)+'.')
 gaps=[q for q in QUESTIONS if r.get(q,{}).get('status')==REVIEW[-1] and not r.get(q,{}).get('followup','').strip()]
 if gaps: out.append('Record follow-up for insufficient information: '+', '.join(gaps)+'.')
 if c['areas']<8: out.append(f"Consolidate all eight decision areas ({c['areas']}/8 assessed).")
 incomplete=[name for k,name,_ in AREAS if d['areas'].get(k,{}).get('status',AREA_STATUS[0])!=AREA_STATUS[0] and not d['areas'].get(k,{}).get('implications','').strip()]
 if incomplete: out.append('Record implications for: '+ '; '.join(incomplete)+'.')
 if dec.get('approach',APPROACH[0])==APPROACH[0]: out.append('Select an approach.')
 if dec.get('timing',TIMING[0])==TIMING[0]: out.append('Select timing separately.')
 for field in DECISION_FIELDS:
  if not dec.get(field,'').strip(): out.append('Complete final decision: '+field+'.')
 if not any(str(x.get('Priority action','')).strip() and str(x.get('Responsible institution','')).strip() for x in d['registers']['actions']): out.append('Record at least one action with a responsible institution.')
 return out

def decision_status(d):
 return 'Finalized by assessor' if d['decision'].get('approved') and not issues(d) else 'Draft • assessor review required'

def invalidate(d):
 d['decision']['approved']=False

def normalize(raw):
 """Validate input; import old app JSON as diagnostic-only, never infer qualitative findings."""
 if not isinstance(raw,dict): raise ValueError('Assessment must be a JSON object.')
 d=empty()
 def obj(x): return x if isinstance(x,dict) else {}
 def s(x): return x if isinstance(x,str) else ''
 def pick(x,opts,default=None): return x if isinstance(x,str) and x in opts else (opts[0] if default is None else default)
 if 'schema_version' in raw and raw['schema_version']!=2: raise ValueError('Unsupported assessment schema version.')
 if 'schema_version' not in raw and not any(k in raw for k in ('responses','profile','context')): raise ValueError('Unrecognized assessment file.')
 p=obj(raw.get('profile'))
 for k in ['country','assessor','institution','date']:
  if isinstance(p.get(k),str): d['profile'][k]=p[k]
 d['profile']['demo']=p.get('demo') is True
 for group,opts,fields in [('client',CLIENT,['explanation','institution','reference']),('review',REVIEW,['condition','rationale','followup'])]:
  for q,v in obj(raw.get(group)).items():
   if q in QUESTIONS and isinstance(v,dict): d[group][q]={'status':pick(v.get('status'),opts),**{k:s(v.get(k)) for k in fields}}
 for k,_,_ in AREAS:
  v=obj(obj(raw.get('areas')).get(k))
  if v: d['areas'][k]={'status':pick(v.get('status'),AREA_STATUS),**{f:s(v.get(f)) for f in ['strengths','gaps','foundation','implications','phase','support']}}
 dec=obj(raw.get('decision'))
 d['decision'].update({'approach':pick(dec.get('approach'),APPROACH),'timing':pick(dec.get('timing'),TIMING),**{k:s(dec.get(k)) for k in DECISION_FIELDS}})
 # All imported decisions must be re-confirmed locally.
 for k,cols in REGISTERS.items():
  rows=obj(raw.get('registers')).get(k)
  if isinstance(rows,list): d['registers'][k]=[{c:s(r.get(c)) for c in cols} for r in rows[:1000] if isinstance(r,dict)]
 diag=obj(raw.get('diagnostic')) if raw.get('schema_version')==2 else raw
 need_ids={q[0] for q in F.NEED_QUESTIONS}
 for q,v in obj(diag.get('responses')).items():
  if q in F.all_question_ids(): d['diagnostic']['responses'][q]=pick(v,F.NEED_LABELS if q in need_ids else F.READINESS_LABELS)
 for q,v in obj(diag.get('evidence')).items():
  if q in F.all_question_ids(): d['diagnostic']['evidence'][q]=pick(v,F.EVIDENCE_LABELS)
 for q,v in obj(diag.get('notes')).items():
  if q in F.all_question_ids() or q in {x['id'] for x in F.DIMENSIONS}: d['diagnostic']['notes'][q]=s(v)
 for q,_ in F.CONTEXT_QUESTIONS:
  d['diagnostic']['context'][q]=pick(obj(diag.get('context')).get(q),F.CONTEXT_OPTIONS)
 for k,v in obj(diag.get('weights')).items():
  if k in d['diagnostic']['weights'] and type(v) in (int,float) and 0<=v<=50: d['diagnostic']['weights'][k]=int(v)
 for k in ['quick','use_evidence']:
  if isinstance(diag.get(k),bool): d['diagnostic'][k]=diag[k]
 for k,opts in [('landscape',F.LANDSCAPE_OPTIONS),('track',F.TRACK_OPTIONS)]: d['diagnostic'][k]=pick(diag.get(k,p.get(k)),opts)
 return d

def diagnostic(d):
 x=d['diagnostic']; r=x['responses']; q=x['quick']; w=x['weights']; c=dict(x['context'])
 if c.get('ctx_election')!='Yes': c['ctx_election_block']='Unknown'
 n=F.need_score(r,q); n['breadth']=F.label_to_score(r.get('need_breadth'))
 ds=F.dimension_scores(r,q); overall=F.weighted_index(ds,w); rf=F.weighted_index(ds,w,'RF'); ri=F.weighted_index(ds,w,'RI')
 conf=F.confidence(r,x['evidence'],q,x['use_evidence']); gates=F.critical_gates(r,c)
 # UI guard: missing is unresolved, not a failed or passed gate.
 vals=[F.label_to_score(r.get(k)) for k in ['pol_sponsor','pol_mof']]
 gates[0]['status']=False if any(v is not None and v<2 for v in vals) else (True if all(v is not None for v in vals) else None)
 vals=[F.label_to_score(r.get(k)) for k in ['data_by_tax','me_baseline']]
 gates[4]['status']=True if any(v is not None and v>=2 for v in vals) else (False if all(v is not None for v in vals) else None)
 vals=[c.get(k,'Unknown') for k in ['ctx_crisis','ctx_conflict']]
 gates[5]['status']=False if 'Yes' in vals else (True if all(v=='No' for v in vals) else None)
 rec=None
 if conf['coverage']>=.5 and n['score'] is not None and overall is not None and rf is not None and ri is not None and all(g['status'] is not None for g in gates):
  rec=F.recommend_pathway(n,overall,rf,ri,ds,gates,conf,c,x['landscape'],x['track'])
 return {'need':n,'dimensions':ds,'overall':overall,'rf':rf,'ri':ri,'confidence':conf,'gates':gates,'recommendation':rec}

def demo():
 d=empty(); d['profile'].update(country='Example Republic (fictional)',assessor='Illustrative assessment team',institution='Ministry of Finance',demo=True)
 examples={'Q1.2':('No','No acute crisis identified in this illustrative case.','No','No acute condition identified in this fictional assessment.'),'Q2.1':('Yes','Ministerial mandate issued in fictional case.','Yes','Illustrative mandate names the sponsor.'),'Q2.2':('Partly','Coordination committee exists but roles are unclear.','Partial','Decision rights remain undocumented.'),'Q4.1':('Partly','Core team nominated; staff time not protected.','Partial','Dedicated staff time remains a constraint.'),'Q9.1':('Partly','Aggregate tax data available; reconciliation pending.','Partial','Data are usable for initial diagnostic ranges.'),'Q11.2':('Not available','No communication plan provided.','Insufficient information','No supporting material supplied.')}
 for q,(cs,ex,rs,ra) in examples.items():
  d['client'][q]={'status':cs,'explanation':ex,'institution':'Illustrative Ministry of Finance','reference':'Synthetic example only'}
  d['review'][q]={'status':rs,'rationale':ra,'condition':'Illustrative finding: '+QUESTIONS[q],'followup':'Request evidence and clarify arrangements.' if rs in ['Partial','Insufficient information'] else ''}
 d['areas'].update({'ownership':{'status':'Strength','strengths':'Named political sponsor','gaps':'Coordination roles not fully defined','implications':'Formalize interagency roles.'},'capacity':{'status':'Manageable gap','strengths':'Core team nominated','gaps':'Staff time not protected','implications':'Confirm staff allocation before launch.'},'data':{'status':'Manageable gap','strengths':'Aggregate revenue data','gaps':'Reconciliation pending','implications':'Use indicative ranges and improve data in parallel.'}})
 d['decision'].update(approach=APPROACH[2],timing=TIMING[2],rationale='Illustrative draft: ownership exists, but staffing and coordination need preparation.',scope='Begin with revenue diagnostics and coordination.',conditions='Confirm staff allocation and decision rights.',milestones='Illustrative: targeted preparation over three months.',unresolved='Remaining questions and evidence require review.')
 d['registers']['actions']=[{'Priority action':'Confirm dedicated core team','Responsible institution':'Ministry of Finance','Sequence':'Before launch','Indicative milestone / timeframe':'Month 1','Launch or reassessment condition':'Written staff allocation','Status':'Planned'},{'Priority action':'Reconcile revenue baseline','Responsible institution':'Tax administration / Treasury','Sequence':'During implementation','Indicative milestone / timeframe':'Months 2–4','Launch or reassessment condition':'Agreed baseline ranges','Status':'Planned'}]
 return d
