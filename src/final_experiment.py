"""Reproducible validation, held-out synthetic test and exploratory human replay.

AI-assisted original implementation. Selection reads validation metrics only;
each session predicts before observing and starts from a fresh model.
"""
import csv
import hashlib
import json
import platform
import time
from collections import defaultdict
from pathlib import Path
import numpy as np
import sklearn
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import config as C
from src.models import Rival, counter, outcome

NAMES={'rps':'Rock-Paper-Scissors','odds_evens':'Odds and Evens','penalty':'Penalty Shootout'}
COLORS=['#89949b','#dd9c36','#2379a6','#9760a3','#248a68']

def write_csv(path, rows):
    with Path(path).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def generate(path):
    rows=[]
    for split,(base,count) in C.FINAL_SPLITS.items():
        for gi,(game,k) in enumerate(C.GAMES.items()):
            for pi,pattern in enumerate(C.STRATEGIES):
                for session in range(count):
                    seed=base+gi*10000+pi*100+session
                    rng=np.random.default_rng(seed)
                    for t in range(C.ROUNDS):
                        if pattern=='random':move=int(rng.integers(k))
                        elif pattern=='cycle':move=(t+session)%k
                        else:
                            preferred=int(pattern=='switch' and t>=C.ROUNDS//2)
                            probs=np.full(k,.2/(k-1));probs[preferred]=.8
                            move=int(rng.choice(k,p=probs))
                        rows.append(dict(split=split,session_id=f'{split}-{game}-{pattern}-{session}',game=game,protocol=pattern,seed=seed,round=t+1,player_move=move))
    write_csv(path,rows)

def load_sessions(path, human=False):
    with Path(path).open(newline='') as f:rows=list(csv.DictReader(f))
    groups=defaultdict(list)
    for row in rows:groups[row['session_id']].append(row)
    sessions=[]
    for sid,rs in groups.items():
        g=rs[0]['game'];k=C.GAMES[g];protocol=rs[0]['protocol'];seed=int(rs[0]['seed'])
        if [int(r['round']) for r in rs]!=list(range(1,len(rs)+1)):raise ValueError('Missing/duplicate/nonordered rounds')
        for r in rs:
            if r['game']!=g or r['protocol']!=protocol or int(r['seed'])!=seed:raise ValueError('Mixed session metadata')
            if not 0<=int(r['player_move'])<k:raise ValueError('Invalid move')
            if human:
                if r['source']!='human' or r['method']!='logistic':raise ValueError('Invalid human provenance')
                a,p=int(r['ai_move']),int(r['prediction'])
                if not 0<=p<k or a!=counter(g,p) or int(r['ai_outcome'])!=outcome(g,a,int(r['player_move'])):raise ValueError('Invalid logged action/outcome')
                if r['phase']!=('after_switch' if protocol=='switch' and int(r['round'])>=51 else 'initial'):raise ValueError('Invalid phase')
        if len(rs)!=(100 if human else C.ROUNDS):raise ValueError('Unexpected session length')
        sessions.append(dict(id=sid,split='human' if human else rs[0]['split'],game=g,protocol=protocol,seed=seed,moves=[int(r['player_move']) for r in rs],raw=rs))
    return sessions

def score(sessions):
    predictions=[];metrics=[]
    for s in sessions:
        for variant,(method,window) in C.FINAL_VARIANTS.items():
            seed=s['seed'] if s['split']=='human' else s['seed']+C.PREDICTOR_SEED_OFFSET
            rival=Rival(method,C.GAMES[s['game']],seed,window);history=[];scored=[]
            for t,move in enumerate(s['moves']):
                pred=rival.predict(history);action=counter(s['game'],pred);result=outcome(s['game'],action,move)
                if s['split']=='human' and variant=='logistic100' and pred!=int(s['raw'][t]['prediction']):raise ValueError('Human live prediction replay mismatch')
                if t>=C.WARMUP:
                    r=dict(split=s['split'],session_id=s['id'],game=s['game'],protocol=s['protocol'],method=variant,round=t+1,actual=move,prediction=pred,ai_move=action,correct=int(move==pred),ai_outcome=result)
                    predictions.append(r);scored.append(r)
                history.append(move)
            vals=[r['ai_outcome'] for r in scored]
            metrics.append(dict(split=s['split'],session_id=s['id'],game=s['game'],protocol=s['protocol'],method=variant,n=len(scored),accuracy=float(np.mean([r['correct'] for r in scored])),win_rate=float(np.mean(np.array(vals)==1)),draw_rate=float(np.mean(np.array(vals)==0)),net_score=float(np.mean(vals))))
    return predictions,metrics

def summarize(metrics):
    groups=defaultdict(list)
    for r in metrics:groups[(r['split'],r['game'],r['protocol'],r['method'])].append(r)
    result=[]
    for (split,game,protocol,method),rs in groups.items():
        row=dict(split=split,game=game,protocol=protocol,method=method,sessions=len(rs))
        for key in ['accuracy','win_rate','draw_rate','net_score']:
            values=[r[key] for r in rs];row[key]=float(np.mean(values));row[key+'_sd']=float(np.std(values,ddof=1)) if len(rs)>1 else 0.
        result.append(row)
    return result

def macro(summary,split,method,game=None):
    return float(np.mean([r['accuracy'] for r in summary if r['split']==split and r['method']==method and (game is None or r['game']==game)]))

def select(validation_metrics):
    summary=summarize(validation_metrics)
    values={m:macro(summary,'validation',m) for m in C.SELECTION_CANDIDATES}
    # Stable ties prefer the original 100-round window.
    chosen=max(C.SELECTION_CANDIDATES,key=values.get)
    return dict(criterion='Equal-weight mean accuracy across games and protocols on synthetic validation only',scores=values,selected=chosen,tie_rule='Prefer logistic100')

def run(root):
    started=time.perf_counter();root=Path(root);out=root/'results/sample';out.mkdir(parents=True,exist_ok=True)
    synth=root/'data/sample/synthetic_final.csv';human=root/'data/sample/human.csv'
    sessions=load_sessions(synth);people=load_sessions(human,True)
    val=[s for s in sessions if s['split']=='validation'];test=[s for s in sessions if s['split']=='test']
    vp,vm=score(val);selection=select(vm)
    (out/'selection.json').write_text(json.dumps(selection,indent=2)+'\n')
    tp,tm=score(test);hp,hm=score(people)
    predictions=vp+tp+hp;metrics=vm+tm+hm;summary=summarize(metrics)
    write_csv(out/'predictions.csv',predictions);write_csv(out/'session_metrics.csv',metrics);write_csv(out/'summary.csv',summary)
    macro_rows=[dict(split=sp,game=g,method=m,accuracy=macro(summary,sp,m,g)) for sp in ['validation','test','human'] for g in C.GAMES for m in C.FINAL_VARIANTS]
    write_csv(out/'game_metrics.csv',macro_rows)
    # Switch windows are descriptive adaptation diagnostics, not new tuning criteria.
    adaptation=[]
    for split,change in [('test',151),('human',51)]:
        for game in C.GAMES:
            for method in C.FINAL_VARIANTS:
                for phase,lo,hi in [('before',change-20,change-1),('early_after',change,change+19),('late_after',change+30,change+49)]:
                    subset=[r for r in predictions if r['split']==split and r['game']==game and r['method']==method and r['protocol']=='switch' and lo<=r['round']<=hi]
                    adaptation.append(dict(split=split,game=game,method=method,phase=phase,first_round=lo,last_round=hi,n=len(subset),accuracy=float(np.mean([r['correct'] for r in subset]))))
    write_csv(out/'adaptation.csv',adaptation)
    conf={}
    for game,k in C.GAMES.items():
        cm=np.zeros((k,k),int)
        for r in hp:
            if r['game']==game and r['method']==selection['selected']:cm[r['actual'],r['prediction']]+=1
        conf[game]=cm.tolist()
    (out/'human_confusions.json').write_text(json.dumps(conf,indent=2)+'\n')
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    for split in ['test','human']:
        fig,axes=plt.subplots(1,3,figsize=(13,4),sharey=True)
        for ax,(game,k) in zip(axes,C.GAMES.items()):
            vals=[macro(summary,split,m,game) for m in C.FINAL_VARIANTS]
            bars=ax.bar(range(5),vals,color=COLORS)
            ax.bar_label(bars,labels=[f'{v:.1%}' for v in vals],fontsize=9,padding=3)
            ax.axhline(1/k,ls='--',color='#555',lw=1)
            ax.set_xticks(range(5),['Random','Frequency','LR 100','Tree 100','LR 30'],rotation=25,ha='right')
            ax.set_ylim(0,1.04);ax.set_title(NAMES[game]);ax.set_ylabel('Prediction accuracy (higher is better)')
        fig.suptitle('Held-out synthetic test · equal protocol weights' if split=='test' else 'Human replay · exploratory · equal protocol weights')
        fig.tight_layout();fig.savefig(out/f'{split}_comparison.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(13,4),sharey=True)
    for ax,game in zip(axes,C.GAMES):
        for method,color in [('logistic100',COLORS[2]),('logistic30',COLORS[4]),('frequency',COLORS[1])]:
            vals=[next(r['accuracy'] for r in adaptation if r['split']=='test' and r['game']==game and r['method']==method and r['phase']==phase) for phase in ['before','early_after','late_after']]
            ax.plot(range(3),vals,'o-',label=method,color=color)
        ax.set_title(NAMES[game]);ax.set_xticks(range(3),['Before','Early after','Late after']);ax.set_ylim(0,1);ax.set_ylabel('Accuracy across 20-round windows')
    axes[-1].legend(fontsize=8);fig.suptitle('Synthetic switch at round 151 · held-out test');fig.tight_layout();fig.savefig(out/'adaptation.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(11,3.5))
    for ax,(game,cm) in zip(axes,conf.items()):
        matrix=np.array(cm);ax.imshow(matrix,cmap='Blues',vmin=0,vmax=max(1,matrix.max()));ax.set_title(NAMES[game]);ax.set_xlabel('Predicted class');ax.set_ylabel('Actual class');ax.set_xticks(range(len(cm)));ax.set_yticks(range(len(cm)))
        for (i,j),v in np.ndenumerate(matrix):ax.text(j,i,str(v),ha='center',va='center',color='white' if v>matrix.max()*.6 else 'black')
    fig.suptitle(f"Human exploratory confusion counts · {selection['selected']}");fig.tight_layout();fig.savefig(out/'human_confusions.png',dpi=160);plt.close(fig)
    manifest=dict(configuration={k:getattr(C,k) for k in dir(C) if k.isupper()},selection=selection,counts={'synthetic_validation_rows':sum(len(s['moves']) for s in val),'synthetic_test_rows':sum(len(s['moves']) for s in test),'human_rows':sum(len(s['moves']) for s in people),'human_sessions':len(people),'rows_removed':0},input_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [synth,human]},python=platform.python_version(),platform=platform.platform(),numpy=np.__version__,sklearn=sklearn.__version__,matplotlib=matplotlib.__version__,elapsed_seconds=round(time.perf_counter()-started,3),sample_equals_full=True,human_status='Exploratory; previously inspected; not a held-out human test',weighting='Mean sessions within protocol, mean protocols within game, mean games for overall accuracy',live_replay='All 700 original logistic100 predictions checked exactly')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Validation-selected:',selection['selected'],selection['scores'])
    for sp in ['test','human']:
        print(sp,{m:round(macro(summary,sp,m),6) for m in C.FINAL_VARIANTS})
    print(f'Outputs: {out}; {manifest["elapsed_seconds"]} seconds')
    return manifest
