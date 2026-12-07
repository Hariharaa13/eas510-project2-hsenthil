SEED = 510
PREDICTOR_SEED_OFFSET = 1000000
GAMES = {'rps': 3, 'odds_evens': 2, 'penalty': 3}
STRATEGIES = ('random', 'biased', 'cycle', 'switch')
SESSIONS_PER_STRATEGY = 3
ROUNDS = 300
WARMUP = 30
LAGS = 3
FREQUENCY_WINDOW = 10
TRAIN_WINDOW = 100
RETRAIN_EVERY = 10
LOGISTIC_C = 1.0
TREE_MAX_DEPTH = 4
METHODS = ('random', 'frequency', 'logistic', 'tree')

# Final protocol: fixed before evaluating new validation/test sequences.
FINAL_SPLITS = {'validation': (710510, 2), 'test': (910510, 3)}
FINAL_VARIANTS = {
    'random': ('random', 100),
    'frequency': ('frequency', 100),
    'logistic100': ('logistic', 100),
    'tree100': ('tree', 100),
    'logistic30': ('logistic', 30),
}
SELECTION_CANDIDATES = ('logistic100', 'logistic30')
