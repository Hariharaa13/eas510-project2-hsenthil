"""Optional terminal demo. Personal logs are excluded from version control."""
import csv
from pathlib import Path
from datetime import datetime,timezone
import config as C
from src.models import Rival,counter,outcome

def play(game,method):
    labels=['Left','Centre','Right'] if game=='penalty' else ['Rock','Paper','Scissors'] if game=='rps' else ['Even (2 fingers)','Odd (1 finger)']
    print('Penalty: shoot left, centre or right; matching AI dive means a save.' if game=='penalty' else 'RPS' if game=='rps' else 'Odds and Evens: AI owns EVEN sum; you own ODD sum.')
    print(' | '.join(f'{i}: {label}' for i,label in enumerate(labels)))
    print('q: quit. Computer commits before input. First 30 rounds are random.')
    rival=Rival(method,C.GAMES[game]);history=[]
    folder=Path('data/personal');folder.mkdir(parents=True,exist_ok=True)
    path=folder/f'{game}_{datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")}.csv'
    with path.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['round','player_move','ai_prediction','ai_move','ai_outcome'])
        while True:
            pred=rival.predict(history);ai=counter(game,pred)  # Locked before input.
            while True:
                raw=input(f'Round {len(history)+1} - your move: ').strip().lower()
                if raw=='q':print(f'Log saved to {path}');return
                if raw.isdigit() and int(raw)<C.GAMES[game]:break
                print('Enter a listed number or q.')
            move=int(raw);score=outcome(game,ai,move)
            print(f'You: {labels[move]} | AI: {labels[ai]} | '+{1:'AI wins',0:'Draw',-1:'You win'}[score])
            w.writerow([len(history),move,pred,ai,score]);f.flush();history.append(move)
