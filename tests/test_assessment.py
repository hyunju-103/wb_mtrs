import unittest
import assessment as A
import mtrs_framework as F

class AssessmentTests(unittest.TestCase):
 def test_question_bank(self):
  self.assertEqual(len(A.SECTIONS),12)
  self.assertEqual(len(A.QUESTIONS),36)
  ids=[q for _,_,s in A.AREAS for q in A.area_ids(s)]
  self.assertEqual(len(ids),36)
  self.assertEqual(set(ids),set(A.QUESTIONS))
 def test_blank(self):
  d=A.empty(); x=A.diagnostic(d)
  self.assertEqual(A.counts(d),dict(submitted=0,reviewed=0,resolved=0,unresolved=0,areas=0))
  self.assertIsNone(x['overall']); self.assertIsNone(x['recommendation'])
  self.assertTrue(all(g['status'] is None for g in x['gates']))
  self.assertEqual(d['decision']['approach'],A.APPROACH[0])
 def test_missing_not_negative(self):
  d=A.empty(); d['review']['Q2.1']={'status':'Insufficient information'}
  self.assertEqual(A.counts(d)['unresolved'],1)
  self.assertEqual(A.counts(d)['resolved'],0)
  d['diagnostic']['responses']['pol_sponsor']=F.READINESS_LABELS[4]
  d['diagnostic']['context']['ctx_crisis']='No'
  x=A.diagnostic(d)
  self.assertIsNone(x['gates'][0]['status']); self.assertIsNone(x['gates'][5]['status'])
 def test_actual_failed_gate(self):
  d=A.empty(); d['diagnostic']['responses']['pol_sponsor']=F.READINESS_LABELS[1]
  self.assertIs(A.diagnostic(d)['gates'][0]['status'],False)
 def test_numeric_high_not_policy_decision(self):
  d=A.empty(); n={q[0] for q in F.NEED_QUESTIONS}
  for q in F.all_question_ids():
   d['diagnostic']['responses'][q]=(F.NEED_LABELS if q in n else F.READINESS_LABELS)[-1]
   d['diagnostic']['evidence'][q]=F.EVIDENCE_LABELS[-1]
  d['diagnostic']['context']={k:'No' for k,_ in F.CONTEXT_QUESTIONS}
  x=A.diagnostic(d); self.assertEqual(x['overall'],100); self.assertEqual(x['recommendation']['key'],'Comprehensive')
  self.assertEqual(d['decision']['approach'],A.APPROACH[0])
 def test_legacy_import(self):
  d=A.normalize({'profile':{'country':'Test'},'responses':{'pol_sponsor':F.READINESS_LABELS[3]},'context':{'ctx_conflict':'No'}})
  self.assertEqual(d['profile']['country'],'Test'); self.assertEqual(d['diagnostic']['responses']['pol_sponsor'],F.READINESS_LABELS[3]); self.assertEqual(d['review'],{})
 def test_roundtrip_demo(self):
  d=A.demo(); restored=A.normalize(d)
  self.assertEqual(restored['profile'],d['profile']); self.assertEqual(restored['decision']['approach'],d['decision']['approach']); self.assertEqual(restored['registers'],d['registers']); self.assertFalse(restored['decision']['approved'])
 def test_bad_input(self):
  with self.assertRaises(ValueError): A.normalize([])
  with self.assertRaises(ValueError): A.normalize({'schema_version':99})
  d=A.normalize({'responses':{'pol_mof':'garbage'},'context':{'ctx_crisis':'bad'}})
  self.assertEqual(d['diagnostic']['responses']['pol_mof'],F.READINESS_LABELS[0]); self.assertEqual(d['diagnostic']['context']['ctx_crisis'],'Unknown')
 def test_quality(self):
  d=A.empty(); d['profile'].update(country='Test',assessor='Team')
  for q in A.QUESTIONS: d['review'][q]={'status':'Yes','rationale':'Evidence reviewed'}
  for k,_,_ in A.AREAS: d['areas'][k]={'status':'Strength','implications':'Maintain practice'}
  d['decision'].update(approach=A.APPROACH[1],timing=A.TIMING[2],**{k:'Recorded' for k in A.DECISION_FIELDS})
  d['registers']['actions']=[{'Priority action':'Action','Responsible institution':'MoF'}]
  self.assertFalse(A.issues(d)); d['decision']['approved']=True; self.assertEqual(A.decision_status(d),'Finalized by assessor')
  A.invalidate(d); self.assertIn('Draft',A.decision_status(d))
if __name__=='__main__': unittest.main()
