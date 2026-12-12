"""Describe the last completed exercise command; never execute or replay it."""
from pathlib import Path
import sys, json, time, uuid, shlex, glob, os, re

root = Path(__file__).resolve().parent.parent
practice = root / 'cviceni'
status, before, after, command = sys.argv[1:5]
status = int(status)
def relative(p):
    try:
        # Keep names in the exercise tree; do not follow links outside it.
        p = Path(os.path.abspath(p))
        r = p.relative_to(practice)
        return '' if str(r) == '.' else r.as_posix()
    except ValueError:
        return None

try:
    # Keep quoted ">" distinct from shell redirection.
    raw_tokens = re.findall(r"""(?:'[^']*'|"[^"]*"|\\.|[^\s|><;&'"\\])+|[|><;&]+""", command)
    tokens = [((shlex.split(t) or [''])[0], False) if t[0] not in '|><;&' else (t, True) for t in raw_tokens]
except ValueError:
    tokens = []
if not tokens:
    sys.exit(0)
kind = tokens[0][0]
allowed = {'ls','pwd','cd','cd..','mkdir','rmdir','mv','cp','rm','touch','cat','grep','wc','head','tail','chmod','history','mafft','for','./mafft.sh','conda','echo','clear'}
if kind not in allowed:
    sys.exit(0)
# Split redirection and pipeline syntax without evaluating shell expressions.
sources, outputs, segment = [], [], []
segments=[]
i=0
while i<len(tokens):
    t, operator=tokens[i]
    if operator and t in ('>','>>','<'):
        if i+1<len(tokens):
            if t=='<': segment.append(tokens[i+1][0])
            else: outputs.append(tokens[i+1][0])
        i+=2
        continue
    if operator and t=='|':
        segments.append(segment); segment=[]
    else: segment.append(t)
    i+=1
segments.append(segment)
def args_for(seg):
    if not seg: return []
    cmd=seg[0]
    args=[x for x in seg[1:] if not x.startswith('-')]
    if cmd=='grep': return args[1:]
    if cmd=='chmod': return args[1:]
    if cmd in ('cat','wc','ls','head','tail','mafft','rm','mkdir','rmdir','mv','cp','touch','chmod'): return args
    if cmd=='./mafft.sh': return ['*.fas']
    return []
def expand(arg):
    if arg in ('','>','|',';') or '$' in arg or arg.startswith('~'): return []
    p=os.path.join(before,arg)
    paths=glob.glob(p) if glob.has_magic(arg) else [p]
    return [r for x in paths if (r:=relative(x)) is not None]
for seg in segments:
    for arg in args_for(seg):
        sources.extend(expand(arg))
if kind=='ls' and not sources:
    r=relative(before)
    if r is not None: sources=[r]
if kind in ('cd','pwd','cd..'):
    r=relative(after)
    if r is not None: sources=[r]
targets=list(dict.fromkeys(sources))[:100]
outputs=list(dict.fromkeys(r for arg in outputs for r in expand(arg)))[:100]
event={'id':uuid.uuid4().hex,'at':time.time(),'status':status,'before':relative(before),'cwd':relative(after),'absolute':after,'kind':kind,'command':command[:4096],'targets':targets,'outputs':outputs}
# Only the latest event is needed; no persistent command log is published.
tmp=root/('.trainer-operation.'+str(os.getpid()))
tmp.write_text(json.dumps(event,ensure_ascii=False),encoding='utf-8')
os.replace(tmp,root/'.trainer-operation')
