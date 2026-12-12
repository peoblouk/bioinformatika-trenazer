from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import stat

ROOT = Path(__file__).resolve().parent.parent
PRACTICE = ROOT / 'cviceni'
STATE = ROOT / '.trainer-cwd'
OPERATION = ROOT / '.trainer-operation'
VERSION = 3

def tree(p, depth=0):
    try:
        if p.is_symlink():
            return {'name': p.name, 'type': 'link'}
        if p.is_dir():
            children = sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.casefold()))[:200] if depth < 8 else []
            return {'name': p.name, 'type': 'dir', 'children': [n for c in children if (n := tree(c, depth+1)) is not None]}
        s = p.stat()
        if not stat.S_ISREG(s.st_mode):
            return {'name': p.name, 'type': 'other'}
        n = {'name': p.name, 'type': 'file', 'size': s.st_size, 'executable': bool(s.st_mode & stat.S_IXUSR), 'modified': s.st_mtime_ns, 'identity': f'{s.st_dev}:{s.st_ino}'}
        if p.suffix.lower() in ('.fas','.fasta','.aln','.txt','.sh','.md','.csv','.tsv','.json','.py') and s.st_size <= 100000:
            raw = p.read_text(errors='replace')
            n.update(preview=raw[:12000], lines=len(raw.splitlines()), headers=sum(x.startswith('>') for x in raw.splitlines()), truncated=len(raw)>12000)
        return n
    except OSError:
        return None

def state():
    cwd = PRACTICE
    try:
        cwd = Path(STATE.read_text().rstrip('\n')).resolve()
    except (OSError, ValueError):
        pass
    try:
        rel = cwd.relative_to(PRACTICE.resolve()).as_posix()
        relative = '' if rel == '.' else rel
    except ValueError:
        relative = None
    operation = None
    try:
        operation = json.loads(OPERATION.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        pass
    return {'version': VERSION, 'cwd': relative, 'absolute': str(cwd), 'outside': relative is None, 'tree': tree(PRACTICE), 'operation': operation}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split('?',1)[0]
        if path == '/api/state':
            body = json.dumps(state(), ensure_ascii=False).encode()
            mime = 'application/json; charset=utf-8'
        elif path == '/':
            body = (ROOT / 'tools/panel.html').read_bytes()
            mime = 'text/html; charset=utf-8'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, fmt, *args):
        if not self.path.startswith('/api/state'):
            super().log_message(fmt, *args)

if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0',8765), Handler).serve_forever()
