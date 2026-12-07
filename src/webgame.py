"""Local-only game UI with committed moves and durable human gameplay logs.

No external web services, analytics, camera, microphone, or personal identifiers.
ChatGPT/Codex assisted implementation; see COLLECTION.md for the protocol.
"""
import csv
import io
import json
import secrets
import threading
import uuid
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import config as C
from src.models import Rival, counter, outcome

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ['source', 'session_id', 'game', 'protocol', 'method', 'seed', 'round',
          'phase', 'player_move', 'prediction', 'ai_move', 'ai_outcome', 'utc_time']
LABELS = {'rps': ['Rock', 'Paper', 'Scissors'], 'odds_evens': ['2 fingers (even)', '1 finger (odd)'], 'penalty': ['Left', 'Centre', 'Right']}
PLAN = [(game, protocol) for protocol in ('natural', 'switch') for game in C.GAMES]


class Collector:
    def __init__(self, directory=None):
        self.directory = Path(directory) if directory else ROOT / 'data/personal'
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.sessions = {}
        self.rows = []
        # Resume prior local logs without reusing a partially observed AI state.
        for path in sorted(self.directory.glob('human_*.csv')):
            with path.open(newline='', encoding='utf-8') as f:
                for row in csv.DictReader(f):
                    if set(FIELDS).issubset(row) and row['source'] == 'human':
                        self.rows.append(row)

    def progress(self):
        grouped = {}
        for row in self.rows:
            key = (row['session_id'], row['game'], row['protocol'])
            grouped[key] = grouped.get(key, 0) + 1
        counts = [sum(n >= 100 and (g, p) == pair for (_, g, p), n in grouped.items()) for pair in PLAN]
        return {'completed': counts, 'saved_rounds': len(self.rows), 'plan': PLAN}

    def start(self, game, protocol):
        if (game, protocol) not in PLAN:
            raise ValueError('Choose a valid game and protocol.')
        with self.lock:
            session_id = uuid.uuid4().hex
            seed = secrets.randbits(31)
            state = {'id': session_id, 'game': game, 'protocol': protocol, 'seed': seed,
                     'rival': Rival('logistic', C.GAMES[game], seed), 'history': [],
                     'wins': 0, 'losses': 0, 'draws': 0}
            self._commit(state)
            self.sessions[session_id] = state
            return self._public(state)

    def _commit(self, state):
        state['prediction'] = state['rival'].predict(state['history'])
        state['ai_move'] = counter(state['game'], state['prediction'])
        state['token'] = secrets.token_hex(16)

    def _public(self, state):
        # Intentionally omit the committed move/prediction until after selection.
        n = len(state['history'])
        return {'session_id': state['id'], 'game': state['game'], 'protocol': state['protocol'],
                'completed_rounds': n, 'round_token': state['token'], 'done': n >= 100,
                'warmup': n < C.WARMUP, 'switch_now': state['protocol'] == 'switch' and n == 50,
                'wins': state['wins'], 'losses': state['losses'], 'draws': state['draws'],
                'labels': LABELS[state['game']], 'progress': self.progress()}

    def choose(self, session_id, token, move):
        with self.lock:
            if session_id not in self.sessions:
                raise ValueError('Session expired. Start a new session; earlier rounds remain saved.')
            s = self.sessions[session_id]
            if len(s['history']) >= 100:
                raise ValueError('This session is complete.')
            if token != s['token']:
                raise ValueError('This round was already played. Refresh and start a new session if needed.')
            if type(move) is not int or not 0 <= move < C.GAMES[s['game']]:
                raise ValueError('Invalid move.')
            n = len(s['history'])
            result = outcome(s['game'], s['ai_move'], move)
            row = dict(source='human',session_id=session_id,game=s['game'],protocol=s['protocol'],
                       method='logistic',seed=s['seed'],round=n+1,
                       phase='after_switch' if s['protocol']=='switch' and n>=50 else 'initial',
                       player_move=move,prediction=s['prediction'],ai_move=s['ai_move'],
                       ai_outcome=result,utc_time=datetime.now(timezone.utc).isoformat())
            path = self.directory / f'human_{session_id}.csv'
            new = not path.exists()
            with path.open('a', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=FIELDS)
                if new: w.writeheader()
                w.writerow(row)
                f.flush()
            self.rows.append(row)
            s['history'].append(move)
            s[{1:'losses',-1:'wins',0:'draws'}[result]] += 1  # UI scores are human-centric.
            last = {'human': LABELS[s['game']][move], 'ai': LABELS[s['game']][s['ai_move']],
                    'result': ({1:'Saved! AI wins', -1:'Goal! You win'}[result] if s['game']=='penalty' else {1:'AI wins',-1:'You win',0:'Draw'}[result])}
            if len(s['history']) < 100:
                self._commit(s)
            return {**self._public(s), 'last': last}

    def export(self):
        with self.lock:
            buffer = io.StringIO(newline='')
            w = csv.DictWriter(buffer, fieldnames=FIELDS)
            w.writeheader(); w.writerows(self.rows)
            return buffer.getvalue().encode('utf-8')


def serve(port=8765, open_browser=True):
    collector = Collector()
    host = f'127.0.0.1:{port}'
    origin = f'http://{host}'

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def reply(self, status, payload, content_type='application/json'):
            if isinstance(payload, dict): payload = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            if content_type.startswith('text/csv'):
                self.send_header('Content-Disposition', 'attachment; filename="human_gameplay.csv"')
            self.send_header('Content-Length',str(len(payload)))
            self.end_headers();self.wfile.write(payload)
        def allowed(self):
            # Bind to loopback and reject cross-origin writes/DNS-rebinding hosts.
            return self.headers.get('Host') == host
        def do_GET(self):
            if not self.allowed(): return self.reply(403, {'error':'Local access only.'})
            if self.path == '/':
                return self.reply(200, (ROOT/'web/index.html').read_bytes(), 'text/html; charset=utf-8')
            if self.path == '/api/progress':
                with collector.lock: progress=collector.progress()
                return self.reply(200,progress)
            if self.path == '/export.csv':
                return self.reply(200,collector.export(),'text/csv; charset=utf-8')
            return self.reply(404, {'error':'Not found'})
        def do_POST(self):
            if not self.allowed() or self.headers.get('Origin') not in (None,origin):
                return self.reply(403,{'error':'Local access only.'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if length < 1 or length > 4096: raise ValueError('Invalid request size.')
                body=json.loads(self.rfile.read(length))
                if self.path == '/api/start':
                    value=collector.start(body['game'],body['protocol'])
                elif self.path == '/api/choose':
                    value=collector.choose(body['session_id'],body['round_token'],body['move'])
                else: return self.reply(404,{'error':'Not found'})
                return self.reply(200,value)
            except (ValueError,KeyError,TypeError) as error:
                return self.reply(400,{'error':str(error)})
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    print(f'Open {origin} in your browser. Keep this terminal open. Ctrl+C stops the app.')
    print(f'Each round is saved to {collector.directory}. Export all rounds from the browser.')
    if open_browser: webbrowser.open(origin)
    try: server.serve_forever()
    except KeyboardInterrupt: print('\nStopped. Your saved CSV files remain available.')
    finally: server.server_close()
