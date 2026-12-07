# Can AI Learn My Next Move?
## Rock-Paper-Scissors, Odds and Evens, and Penalty Shootout

**Three-game collection update:** A local browser interface now saves real gameplay. Read [COLLECTION.md](COLLECTION.md) and run `python main.py --ui`. Human data and the final experiments/report are still pending. The results below remain the November milestone results.
**Hariharaa Sudan Senthil Murugan | UBIT: hsenthil | EAS 510**

**Milestone snapshot, November 23, 2026. This is not the final submission.**
[Working investigation report](report.md) | [Development log](DEVELOPMENT.md)

The instructor requested a second game, so Odds and Evens is included.
Question: can short-history classifiers exploit predictable move patterns, and
how do they behave after the simulated player changes strategy?

The original milestone included two terminal games, generated development data, two
baselines, two classifiers, and genuine preliminary results. No human gameplay
has been collected for the reported analysis. No final held-out evaluation or
hyperparameter selection has been completed.

## Setup and run (Python 3.12)
Tested with Python 3.12.14 on Linux. Use Python 3.12 to avoid package incompatibility.

Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```
If activation is blocked, use `.\.venv\Scripts\python.exe` in place of `python` below.

Linux/macOS:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
```
Then, from the project folder:
```bash
python -m pip install -r requirements.txt
python main.py
```
The default command loads the bundled CSV, checks it, builds past-only features,
fits models, evaluates predictions, prints metrics, and saves files under
`results/sample/`. No downloads, accounts, credentials, API, GPU, or network are
needed after installing dependencies. It does not simply replay stored results.
The entire current development dataset is small and bundled, so no separate
`--full` mode is currently required or implemented.

## Play either game
```bash
python main.py --play rps
python main.py --play odds_evens
```
Enter the displayed numeric choices; `q` exits. The default opponent is a decision
tree; use `--method logistic`, `--method random`, or `--method frequency` to change it.
The AI commits before the input prompt. First 30 rounds are warm-up. Personal
logs are written to `data/personal/`, excluded by `.gitignore`, and are not used by
the default synthetic experiment. These games currently use a terminal, not a GUI.

### Game rules
RPS: 0 = rock, 1 = paper, 2 = scissors; the AI counters its predicted player move.
Odds/Evens: each player chooses 1 or 2 fingers, represented as parity 1 (odd) or
0 (even). AI owns an EVEN sum; the human owns an ODD sum. The model predicts the
human's parity; choosing the same parity makes the sum even. This is binary
classification, not an arbitrary prediction of the sum after seeing both hands.
There are no draws in Odds/Evens. Neither game sees the current player choice
before selecting its action.

## Preliminary results
AI win rate, higher is better; mean over three sessions per player type:

| Game | Player | Random | Frequency | Logistic | Tree |
|---|---|---:|---:|---:|---:|
| RPS | random | 34.0% | 33.6% | 32.1% | 33.1% |
| RPS | biased | 31.7% | 80.0% | 80.0% | 76.4% |
| RPS | cycle | 33.0% | 3.0% | 100.0% | 100.0% |
| RPS | switch | 32.5% | 66.2% | 74.4% | 67.7% |
| Odds/Evens | random | 48.5% | 49.3% | 49.6% | 52.5% |
| Odds/Evens | biased | 48.0% | 80.6% | 80.5% | 77.4% |
| Odds/Evens | cycle | 51.0% | 45.7% | 100.0% | 100.0% |
| Odds/Evens | switch | 49.5% | 67.3% | 75.1% | 72.2% |

![Preliminary synthetic win rates, grouped by game and player strategy](results/sample/comparison.png)

These are development results on deliberately simple simulations. Perfect cycle
performance does not establish strong performance against humans. The frequency
baseline is weak on balanced cycles because of deterministic tie breaking and
window/period alignment. On independent biased moves it matches or beats the ML
models. This is useful evidence that more complexity is not always beneficial.

## Data and evaluation
`data/sample/moves.csv` contains 7,200 rows: 2 games x 4 strategies x 3 sessions x
300 rounds. All data are generated in `src/data.py` for this project and may be
redistributed with it. No third-party dataset or private records are included.
There is one row per player choice. All rows pass validation; zero are removed.

- Random: independent uniform moves.
- Biased: 80% preferred move; remaining probability equally spread.
- Cycle: deterministic cycling over all moves, with session-dependent phase.
- Switch: preferred move changes at round index 150 (the 151st round).

All methods see the same sequences. The first 30 rounds are excluded from metrics.
Each method is reset between sessions. For every later round, the algorithm
predicts from earlier choices, scores against the current choice, and then adds
that choice to history. This is an online predict-then-update development
experiment, not a random train/test split. Retraining uses at most 100 recent
labeled examples, every 10 rounds. Features use the last three choices (one-hot)
and past-ten-round move proportions. Fixed settings are in `config.py`.
Generator seeds and opponent seeds are disjoint. No hyperparameter tuning has
been performed; final experiments will use new sessions after settings are frozen.

## Evidence and expected outputs
- [Summary means and session standard deviations](results/sample/summary.csv)
- [Per-session metrics](results/sample/session_metrics.csv)
- [Per-round predictions and outcomes](results/sample/rounds.csv)
- [Confusion matrices: rows actual, columns predicted](results/sample/confusion_matrices.json)
- [Configuration, environment, data audit, and runtime](results/sample/manifest.json)

There are 24 sessions, 270 scored rounds per session per method, and 25,920 saved
prediction rows across all four methods. Accuracy equals win rate here because
both counter policies win exactly when the player move was predicted correctly;
these are not two independent measures. RPS additionally reports draw/loss rates.
All methods report net score = win rate minus loss rate.

With the pinned environment and seeds, numeric CSV outputs should reproduce
exactly on the tested machine. For other platforms, allow absolute rate variation
up to 0.005 as a diagnostic tolerance; investigate larger differences. Runtime
and platform metadata are not expected to match. The benchmark is small enough
for CPU-only use with 8 GB RAM; see `VERIFICATION.md` for measured runtime/memory.

## Tests and regeneration
```bash
python -m unittest discover -s tests -v
python main.py --generate-data
```
Regeneration deterministically overwrites the sample CSV and reruns the pipeline.
Tests cover game rules, feature values, single-class fallback, future-data
invariance, random-stream separation, and learnability of the synthetic cycle.

## What remains
Collect and label personal gameplay separately; choose model/window settings on
development data; reserve new independent sessions for final evaluation; inspect
adaptation before/after strategy changes; optionally add a button interface; finish
the 2,500-3,500-word final `report.md`; test a fresh GitHub clone; submit its URL
and final SHA by December 7. Maintain real development commits going forward.

## AI assistance
ChatGPT/Codex assisted with code, tests, execution, debugging, documentation, and
the milestone PDF. The current results were actually computed in the assistant's
execution environment. The student still needs to run the package locally,
review the code, and be able to explain the experiments. See the disclosure in
`report.md`. This package does not claim the student already completed that review.

## Three-game collection update

Penalty Shootout is now included: player shoots left/centre/right, AI commits
a dive before the shot, a match is a save and otherwise a goal. Six sessions
of 100 rounds cover normal play then deliberate strategy change for all three
games. See COLLECTION.md. Earlier milestone results/report remain historical
two-game development evidence. No real gameplay has been supplied yet.
Penalty uses three-class prediction like RPS; variety alone is not methodological
depth. Final analysis still needs baseline comparisons and adaptation tests.
