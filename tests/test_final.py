import csv
import tempfile
import unittest
from pathlib import Path
from src.final_experiment import load_sessions, select, generate
from src.models import Rival

class FinalTests(unittest.TestCase):
    def test_split_sessions_disjoint(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.csv';generate(p)
            sessions=load_sessions(p)
            val={s['seed'] for s in sessions if s['split']=='validation'}
            test={s['seed'] for s in sessions if s['split']=='test'}
            self.assertFalse(val & test)
            self.assertEqual(len(val),24);self.assertEqual(len(test),36)
            # Generator is deterministic.
            before=p.read_bytes();generate(p);self.assertEqual(before,p.read_bytes())
    def test_selection_ignores_nonvalidation_scores(self):
        rows=[]
        for split in ['validation','test','human']:
            for m in ['logistic100','logistic30']:
                acc=(.6 if m=='logistic100' else .7) if split=='validation' else float(m=='logistic100')
                rows.append(dict(split=split,game='rps',protocol='random',method=m,accuracy=acc,win_rate=acc,draw_rate=0,net_score=0))
        self.assertEqual(select(rows)['selected'],'logistic30')
    def test_short_window_cannot_see_future(self):
        prefix=[0,1,2]*20
        a,b=Rival('logistic',3,train_window=30),Rival('logistic',3,train_window=30)
        x,y=prefix+[0]*10,prefix+[2]*10
        self.assertEqual([a.predict(x[:i]) for i in range(61)],[b.predict(y[:i]) for i in range(61)])
    def test_duplicate_round_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.csv';generate(p)
            with p.open(newline='') as f:rows=list(csv.DictReader(f))
            rows[1]['round']='1'
            with p.open('w',newline='') as f:
                w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
            with self.assertRaises(ValueError):load_sessions(p)

if __name__=='__main__':unittest.main()
