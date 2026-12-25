#!/usr/bin/env python3
"""ZzaMorph demo site (limited version of the local site; the full service is at https://nlp.vacorpus.com).
Analyze a Zazaki word, or generate a word form from an analysis string. Needs HFST 3.x (hfst-lookup) on PATH.
Usage: python3 server.py [--hfst-dir ../build] [--port 8765]"""
import argparse, json, os, subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

NETS = ('verbs', 'nouns', 'adj', 'closed')
HERE = os.path.dirname(os.path.abspath(__file__))


def lookup(path, text):
    p = subprocess.run(['hfst-lookup', '-q', path], input=text + '\n', capture_output=True,
                       encoding='utf-8', timeout=120)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or 'hfst-lookup failed')
    out = []
    for line in p.stdout.splitlines():
        f = line.split('\t')
        if len(f) >= 2 and not f[1].endswith('+?') and f[1] not in out:
            out.append(f[1])
    return out


def query(hfst_dir, text, mode, std):
    """mode 'analyze': word -> analyses (inverted networks); 'generate': analysis -> word forms."""
    results = []
    for n in NETS:
        name = 'zza_%s%s%s.hfst' % (n, '_std' if std else '', '_inv' if mode == 'analyze' else '')
        path = os.path.join(hfst_dir, name)
        if os.path.exists(path):
            results += [r for r in lookup(path, text) if r not in results]
    return results


class Handler(BaseHTTPRequestHandler):
    hfst_dir = None

    def send(self, code, body, kind):
        data = body.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', kind + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == '/':
            with open(os.path.join(HERE, 'index.html'), encoding='utf-8') as f:
                return self.send(200, f.read(), 'text/html')
        if u.path not in ('/api/analyze', '/api/generate'):
            return self.send(404, 'Not found', 'text/plain')
        q = parse_qs(u.query)
        text = ' '.join(q.get('q', [''])[0].split())
        if not text or len(text) > 200:
            return self.send(400, json.dumps({'error': 'q must have 1 to 200 characters'}), 'application/json')
        try:
            res = query(self.hfst_dir, text, u.path.rsplit('/', 1)[1], q.get('std', ['0'])[0] == '1')
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as e:
            return self.send(500, json.dumps({'error': str(e)}), 'application/json')
        self.send(200, json.dumps({'input': text, 'results': res}, ensure_ascii=False), 'application/json')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--hfst-dir', default=os.path.join(HERE, '..', 'build'))
    ap.add_argument('--port', type=int, default=8765)
    a = ap.parse_args()
    Handler.hfst_dir = a.hfst_dir
    print('http://127.0.0.1:%d' % a.port)
    ThreadingHTTPServer(('127.0.0.1', a.port), Handler).serve_forever()
