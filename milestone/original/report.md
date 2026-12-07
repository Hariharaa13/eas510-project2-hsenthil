# Can AI Learn My Next Move?
**Hariharaa Sudan Senthil Murugan | hsenthil | EAS 510**

> Interim working report, November 23, 2026. This is NOT the final 2,500-3,500-word report.

## Question and scope
Can classifiers use short histories to predict an opponent's next choice in
Rock-Paper-Scissors and Odds and Evens? Do they outperform simple random and
frequency baselines on predictable simulations, and what happens when a preferred
move changes? Odds and Evens was added in response to instructor feedback.

## Background
Wang, Xu, and Zhou [1] studied conditional responses in repeated RPS. Their study
motivates investigating patterns, but this project is not a replication and its
current synthetic data cannot establish human behavioral effects. Logistic
regression [2] and decision trees [3] provide linear and nonlinear classification
comparisons. No external example project was copied; code was generated with AI
assistance and uses standard library estimators.

## Data
The bundled data are 7,200 synthetic player choices across 24 development sessions.
Each game has four player types and three 300-round sessions per type. The
strategies are uniform independent, 80%-biased independent, deterministic cycle,
and a bias that switches after 150 rounds. The RPS target has three classes;
the Odds/Evens target is the parity of the player's choice. There are no missing
values, invalid moves, duplicate rounds, or removed observations. The dataset
has no demographic or personal information and no downloaded source. Generator
code and seeds are included. The bundled sample is the entire current development
experiment. Human data and final evaluation sessions have not been collected.

## Methods and evaluation
Features consist of one-hot encodings of the previous three player choices and
move proportions over the previous ten rounds. No current or future choice enters
a feature. Logistic regression uses C=1; the tree has maximum depth 4. These are
initial fixed choices, not optimized settings. Random predictions and a rolling
100-round most-frequent-move predictor are the baselines. Ties favor the lowest
class. All methods see identical player sequences, restart per session, and use
separate random streams from the data generator.

The first 30 rounds are warm-up and are not scored. For each subsequent round,
the model predicts, chooses its counter, scores the actual outcome, and only then
receives the new example. Learning models refit every ten rounds using at most
100 preceding examples. This online evaluation lets past evaluation rounds become
training data for later rounds; it never permits the current target into its own
prediction. It estimates adaptation within a session, not cold-start generalization
to unseen people. No held-out final evaluation claim is made.

Win/draw/loss rates and net score assess gameplay; confusion matrices describe
prediction errors. Accuracy equals win rate under the chosen counter actions.
Means and sample standard deviations are computed across three sessions, not
by treating temporally related rounds as independent observations.

## Preliminary results
All values below were computed by running `python main.py`; they are not targets.
Mean AI win rates, higher is better:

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

![Development win rates with session standard deviations](results/sample/comparison.png)

The complete numbers are in [summary.csv](results/sample/summary.csv), with
[session-level evidence](results/sample/session_metrics.csv) and
[round-level predictions](results/sample/rounds.csv). The fixed configuration and
environment are in [manifest.json](results/sample/manifest.json).

## Interpretation and limitations
Both classifiers learn the intentionally simple cycle perfectly after warm-up.
This is a sanity check on learnable structure, not evidence that human behavior
can be predicted perfectly. The frequency baseline performs poorly on cycles:
with RPS, the 100-round window and three-step period tend to favor a previous move
rather than the next one. This artifact deserves discussion rather than a broad
claim of superiority over every non-ML strategy.

On biased independent sequences, history patterns beyond the bias add little;
the frequency baseline matches logistic regression in RPS and slightly exceeds
it in Odds/Evens. The tree performs worse, suggesting unnecessary pattern fitting.
On the switching players, logistic regression is better than frequency in these
preliminary sessions. More seeds and separate before/after analysis are needed
before drawing a strong adaptation conclusion. Results on random players remain
near chance (one-third RPS, one-half Odds/Evens); small deviations are not evidence
of reliable skill against true randomness.

Only three development sessions per condition were used. The simulated players
ignore the AI's actions, unlike people who may react to losses. There is no
human study, no validated generalization result, and no model-selection study.
A terminal demo exists, but a button-based GUI is not yet implemented.

## Debugging and unsuccessful attempt
An initial run accidentally reused a seed for a uniform RPS player and the random
opponent. The identical random streams produced an impossible-looking 100% random
baseline. The streams were separated by an explicit seed offset and the benchmark
was rerun. A regression test now checks that the baseline does not mirror the
player's sequence. Only corrected results are used in this report. This was an
implementation bug, not a successful prediction method.

## Completion plan
1. Nov. 24-27: review and run the code locally, publish the repository, collect
   approximately 300 personal gameplay rounds, and document the exact rules.
2. Nov. 28-Dec. 1: use development sessions to compare history/window settings;
   inspect switching behavior and freeze the selected settings.
3. Dec. 2-4: generate untouched sessions with new seeds for final evaluation;
   increase repetitions and analyze errors, variability, and feature ablations.
4. Dec. 5-7: finish the required final report, improve the demo, check a fresh clone,
   and submit the repository URL and full commit SHA.

## Interim conclusion
The working pipeline can distinguish simple predictable behavior from random
behavior in two games. The strongest current evidence is a reproducible synthetic
sanity check; final claims need independent evaluation and clearer adaptation
analysis. A simple frequency baseline remains competitive when the only signal
is a stationary move preference.

## References
1. Wang, Z., Xu, B., & Zhou, H.-J. (2014). Social cycling and conditional responses
   in the Rock-Paper-Scissors game. Scientific Reports, 4, 5830.
   https://doi.org/10.1038/srep05830
2. Scikit-learn developers. Logistic regression, User Guide.
   https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression
3. Scikit-learn developers. Decision Trees, User Guide.
   https://scikit-learn.org/stable/modules/tree.html

## Contributions and AI Assistance
This is an individual student project. ChatGPT/Codex assisted with implementing
the games, generating synthetic data, designing the experiment, writing tests,
running the benchmark, debugging the seed collision, and drafting documentation
and the interim PDF. The assistant executed these preliminary experiments and
checked game rules, past-only features, single-class handling, and seed independence.
The student selected the project direction and supplied instructor requirements.
Student local execution, code review, and explanation of results are pending at
this snapshot; this section should be updated only after those activities occur.
No human gameplay or completed student validation is claimed.
