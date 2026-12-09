import unittest, base64, io
from pathlib import Path
import assessment as A
from backend import handle

class BackendTests(unittest.TestCase):
 def test_actions(self):
  data=A.empty()
  for action in ('import','diagnostic','check','finalize','reopen'):
   with self.subTest(action=action):
    reply,approved=handle({'id':'t','action':action,'data':data})
    self.assertEqual(reply['action'],action)
    self.assertIsNone(approved)
 def test_excel(self):
  from openpyxl import load_workbook
  reply,_=handle({'id':'t','action':'excel','data':A.empty()})
  wb=load_workbook(io.BytesIO(base64.b64decode(reply['file'])),read_only=True)
  self.assertEqual(len(wb.sheetnames),12)
  self.assertEqual(wb['Working table'].max_row,37)
  wb.close()
 def test_frontend_flag(self):
  root=Path(__file__).resolve().parents[1]
  a=(root/'frontend/index.html').read_text(encoding='utf8')
  b=(root/'preview.html').read_text(encoding='utf8')
  self.assertEqual(a.replace('const PREVIEW_BUILD=false;','const PREVIEW_BUILD=true;',1),b)
