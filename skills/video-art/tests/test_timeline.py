import json,sys,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from videoart.events import active,events,cues,validate
from sync_qc import audit

class Timeline(unittest.TestCase):
    def setUp(self):
        blocks=(root/'references/timeline.md').read_text().split('```json')[1:]
        doc,self.obs=[json.loads(b.split('```')[0]) for b in blocks]
        self.p=doc['timeline']

    def test_clock(self):
        validate(self.p,{'L'},root)
        track=events(self.p)
        self.assertEqual(cues(track),[(1.25,'step1','footstep')])
        for fps in [24,60]:
            self.assertEqual(list(active(track,round(1.5*fps)/fps,.6))[0][1],.25)
        self.assertFalse(audit(self.p,self.obs['events'],24))
        self.obs['events']['step1']['sound']+=.12
        self.assertTrue(audit(self.p,self.obs['events'],24))

    def test_bad_ref(self):
        del self.p['bank']['L']
        with self.assertRaises(ValueError): validate(self.p,{'L'},root)

    def test_wrong_cut(self):
        events(self.p)[0]['at']=3
        with self.assertRaises(ValueError): validate(self.p,{'L'},root)
