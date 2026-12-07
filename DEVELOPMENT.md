# Development log

## November 23, 2026 — initial milestone build
- Added instructor-requested Odds and Evens alongside RPS.
- Implemented synthetic sequence generation, validation, random/frequency baselines,
  logistic regression, decision tree, and predict-before-observe evaluation.
- First run revealed identical random streams in one baseline/player combination.
  Added a separate predictor seed namespace and a regression test; reran experiments.
- Added terminal demos, six core tests, saved CSV/JSON results and a comparison plot.
- Drafted README, interim report, AI disclosure, and a one-page milestone update.

Work was assisted by ChatGPT/Codex and performed in the current session.
No earlier implementation history is claimed. Begin meaningful Git commits with
this snapshot and keep documenting actual changes. GitHub publication and student
local review are pending.

## December 2, 2026 — real-gameplay collection interface
- Preserved the published milestone code and Git history.
- Added local browser games, hidden server-side committed moves, single-use round tokens, per-round CSV logging, and CSV download.
- Defined four 100-round sessions, distinguishing normal play from instructed strategy changes.
- Added tests for commitment, duplicate rejection, valid moves, phase labels, exports, and saved-log recovery.
- No human gameplay has yet been collected; automated checks are isolated from actual logs.
- Final model selection, independent evaluation, adaptation analysis, final report, and GitHub push remain pending.

## Three-game collection update

Penalty Shootout is now included: player shoots left/centre/right, AI commits
a dive before the shot, a match is a save and otherwise a goal. Six sessions
of 100 rounds cover normal play then deliberate strategy change for all three
games. See COLLECTION.md. Earlier milestone results/report remain historical
two-game development evidence. No real gameplay has been supplied yet.
Penalty uses three-class prediction like RPS; variety alone is not methodological
depth. Final analysis still needs baseline comparisons and adaptation tests.

## Final comparison and human evidence

The student supplied 700 manual gameplay rounds and explicitly confirmed the
extra Odds and Evens switch session was intentional. All rows were retained.
The public research copy removes timestamps and replaces random session IDs.
All 700 logged logistic100 predictions replay exactly.

Human aggregates had already been inspected, so this data is labeled exploratory.
The final selection uses separate synthetic validation seeds (710510 base) and
holds out test seeds (910510 base). The proposed shorter logistic window (30
versus 100) won validation by 0.14 percentage points but lost overall synthetic
test accuracy by about 0.10 points. This failure is reported, not retuned away.
Game/protocol macro averaging prevents the extra session from dominating.

Final outputs include original per-round predictions, session metrics, model
selection, adaptation windows and four figures. Earlier milestone documentation
and results were archived, rather than relabeled as final. AI assistance includes
the substantive implementation, execution and writing detailed in report.md.
