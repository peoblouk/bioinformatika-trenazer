from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, stat
from collections import deque
ROOT=Path(__file__).resolve().parent.parent
PRACTICE=ROOT/'cviceni'
def tree(p, depth=0):
    if p.is_symlink(): return {'name':p.name,'type':'link'}
    if p.is_dir():
        children=sorted((x for x in p.iterdir() if not x.name.startswith('.')),key=lambda x:(not x.is_dir(),x.name))[:100] if depth<8 else []
        return {'name':p.name,'type':'dir','children':[tree(x,depth+1) for x in children]}
    s=p.stat(); out={'name':p.name,'type':'file','size':s.st_size,'executable':bool(s.st_mode & stat.S_IXUSR)}
    if p.is_file() and p.suffix in ('.fas','.fasta','.aln','.txt','.sh') and s.st_size<100000:
        raw=p.read_text(errors='replace'); out.update({'preview':raw[:5000],'lines':raw.count('\n'),'headers':sum(x.startswith('>') for x in raw.splitlines())})
    return out
class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.send_response(200); self.end_headers()
    def do_GET(self):
        if self.path=='/api/tree':
            try: body=json.dumps(tree(PRACTICE),ensure_ascii=False).encode() if PRACTICE.exists() else b'{}'
            except OSError: body=b'{}'
            mime='application/json'
        elif self.path=='/api/events':
            events=[]
            try:
                with (ROOT/'.trainer-events.jsonl').open(encoding='utf-8') as f:
                    for line in deque(f,maxlen=250):
                        try: events.append(json.loads(line))
                        except ValueError: pass
            except FileNotFoundError: pass
            body=json.dumps(events,ensure_ascii=False).encode(); mime='application/json'
        elif self.path=='/': body=(ROOT/'tools/panel.html').read_bytes(); mime='text/html; charset=utf-8'
        else: self.send_error(404); return
        self.send_response(200); self.send_header('Content-Type',mime); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
if __name__=='__main__': ThreadingHTTPServer(('0.0.0.0',8765),Handler).serve_forever()
