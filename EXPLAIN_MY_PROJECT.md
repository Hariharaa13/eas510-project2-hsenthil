# Explain the project in your own words

Read the code and report before submitting; these notes are a study aid.

**Question:** Can recent move history help an AI predict a player's next choice,
and does remembering fewer examples help after behavior changes?

**My data:** I supplied 700 manually played rounds across three games. One
Odds and Evens strategy-change session was intentionally repeated. The repository
also contains 18,000 clearly labeled simulated rounds for controlled comparison.

**Features:** Three previous moves, each one-hot encoded, plus each move's
frequency in the previous ten rounds. The current move is never a feature.

**Baselines:** A uniformly random guess and the most frequent choice in the
previous 100 rounds. They show whether a learned model adds useful information.

**Models:** Logistic regression and a depth-four decision tree. The refinement
compares logistic models remembering at most 100 or 30 training examples.

**Why not shuffle rounds?** Future choices must not influence earlier predictions.
Every round is predicted and scored before its observed move becomes history.

**Selection:** Separate synthetic validation sessions selected the 30-example
window. Separate synthetic test sessions evaluated that choice. Deterministic
cycles are repeated positive controls; the random/biased/switch data use distinct
seeds. Human data were already inspected and are described as exploratory.

**Main result:** The selected model's synthetic test macro accuracy was 72.92%,
versus 38.91% for random guessing. It did not beat the 100-example model overall
(73.02%). The shorter window is not universally better.

**Human result:** Selected-model accuracy was 60.71% RPS, 52.14% Odds/Evens,
and 41.43% Penalty. These are game/condition averages, not evidence about all people.

**Important limitation:** I played against one live opponent. Replaying other
opponents on the same saved choices does not show how I would react to them live.

**Why three games?** The professor requested another game. Odds/Evens supplies a
binary task; Penalty supplies a different payoff interaction. The third game uses
the same three-class learning machinery as RPS, not a new algorithm.

**Honest unsuccessful attempt:** Shorter training memory won validation very
slightly but lost overall synthetic test accuracy; local adaptation effects varied.

**AI assistance:** ChatGPT/Codex substantially assisted implementation, experiments,
checks, graphs and report writing. I supplied the gameplay and must understand,
review and take responsibility for what I submit.
