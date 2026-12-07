# Collect real gameplay — first step toward the final project

The instructor requested a second game and investigation of bias/adaptation.
This update adds a browser interface to the existing project and saves real choices.
It does not replace the final experiments or report. The default `python main.py` now runs the complete final comparison on bundled data.

## Start on Windows

1. Extract this package into a new folder. Do not overwrite or delete your old logs.
2. Double-click `START_GAME_WINDOWS.bat`. It creates a local virtual environment
   with Python 3.12, installs the pinned requirements, and opens the game.
3. If the browser does not open, visit http://127.0.0.1:8765 after the terminal says
   the server is running. Keep that terminal open while playing.

Manual alternative in VS Code's terminal, inside the folder containing main.py:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --ui
```

Use Python 3.12. If it is not installed, the launcher gives a clear message; send
that message for help. Do not change pinned package versions to work around errors
without checking the experiment environment.

## Six sessions (600 rounds total)

| Order | Game | Mode | Instructions |
|---|---|---|---|
| 1 | Rock-Paper-Scissors | Normal play | Choose freely and try to win for 100 rounds. |
| 2 | Odds and Evens | Normal play | Choose freely and try to win for 100 rounds. |
| 3 | Penalty Shootout | Normal play | Shoot naturally and try to score for 100 rounds. |
| 4 | Rock-Paper-Scissors | Strategy change | Choose a manual pattern/preference; deliberately change it at round 51. |
| 5 | Odds and Evens | Strategy change | Choose a manual pattern/preference; deliberately change it at round 51. |
| 6 | Penalty Shootout | Strategy change | Change your shooting pattern/preference at round 51. |

Do not automate clicks or use a random-number generator. There is no desired win
rate. Losing, winning, or inconsistent play are all valid observations. Do not
repeat a session merely because you dislike its results. Finish the normal
sessions before the deliberate strategy-change sessions so the instructions for
controlled play have less influence on the natural-play data.

RPS follows ordinary rules. In Odds and Evens, you own ODD and the computer owns
EVEN. Each chooses 1 or 2 fingers; the parity of the sum decides the winner.
The screen labels two buttons: 2 fingers (even), 1 finger (odd).

A session lasts 100 rounds. The first 30 are random warm-up. Then the opponent
uses logistic regression trained on prior rounds only. Each computer move is
committed on the server before the browser sends your current move. The UI does
not receive that hidden move until you select. It uses a single-use round token
to reject duplicate submissions. Refit frequency and features match config.py.

In Penalty Shootout you are the striker and AI is the goalkeeper. Directions are
left, centre, and right from your viewpoint. A matching dive saves the shot;
otherwise you score. There are no draws. This shares three-class prediction
with RPS, but uses a different outcome rule; it is not a new learning algorithm.

## Save and send the data

The server saves every choice immediately to `data/personal/human_<session>.csv`.
Click **Download gameplay CSV** after all six sessions, then upload the downloaded
`human_gameplay.csv` to our conversation. Do not edit, remove, or invent rows.
If interrupted, earlier rows remain saved. A new session starts fresh; partial
sessions can be labeled and excluded transparently during analysis. The exported
file includes all saved sessions; the progress checklist counts only completed
100-round sessions. Avoid opening multiple sessions simultaneously.

Logs include a random session identifier, game, instructions, model seed, round,
phase, your move, committed AI prediction/action, result, and UTC timestamp.
They contain no name, email, microphone, camera, or device identifier. You may
remove timestamps when making a public research copy, documenting that step.
Keep the original private file for checking. Personal logs are gitignored by default.
Do not add other people's data without their agreement and a sharing plan.

## What the data can and cannot establish

This is one-person exploratory data, not a population study. The controlled
strategy-change sessions must not be described as spontaneous human behavior.
Six short sessions are too small for strong generalization claims. We will use
chronological evaluation and keep selection separate from final testing.

The human responds to one live logistic opponent. Replaying other algorithms on
the same recorded choices estimates prediction/counter performance on that fixed
sequence; it does not show how you would have behaved against each other algorithm.
This counterfactual limitation must appear in the report.

## Final assignment checklist

- Three games, clear question, baseline and meaningful comparison.
- Separate development/validation and final evaluation sessions.
- Metrics, adaptation analysis, unsuccessful attempts, and honest limitations.
- Bundled sample: `python main.py` completes within 5 minutes on CPU-only Linux.
- `python main.py --full` if report results use a different larger experiment.
- Actual metrics, figures, configuration, and reproducibility checks committed.
- Root `report.md`: 2,500–3,500 words, 150–250-word abstract, references, AI disclosure.
- README, pinned requirements, config.py, data/sample, src, results, .gitignore.
- Fresh-clone clean-environment test and readable GitHub report.
- Final Dropbox: repository URL + full commit SHA by Dec. 7, 11:59 PM Eastern.

Keep using https://github.com/Hariharaa13/eas510-project2-hsenthil . Do not erase
its milestone history. This package has not been pushed to GitHub. Read report.md and SUBMIT.md
for the completed analysis and final upload steps.

## AI assistance

ChatGPT/Codex implemented this collection interface and its tests. Automated test
clicks used a temporary directory and are not included as human observations.
Actual participant gameplay must come from the student. The final package includes a sanitized copy of the student's 700 recorded choices, separate from all synthetic testing data.

## If you already played in the earlier package

Keep those original logs. With the server stopped, copy the old
`data/personal/human_*.csv` files into the same folder in this package, then
restart. Previously completed sessions will be counted. Do not repeat sessions
just to obtain better results. If you already finished controlled sessions
before collecting natural penalty play, document that order in the report.
