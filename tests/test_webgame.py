import csv
import io
import tempfile
import unittest
from pathlib import Path
from src.webgame import Collector, FIELDS
from src.models import counter, outcome

class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.collector=Collector(Path(self.tmp.name))
    def tearDown(self):self.tmp.cleanup()
    def test_committed_move_and_duplicate_round(self):
        s=self.collector.start('rps','natural')
        self.assertNotIn('prediction',s);self.assertNotIn('ai_move',s)
        hidden=self.collector.sessions[s['session_id']]['ai_move']
        result=self.collector.choose(s['session_id'],s['round_token'],0)
        row=self.collector.rows[0]
        self.assertEqual(row['ai_move'],hidden)
        self.assertEqual(row['ai_outcome'],outcome('rps',hidden,0))
        with self.assertRaises(ValueError):self.collector.choose(s['session_id'],s['round_token'],1)
        self.assertEqual(len(self.collector.rows),1)
    def test_switch_and_complete(self):
        s=self.collector.start('odds_evens','switch')
        for n in range(100):
            if n==50:self.assertTrue(s['switch_now'])
            s=self.collector.choose(s['session_id'],s['round_token'],n%2)
        self.assertTrue(s['done']);self.assertEqual(s['progress']['completed'],[0,0,0,0,1,0])
        self.assertEqual(s['wins']+s['losses'],100);self.assertEqual(s['draws'],0)
        self.assertEqual(self.collector.rows[49]['phase'],'initial')
        self.assertEqual(self.collector.rows[50]['phase'],'after_switch')
        with self.assertRaises(ValueError):self.collector.choose(s['session_id'],s['round_token'],0)
    def test_penalty_session(self):
        for shot in range(3):
            self.assertEqual(counter('penalty',shot),shot)
            for dive in range(3):
                self.assertEqual(outcome('penalty',dive,shot),1 if dive==shot else -1)
        s=self.collector.start('penalty','natural')
        self.assertEqual(s['labels'],['Left','Centre','Right'])
        for n in range(100):
            s=self.collector.choose(s['session_id'],s['round_token'],n%3)
        self.assertTrue(s['done'])
        self.assertEqual(s['draws'],0)
        self.assertEqual(s['wins']+s['losses'],100)
        self.assertEqual(s['progress']['completed'],[0,0,1,0,0,0])
        self.assertTrue(all(row['game']=='penalty' for row in self.collector.rows))

    def test_export_restart_and_validation(self):
        with self.assertRaises(ValueError):self.collector.start('unknown','natural')
        s=self.collector.start('rps','natural')
        with self.assertRaises(ValueError):self.collector.choose(s['session_id'],s['round_token'],True)
        self.collector.choose(s['session_id'],s['round_token'],2)
        rows=list(csv.DictReader(io.StringIO(self.collector.export().decode())))
        self.assertEqual(list(rows[0]),FIELDS)
        restarted=Collector(Path(self.tmp.name))
        self.assertEqual(restarted.progress()['saved_rounds'],1)
        self.assertEqual(restarted.export(),self.collector.export())

if __name__=='__main__':unittest.main()
