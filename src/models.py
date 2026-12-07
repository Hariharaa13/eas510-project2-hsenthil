"""Strictly past-only features. Call predict BEFORE observing the current move."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
import config as C

def features(history,k):
    if len(history)<C.LAGS:raise ValueError('Not enough history')
    onehot=np.eye(k)[np.asarray(history[-C.LAGS:],dtype=int)].ravel()
    recent=history[-C.FREQUENCY_WINDOW:]
    return np.concatenate([onehot,np.bincount(recent,minlength=k)/len(recent)])

class Rival:
    def __init__(self,method,k,seed=C.SEED,train_window=C.TRAIN_WINDOW):
        if method not in C.METHODS:raise ValueError('Unknown method')
        self.method,self.k,self.seed=method,k,seed
        self.train_window=train_window
        self.rng=np.random.default_rng(seed);self.model=None;self.last_fit=-C.RETRAIN_EVERY
    def predict(self,history):
        n=len(history)
        if self.method=='random' or n<C.WARMUP:return int(self.rng.integers(self.k))
        if self.method=='frequency':return int(np.argmax(np.bincount(history[-self.train_window:],minlength=self.k)))
        if n-self.last_fit>=C.RETRAIN_EVERY:
            start=max(C.LAGS,n-self.train_window)
            X=np.array([features(history[:i],self.k) for i in range(start,n)])
            y=np.asarray(history[start:n]);self.last_fit=n
            if len(np.unique(y))<2:self.model=None
            else:
                self.model=(LogisticRegression(C=C.LOGISTIC_C,max_iter=300,random_state=self.seed) if self.method=='logistic' else DecisionTreeClassifier(max_depth=C.TREE_MAX_DEPTH,random_state=self.seed))
                self.model.fit(X,y)
        if self.model is None:return int(np.argmax(np.bincount(history[-self.train_window:],minlength=self.k)))
        return int(self.model.predict(features(history,self.k).reshape(1,-1))[0])

def counter(game,prediction):
    # RPS: counter predicted move. OE: match parity. Penalty: dive toward predicted shot.
    return (prediction+1)%3 if game=='rps' else prediction

def outcome(game,ai_move,player_move):
    if game=='penalty':return 1 if ai_move==player_move else -1
    if game=='odds_evens':return 1 if (ai_move+player_move)%2==0 else -1
    if ai_move==player_move:return 0
    return 1 if (ai_move-player_move)%3==1 else -1
