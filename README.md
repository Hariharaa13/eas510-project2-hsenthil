# Can AI Learn My Next Move?

**Hariharaa Sudan Senthil Murugan · hsenthil · EAS 510**

Adaptive prediction in Rock-Paper-Scissors, Odds and Evens, and Penalty Shootout.
Read the [official final report](report.md), [verification record](VERIFICATION.md),
and [development log](DEVELOPMENT.md).

The project compares random and frequency baselines with logistic regression,
a depth-four decision tree, and a shorter logistic training window. Predictions
use only past choices. The final experiment includes separately seeded synthetic
validation/test sessions and an explicitly exploratory one-participant case study.

## Run the complete experiment

Tested on **Python 3.12.16, Linux x86_64**, CPU only. Python 3.12 is recommended.
No extra system packages are needed when installing available Python wheels.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell environment setup:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` instead of
`python` in both commands. The browser launcher is optional, not required to grade
the experiment. Keep the downloaded CSV files out of version control until
sanitized. The committed research copy is already stripped of timestamps.

The default sample **is the complete final experiment**; there is no separate
`--full` mode and no external data download. After setup, all execution is offline,
with no credentials, APIs, paid services or GPU. It performs real fitting and
sequential evaluation. The first final run took about 46 seconds; allow roughly
1–2 minutes on a comparable CPU. See VERIFICATION.md for clean-run memory/time.

## Expected results and files

Results are overwritten in `results/sample/`. The validation choice should be
`logistic30` (74.7222% validation macro accuracy versus 74.5833% for logistic100).

| Method | Synthetic test macro accuracy | Human exploratory macro accuracy |
|---|---:|---:|
| Random | 38.9095% | 34.8810% |
| Frequency | 50.3704% | 32.2619% |
| Logistic100 | 73.0247% | 49.5238% |
| Tree100 | 70.8539% | 53.8095% |
| Logistic30 (selected) | 72.9218% | 51.4286% |

The mean gives equal weight to games and protocols, after averaging sessions within
a protocol. The intentional extra parity session is retained without overweighting
that condition. Human results are exploratory, not an untouched final test.
The human player faced logistic100 live; other human results are offline replay.

- [Selection](results/sample/selection.json): validation-only choice.
- [Session metrics](results/sample/session_metrics.csv), [condition summaries](results/sample/summary.csv), and [game metrics](results/sample/game_metrics.csv).
- [Per-round predictions](results/sample/predictions.csv): every scored decision.
- [Adaptation metrics](results/sample/adaptation.csv): fixed switch windows.
- [Manifest](results/sample/manifest.json): configuration, input hashes, versions and timing.
- Four PNG figures and human confusion counts used in the report.

Pinned-environment deterministic metrics should agree within `1e-12`; the clean
reproduction checker verifies CSV contents. Timing and platform text naturally
vary. Different library/BLAS environments can change borderline classifications;
if that happens, record versions and investigate rather than silently rounding
away a change. Same-machine checks do not guarantee bit-for-bit identity everywhere.

## Data and permissions

`data/sample/synthetic_final.csv` contains 18,000 original simulated observations:
7,200 validation and 10,800 test. Each split includes three games and four behavior
families. Seeds and counts are configured in config.py. `data/sample/human.csv`
contains all 700 participant-supplied manual gameplay observations, seven sessions
from one student. No rows were removed. Timestamps were removed and session IDs
replaced with H01–H07; the raw private upload is not bundled. See
[data provenance](data/sample/provenance.json). No third-party dataset is used.
Do not assume this permits collecting or publishing other people's gameplay.

All data are small and bundled; no sampling or reduced model separates the runnable
example from the report. `data/sample/moves.csv` is the earlier milestone data and
is not used by the final default pipeline. Historical results in `milestone/` are
not final evidence. Report conclusions must be read with the stated one-person,
fixed-sequence and shared-simulator-family limitations.

Regenerate the synthetic data deterministically and run again:

```bash
python main.py --generate-data
```

This never regenerates or overwrites human observations.

## Optional play and tests

```bash
python main.py --ui
python main.py --play penalty --method logistic
python -m unittest discover -s tests -v
```

The local interface opens at http://127.0.0.1:8765 and saves new gameplay under
`data/personal/` (ignored by Git). Its live opponent retains the original
100-example logistic window, matching the collected study. It does not silently
switch to the validation-selected replay model. [Collection instructions](COLLECTION.md)
explain rules and data handling. The three games do not need to be played again
to run the bundled experiment.

## Layout and submission

- `main.py`: one experiment/UI entry point.
- `config.py`: seeds, feature settings, split settings, model variants.
- `src/final_experiment.py`: data generation, validation, fitting, evaluation and figures.
- `src/models.py`: features, predictors and game outcomes.
- `src/webgame.py`, `web/`: local collection interface.
- `tests/`: 14 checks, including rules, chronological features and validation selection.
- `report.md`: official report; references and AI disclosure included.
- `milestone/`: prior work retained as history.

Use the existing repository: https://github.com/Hariharaa13/eas510-project2-hsenthil .
The final Dropbox submission is the repository URL and **full SHA of the pushed
commit**, not this ZIP. Read [SUBMIT.md](SUBMIT.md) for the final checks.
