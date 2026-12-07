"""Preliminary development evaluation: predict, score, then update."""
import csv,json,platform,sys,time
from pathlib import Path
from collections import defaultdict
import numpy as np
import sklearn
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import config as C
from src.data import load
from src.models import Rival,counter,outcome

def write_csv(path,rows):
    with Path(path).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run(data_path,output_dir):
    started=time.perf_counter();output=Path(output_dir);output.mkdir(parents=True,exist_ok=True)
    sessions,audit=load(data_path);rounds=[];records=[]
    for (game,strategy,session),sequence in sessions.items():
        for method in C.METHODS:
            rival=Rival(method,C.GAMES[game],C.SEED+C.PREDICTOR_SEED_OFFSET+session);history=[];scored=[]
            for t,move in enumerate(sequence):
                pred=rival.predict(history);ai=counter(game,pred);result=outcome(game,ai,int(move))
                if t>=C.WARMUP:
                    row=dict(game=game,strategy=strategy,session=session,method=method,round=t,actual=int(move),prediction=pred,ai_move=ai,outcome=result)
                    scored.append(row);rounds.append(row)
                history.append(int(move))
            win=sum(r['outcome']==1 for r in scored)/len(scored)
            draw=sum(r['outcome']==0 for r in scored)/len(scored)
            loss=sum(r['outcome']==-1 for r in scored)/len(scored)
            records.append(dict(game=game,strategy=strategy,session=session,method=method,rounds=len(scored),accuracy=float(np.mean([r['actual']==r['prediction'] for r in scored])),win_rate=win,draw_rate=draw,loss_rate=loss,net_score=win-loss))
    groups=defaultdict(list)
    for r in records:groups[(r['game'],r['strategy'],r['method'])].append(r)
    summary=[]
    for (game,strategy,method),rows in groups.items():
        row=dict(game=game,strategy=strategy,method=method,sessions=len(rows))
        for metric in ['accuracy','win_rate','draw_rate','loss_rate','net_score']:
            values=[r[metric] for r in rows]
            row[metric+'_mean']=float(np.mean(values));row[metric+'_sd']=float(np.std(values,ddof=1))
        summary.append(row)
    write_csv(output/'rounds.csv',rounds);write_csv(output/'session_metrics.csv',records);write_csv(output/'summary.csv',summary)
    confusions={}
    for game,k in C.GAMES.items():
        for method in C.METHODS:
            cm=np.zeros((k,k),dtype=int)
            for r in rounds:
                if r['game']==game and r['method']==method:cm[r['actual'],r['prediction']]+=1
            confusions[f'{game}/{method}']=cm.tolist()
    (output/'confusion_matrices.json').write_text(json.dumps(confusions,indent=2)+'\n')
    games={game:C.GAMES[game] for game in C.GAMES if any(r['game']==game for r in records)}
    fig,axes=plt.subplots(1,len(games),figsize=(5.5*len(games),4),sharey=True,squeeze=False)
    axes=axes.ravel()
    for ax,(game,k) in zip(axes,games.items()):
        for mi,method in enumerate(C.METHODS):
            values=[next(r for r in summary if (r['game'],r['strategy'],r['method'])==(game,st,method)) for st in C.STRATEGIES]
            ax.bar(np.arange(4)+(mi-1.5)*.19,[r['win_rate_mean'] for r in values],.18,yerr=[r['win_rate_sd'] for r in values],capsize=2,label=method,color=['#94a3b8','#e69f00','#0072b2','#009e73'][mi])
        ax.axhline(1/k,color='#555555',linestyle='--',linewidth=1)
        ax.set_xticks(range(4),C.STRATEGIES);ax.set_ylim(0,1.08)
        ax.set_title({'rps':'Rock-Paper-Scissors','odds_evens':'Odds and Evens (AI = even)','penalty':'Penalty Shootout (AI = keeper)'}[game])
        ax.set_ylabel('AI win rate (higher is better)')
    axes[-1].legend(fontsize=8)
    fig.suptitle('Synthetic development results | bars: mean; whiskers: session SD')
    fig.tight_layout();fig.savefig(output/'comparison.png',dpi=160);plt.close(fig)
    manifest=dict(status='PRELIMINARY DEVELOPMENT RESULTS; NOT FINAL HELD-OUT TEST',configuration={key:getattr(C,key) for key in dir(C) if key.isupper()},data_audit=audit,python=sys.version,platform=platform.platform(),numpy=np.__version__,sklearn=sklearn.__version__,matplotlib=matplotlib.__version__,elapsed_seconds=round(time.perf_counter()-started,3),evaluated_rounds_per_session=C.ROUNDS-C.WARMUP,sample_and_full='Entire current development experiment is bundled; no separate full mode.')
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    for r in summary:print(f"{r['game']:12s} {r['strategy']:7s} {r['method']:9s} win={r['win_rate_mean']:.3f} accuracy={r['accuracy_mean']:.3f}")
    print(f"Saved outputs in {output}; runtime {manifest['elapsed_seconds']} seconds")
    return summary
