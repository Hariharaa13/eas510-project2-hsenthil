import unittest
import numpy as np
from src.models import features,Rival,counter,outcome
class Tests(unittest.TestCase):
    def test_rules(self):
        for p in range(3):
            self.assertEqual(outcome('rps',counter('rps',p),p),1)
            self.assertEqual(outcome('rps',p,p),0)
            self.assertEqual(outcome('rps',(p+2)%3,p),-1)
        for a in range(2):
            for p in range(2):self.assertEqual(outcome('odds_evens',a,p),1 if a==p else -1)
    def test_features(self):
        x=features([0,1,2],3)
        np.testing.assert_array_equal(x[:9],np.eye(3).ravel());np.testing.assert_allclose(x[9:],[1/3]*3)
    def test_future_cannot_change_predictions(self):
        prefix=[0,1,2]*20;sa=prefix+[0]*30;sb=prefix+[2]*30
        for method in ['random','frequency','logistic','tree']:
            a,b=Rival(method,3),Rival(method,3)
            self.assertEqual([a.predict(sa[:i]) for i in range(61)],[b.predict(sb[:i]) for i in range(61)])
    def test_one_class_training(self):
        for method in ['logistic','tree']:self.assertEqual(Rival(method,3).predict([2]*50),2)
    def test_random_streams_are_independent(self):
        import config as C
        moves=np.random.default_rng(C.SEED).integers(3,size=300)
        rival=Rival('random',3,C.SEED+C.PREDICTOR_SEED_OFFSET)
        predictions=[rival.predict(moves[:i].tolist()) for i in range(300)]
        accuracy=np.mean(moves==predictions)
        self.assertGreater(accuracy,0.2)
        self.assertLess(accuracy,0.45)
    def test_cycle(self):self.assertEqual(Rival('tree',3).predict([0,1,2]*30),0)
if __name__=='__main__':unittest.main()
