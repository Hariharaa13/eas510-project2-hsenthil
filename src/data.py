"""Original synthetic development data, not human observations."""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np
import config as C

def generate(path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['game','strategy','session','round','move'])
        for gi,(game,k) in enumerate(C.GAMES.items()):
            for si,strategy in enumerate(C.STRATEGIES):
                for session in range(C.SESSIONS_PER_STRATEGY):
                    rng=np.random.default_rng(C.SEED+gi*10000+si*100+session)
                    for t in range(C.ROUNDS):
                        if strategy=='random':move=int(rng.integers(k))
                        elif strategy=='cycle':move=(t+session)%k
                        else:
                            preferred=1 if strategy=='switch' and t>=C.ROUNDS//2 else 0
                            p=np.full(k,0.2/(k-1));p[preferred]=0.8
                            move=int(rng.choice(k,p=p))
                        w.writerow([game,strategy,session,t,move])

def load(path):
    groups=defaultdict(list)
    with Path(path).open(newline='') as f:rows=list(csv.DictReader(f))
    if not rows:raise ValueError('Empty dataset')
    for r in rows:
        if r['game'] not in C.GAMES or r['strategy'] not in C.STRATEGIES:raise ValueError('Unknown game/strategy')
        groups[(r['game'],r['strategy'],int(r['session']))].append((int(r['round']),int(r['move'])))
    out={}
    for key,values in sorted(groups.items()):
        values.sort()
        if [t for t,_ in values]!=list(range(len(values))):raise ValueError('Missing/duplicate round')
        moves=np.array([m for _,m in values],dtype=int)
        if np.any(moves<0) or np.any(moves>=C.GAMES[key[0]]):raise ValueError('Invalid move')
        if len(moves)<=C.WARMUP:raise ValueError('Session too short')
        out[key]=moves
    return out,dict(rows_before=len(rows),rows_after=len(rows),removed=0,sessions=len(out),cleaning='Validated moves and unique contiguous rounds; no rows removed.')
