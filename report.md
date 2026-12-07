# Can AI Learn My Next Move?
## Adaptive rivals in Rock-Paper-Scissors, Odds and Evens, and Penalty Shootout

Hariharaa Sudan Senthil Murugan · hsenthil · EAS 510 · Final investigation

## Abstract

This project investigates whether short histories of player choices support useful next-move prediction across three simple games, and whether reducing the training window improves adaptation after behavior changes. A local interface collected 700 manually played rounds from one participant, including an intentional repeated session. An original simulator supplied 7,200 validation rounds and 10,800 separately seeded test rounds spanning random, biased, cyclic, and switching behavior. Random prediction and recent-frequency prediction were compared with logistic regression, a decision tree, and a shorter-window logistic variant. Every prediction used only earlier moves. Validation selected the 30-example logistic window, which achieved 72.92% macro accuracy on the synthetic test, compared with 38.91% for random prediction and 50.37% for frequency prediction. However, the original 100-example logistic window achieved a slightly higher 73.02%, so shortening memory was not a universal improvement. On exploratory human replay, the selected variant achieved 60.71% in Rock-Paper-Scissors, 52.14% in Odds and Evens, and 41.43% in Penalty Shootout. Synthetic pattern learning was strong; evidence for general human predictability was much weaker. The human sequences were previously inspected, collected against one live opponent, and came from one participant. They therefore support an exploratory case study, not an independent population-level test or a causal comparison of live opponents.

## 1. Question and scope

The question is: can a lightweight opponent exploit recent choice patterns in simple games, and does shorter training memory help when those patterns change? A useful answer requires more than a playable interface or a high score. It requires a reference opponent, consistent scoring conditions, a sequence-aware evaluation, and examples where the proposed improvement fails. The investigation therefore combines controlled simulated behavior with a small human case study.

The original proposal concerned Rock-Paper-Scissors. Instructor feedback requested another children's game, suggesting Odds and Evens and emphasizing binary prediction, human biases, and adaptation. The implementation includes that game and adds a simplified Penalty Shootout. The latter is a three-button direction game, not a physical football simulation. It expands the interactions while keeping the same research question and prediction machinery. Three games alone do not constitute three independent methodological contributions.

In Rock-Paper-Scissors, the opponent predicts rock, paper, or scissors and chooses the counter. In Odds and Evens, the participant owns odd totals and the opponent owns even totals; each chooses one or two fingers. In Penalty Shootout, the participant selects left, centre, or right, and the goalkeeper predicts the direction. Matching directions produce a save; different directions produce a goal. Prediction accuracy is consequently comparable as a classification quantity, although chance levels and game payoffs differ.

## 2. Background and motivation

A player's overall move frequencies need not reveal the order in which moves occur. An evenly distributed repeating sequence can be easy to predict, while an equally distributed independent random sequence is not. This distinction motivates comparing a frequency baseline with classifiers that use recent ordered choices. A second distinction concerns stability: the best model for a persistent preference may retain old information too long after the preference changes.

Wang, Xu, and Zhou [1] studied conditional responses and population-level cycling in repeated Rock-Paper-Scissors. Their work motivates examining temporal behavior rather than assuming each choice is independent. This project does not reproduce their participant experiment, matching protocol, or conditional-response model. It studies a smaller engineering question using one person's recorded choices and explicitly specified synthetic generators. Their findings are background, not evidence that the present participant must exhibit the same behavior.

Logistic regression and decision trees provide standard classification alternatives [2,3]. Logistic regression offers a regularized decision function; a shallow tree can represent rules involving combinations of recent moves. The source code uses their library implementations rather than claiming new algorithms. The independent investigation consists of game integration, data collection, sequential replay, a training-window comparison, and interpretation of the resulting successes and failures.

## 3. Data and collection

### 3.1 Human observations

The participant manually played seven complete 100-round sessions. Each observation is one selected move, with a session identifier, game, protocol, round number, model seed, logged prediction, committed opponent action, and outcome. There are two Rock-Paper-Scissors sessions, three Odds and Evens sessions, and two Penalty Shootout sessions. Every game has natural-play and deliberate strategy-change conditions. Odds and Evens has two strategy-change sessions; the participant explicitly confirmed that the repetition was intentional. Both are retained rather than selecting whichever produces a preferred result.

Natural-play instructions asked the participant to choose freely and try to win. Controlled sessions instructed a change of preference or pattern at round 51. These labels describe the instructions, not independently verified psychological states. The app cannot prove that an intended change occurred or quantify the participant's intent. The recorded order interleaved conditions across games rather than completing every natural session first, so exposure to the strategy-change instructions could influence later play.

The live opponent was the original logistic model with a 100-example training window. The server committed each action before receiving the current player choice, and the browser received the hidden action only after submitting its choice. Single-use round tokens prevented a repeated request from counting twice. These safeguards address accidental leakage and duplicate submission, not independent certification of participant behavior.

The original upload contained 700 rows and the processed copy still contains 700. Checks found complete ordered rounds, valid move codes, consistent session metadata, correct outcomes, and correct switch-phase labels. All 700 original predictions were reproduced exactly using the logged seeds and past histories. No observations were imputed, removed, or replaced. The first 30 rounds of each session remain in the dataset as warm-up history but are excluded from scored comparisons, leaving 490 scored human decisions per method.

The dataset is participant-supplied project gameplay rather than a scraped or third-party licensed dataset. The distributed copy removes timestamps and replaces random session identifiers with H01–H07. It contains no names, contact details, or device identifiers. The original upload is not committed; its SHA-256 fingerprint and transformation description are recorded in `data/sample/provenance.json`. This is a minimal project research copy, not a claim of broad permission to collect or release other people's data.

### 3.2 Synthetic observations

The original simulator produces four explicitly artificial behaviors. Random players choose independently and uniformly. Biased players choose class zero with probability 0.8 and spread the remaining probability over other classes. Cyclic players repeatedly advance through the available classes. Switching players change their preferred class from zero to one at round 151 while retaining the same 0.8 preference strength. Synthetic data should be understood as controlled diagnostics rather than realistic replicas of human reasoning.

There are two validation sessions and three test sessions for every game–behavior pair, each lasting 300 rounds. This gives 24 validation sessions containing 7,200 rows and 36 test sessions containing 10,800 rows. After 30 warm-up rounds per session, evaluation uses 6,480 validation decisions and 9,720 test decisions per method. No rows were removed during validation of the files. Data-generation seeds differ between partitions and from the earlier milestone experiment. The deterministic cycle ignores random seeds: two cycle trajectories repeat exactly across validation and test within each game. These are positive controls, not independent novel sequences. Other behavior families share their generating rules across partitions, so success tests transfer within specified behaviors rather than generalization to unseen strategies.

All 18,700 final input rows are small enough to bundle. The runnable sample is therefore the entire final experiment, including the exploratory human data; a separate larger-data mode is unnecessary. Older milestone files are retained under `milestone/` as historical evidence and do not supply final metrics.

## 4. Methodology and evaluation

### 4.1 Features and models

For a game with k choices, features concatenate one-hot encodings of the last three moves with the proportions of each move in the last ten choices. The resulting vector has 4k dimensions: twelve for Rock-Paper-Scissors and Penalty Shootout, and eight for Odds and Evens. One-hot encoding avoids implying that class numbers have a meaningful distance. Every feature is already bounded between zero and one, so no fitted scaling, imputation, or dimensionality reduction is used.

Five configurations are evaluated. Random prediction samples uniformly from legal choices. Frequency prediction chooses the most common move among the last 100 observations, resolving ties toward the smallest code. Logistic100 uses logistic regression with C=1, maximum 300 solver iterations, and up to 100 training examples. Tree100 uses a decision tree capped at depth four with the same training window. Logistic30 changes only the logistic training window to 30 examples. Model features and refitting cadence remain unchanged, making the memory comparison interpretable.

For both classifiers, training examples pair a historical feature vector with the subsequent observed move. Refitting occurs every ten rounds after warm-up. Each training target is strictly earlier than the decision currently being scored. If the available targets contain only one class, the system uses the past-frequency fallback rather than fitting an invalid classifier. The earliest fits can contain fewer examples than the configured maximum because three previous choices are required to form a feature vector.

### 4.2 Sequential validation and selection

Each session starts with an empty history and a fresh model. At every round, the model predicts, the code scores the prediction, and only then is the actual move added to history. Earlier scored observations may train later predictions: this is an online predict-then-observe protocol, not a single frozen classifier tested against an entire future block. It matches an opponent that learns during play while preventing access to the current or later target.

The final split settings and two logistic-window candidates were fixed before evaluating the newly seeded validation and test sessions. The selection rule chooses the logistic variant with the higher validation macro accuracy; ties prefer the original 100-example window. The test set is evaluated after this choice is written to `selection.json`. Both variants remain visible in the test comparison to show whether the validation advantage transfers, but the selected model is not changed after seeing test outcomes. Avoiding test-driven selection follows the general leakage guidance in [4].

The human file had already been inspected and summarized before this final comparison was designed. It is therefore explicitly exploratory. Calling its latter rounds an untouched final test would overstate independence. No human scores determine the selected training window. More human data collected after fixing the comparison would be required for a prospective replication.

### 4.3 Metrics and weighting

Prediction accuracy is the primary metric, with higher values better. Uniform guessing has expected accuracy one third for the three-choice games and one half for Odds and Evens. The aggregate chance reference across games is therefore approximately 38.89%, not 33.33% for every task. Actual finite random-baseline scores can depart from their expectations.

The code also saves opponent win rate, draw rate, and net score, defined as wins minus losses divided by scored rounds. Under these particular counter rules, a correct prediction always yields an opponent win. An incorrect Rock-Paper-Scissors prediction can produce a draw or loss, while an incorrect goalkeeper or parity prediction loses. Accuracy therefore equals opponent win rate here, but net score distinguishes their payoff structures.

Within each game and protocol, session metrics are averaged first. Protocol means are then averaged within each game, and game means form the overall result. Thus the two intentional Odds and Evens switch sessions share that condition's weight rather than giving it twice the influence. This explains why the final weighted live-opponent parity accuracy is 48.57%, slightly different from the earlier pooled 48.1% preview. Neither number is fabricated; they answer different aggregation questions.

Session standard deviations are saved where repeated sessions exist. A zero placeholder for a single session is not evidence of zero uncertainty. No significance test or narrow confidence interval is claimed: the small number of sessions and serial dependence make round-level independence assumptions inappropriate. Detailed records make the modest size of the evidence visible.

## 5. Results

### 5.1 Validation and held-out synthetic comparison

Validation macro accuracy was 74.58% for Logistic100 and 74.72% for Logistic30. The 0.14 percentage-point difference selected Logistic30, but its small size already suggested caution. On the held-out synthetic test, Logistic30 reached 72.92%, slightly below Logistic100's 73.02%. Selection was retained as specified; the unfavorable comparison was not hidden.

| Method | RPS accuracy | Odds/Evens accuracy | Penalty accuracy | Macro accuracy |
|---|---:|---:|---:|---:|
| Random baseline | 33.70% | 50.46% | 32.56% | 38.91% |
| Frequency baseline | 45.40% | 61.02% | 44.69% | 50.37% |
| Logistic100 | 72.50% | 74.91% | 71.67% | 73.02% |
| Tree100 | 69.32% | 74.23% | 69.01% | 70.85% |
| Logistic30, validation-selected | 72.01% | 75.62% | 71.14% | 72.92% |

Table 1: held-out synthetic test, equal protocol and game weights; higher accuracy is better. Values are rounded from `results/sample/game_metrics.csv` and `summary.csv`.

![Held-out synthetic prediction accuracy for five methods across three games; dashed lines show uniform chance levels.](results/sample/test_comparison.png)

Behavior-level results explain the large average gain. Across games, all three classifiers achieved 100% on deterministic cycles. Frequency prediction reached only 17.20% there, showing that a recent majority can be misleading when order carries the useful information. Against uniform random behavior, Logistic30 achieved 38.89% macro accuracy, essentially the aggregate chance reference. The models did not discover predictable information that was absent by construction.

For stationary biased behavior, frequency prediction reached 79.38%, compared with 78.35% for Logistic30. More complex temporal features were unnecessary for a stable dominant class. For switching behavior, Logistic100 reached 74.53%, Logistic30 74.44%, and frequency prediction 66.50%. The classifiers helped relative to the simple baseline, but the shorter window did not improve the whole-session switching average.

### 5.2 Adaptation diagnostics

Adaptation is examined through fixed 20-round windows: rounds 131–150 before the synthetic switch, 151–170 immediately after, and 181–200 later. These descriptive windows were not used to select the model. Every plotted point combines three test sessions for one game, so it represents 60 scored predictions rather than a large independent population sample.

![Accuracy before, immediately after, and later after the synthetic preference switch, comparing frequency and two logistic windows.](results/sample/adaptation.png)

In Odds and Evens, Logistic30's immediate post-switch accuracy was 41.67%, versus 25.00% for Logistic100, supporting faster local recovery in that condition. In Rock-Paper-Scissors, the corresponding figures were 45.00% and 41.67%. In Penalty Shootout, however, the shorter window reached 40.00%, below the longer window's 41.67%. Later-window Logistic30 accuracy recovered above 81% in all three games. A shorter memory can reduce contamination by old preferences, but it also reduces the amount of training evidence. The observed tradeoff supports conditional usefulness, not a universal adaptation advantage.

### 5.3 Human exploratory replay

| Method | RPS accuracy | Odds/Evens accuracy | Penalty accuracy | Macro accuracy |
|---|---:|---:|---:|---:|
| Random baseline | 25.00% | 46.79% | 32.86% | 34.88% |
| Frequency baseline | 30.00% | 44.64% | 22.14% | 32.26% |
| Logistic100, original live opponent | 65.00% | 48.57% | 35.00% | 49.52% |
| Tree100 | 62.86% | 55.71% | 42.86% | 53.81% |
| Logistic30, validation-selected | 60.71% | 52.14% | 41.43% | 51.43% |

Table 2: recorded human sequences, equal protocol and game weights, warm-up excluded. Alternative opponents are offline replays, not additional live experiments.

![Exploratory human replay comparison, showing stronger pattern exploitation in RPS and weaker results in the other games.](results/sample/human_comparison.png)

Tree100 had the largest descriptive human macro score, but this does not justify retroactively selecting it using these previously inspected observations. The original live logistic model performed best in RPS. Its natural-play accuracy was 58.57%, compared with 71.43% in the controlled session. Logistic30 reached 55.71% and 65.71%, respectively. The controlled pattern was more exploitable in this small example, but that is not evidence that ordinary human play is equally predictable.

Human adaptation was also inconsistent. During the RPS controlled session, Logistic30 rose from 25% in rounds 31–50 to 55% in rounds 51–70 and 100% in rounds 81–100. The corresponding Odds and Evens averages were 70%, 42.5%, and 52.5%, combining its two repeated controlled sessions. Penalty values were 35%, 40%, and 60%. These trajectories illustrate different observed behaviors; they do not establish a common recovery time.

![Human confusion matrices for the validation-selected model; rows are actual choices and columns are predicted choices.](results/sample/human_confusions.png)

The confusion counts preserve the kinds of classification errors instead of reporting only totals. Codes are rock/paper/scissors = 0/1/2, even/odd = 0/1, and left/centre/right = 0/1/2. All human sessions, including the intentional repeat, remain individually traceable in `session_metrics.csv` and the per-round `predictions.csv`.

## 6. Interpretation, limitations, and reproducibility

The main finding is that ordered recent choices contain useful information for some patterns, while persistent frequencies suffice for others. The cycle experiment separates these cases cleanly. The negative-control random sessions are equally important: strong cycle performance would be unconvincing if the system also appeared to predict independent random choices perfectly. An earlier milestone issue involving overlapping random streams motivated separate player and predictor seed namespaces; the current tests explicitly guard against such accidental agreement.

The proposed shorter-memory refinement had mixed outcomes. It slightly improved validation, failed to improve overall synthetic test accuracy, and helped some immediate post-switch windows. That combination is a substantive unsuccessful improvement, not a reason to delete the comparison. It shows that an adaptation claim depends on the measurement interval and the balance between stale information and limited sample size.

The human evidence has substantial limits. One participant cannot represent human players generally. Session order was not randomized, natural and instructed play differ, and deliberate changes may make sequences unusually structured. Repeated observations from one person are not independent participants. The recorded opponent also influences the player's subsequent choices. Replaying a different algorithm on the same fixed sequence measures prediction on that sequence; it cannot establish how the person would have reacted to that alternative opponent in live play.

Synthetic test sessions are held out at the session and seed level, but their behavior families were intentionally designed and remain shared with validation. The benchmark provides controlled evidence about specified patterns, not broad intelligence. Even the uniformly random baseline has finite-sample noise. No claim of statistical superiority follows from small differences such as 73.02% versus 72.92%, and the charts should not be interpreted as confidence intervals.

Reproduction starts with pinned dependencies and `python main.py`. The program loads the bundled files, validates records, constructs past-only features, fits actual models, selects the window on validation, evaluates the test and exploratory human sequences, and regenerates the evidence. It does not merely print saved scores. Both the full report experiment and the default runnable sample use these same data and configuration. No network connection, paid API, GPU, or credentials are needed after installation.

The first final run took 45.752 seconds on CPU Linux with Python 3.12.16. Machine-specific timing can change; the separate verification record reports the clean-environment check. Model and input settings, software versions, runtime, and input hashes are saved in `manifest.json`. Tests cover game rules, past-only prediction, disjoint synthetic seed partitions, deterministic generation, duplicate-round rejection, collection behavior, and validation-only selection. These checks support implementation reliability without proving the study's broader scientific claims.

Future work should collect new sessions after freezing the analysis, recruit more consenting participants, randomize opponent and game order, and compare real interactions rather than only counterfactual replays. A wider set of changing strategies would test whether the observed adaptation effect transfers. These are next steps, not experiments claimed to have been completed here.

## 7. Conclusion

Recent-history classifiers substantially improved prediction over random and frequency baselines on the specified synthetic benchmark, chiefly by learning ordered patterns. The validation-selected short-window logistic model achieved 72.92% synthetic test macro accuracy and 51.43% exploratory human macro accuracy. Shorter memory helped some local adaptation windows but did not improve the overall synthetic test score. The defensible conclusion is that simple adaptive rivals can exploit particular choice patterns, while their benefit depends on behavior, evaluation protocol, and available history. The single-participant replay evidence does not establish general human predictability.

## References

[1] Wang, Z., Xu, B., and Zhou, H.-J. (2014). *Social cycling and conditional responses in the Rock-Paper-Scissors game*. Scientific Reports, 4, 5830. https://arxiv.org/abs/1404.5199 . DOI: 10.1038/srep05830.

[2] Scikit-learn developers. *LogisticRegression*, version 1.8 documentation. https://scikit-learn.org/1.8/modules/generated/sklearn.linear_model.LogisticRegression.html .

[3] Scikit-learn developers. *DecisionTreeClassifier*, version 1.8 documentation. https://scikit-learn.org/1.8/modules/generated/sklearn.tree.DecisionTreeClassifier.html .

[4] Scikit-learn developers. *Common pitfalls and recommended practices*, version 1.8 documentation. https://scikit-learn.org/1.8/common_pitfalls.html .

[5] Project data: participant-supplied manual gameplay, processed as `data/sample/human.csv`; original seeded simulator in `src/final_experiment.py`. Provenance and input hashes accompany the repository. No external human dataset was used.

## Contributions and AI Assistance

This is an individual project. Hariharaa Sudan supplied the project direction, selected the game scope, manually collected the uploaded gameplay, and confirmed that the extra Odds and Evens session was intentional. ChatGPT/OpenAI Codex assisted with topic development, implementation of the models, interface, data checks, tests, experimental pipeline, graphs, documentation, and this report draft. The executable comparisons were actually run in the assistant's CPU environment; their numeric outputs are included. Automated checks replayed all 700 logged predictions, tested game outcomes and leakage safeguards, and regenerated the experimental results. AI-generated testing data were kept separate from the participant observations. Standard scikit-learn models were used with attribution; no third-party game implementation was copied. The student must review the report and code before submission and be able to explain them; this disclosure does not claim that review has already occurred.
