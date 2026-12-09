import io
import assessment as A
import mtrs_framework as F
def safe_cell(x):
 return "'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x

def exports(D):
 import pandas as pd
 P=D['profile']; DEC=D['decision']; DIAG=D['diagnostic']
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

def handle(msg, approved=None):
 import base64, json, hashlib
 d=A.normalize(msg.get('data')); action=msg.get('action')
 fp=hashlib.sha256(json.dumps({k:v for k,v in d.items() if k!='diagnostic'},sort_keys=True).encode()).hexdigest()
 d['decision']['approved']=approved==fp and msg['data'].get('decision',{}).get('approved') is True and not A.issues(d)
 r={'id':msg['id'],'action':action}
 if action=='import':
  d['decision']['approved']=False; r['data']=d; approved=None
 elif action=='diagnostic':
  dx=A.diagnostic(d); rec=dx['recommendation']; dx['pathway_title']=F.PATHWAYS[rec['key']]['title'] if rec else None; r['diagnostic']=dx
 elif action in ('check','finalize','reopen'):
  issues=A.issues(d)
  if action=='finalize' and not issues: d['decision']['approved']=True; approved=fp
  if action=='reopen': d['decision']['approved']=False; approved=None
  r.update(issues=issues,approved=d['decision']['approved'])
 elif action=='excel': r['file']=base64.b64encode(exports(d)).decode('ascii')
 else: raise ValueError('Unknown request')
 return r,approved
