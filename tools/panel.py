"""Read-only, bounded workspace explorer. All command effects come from real Bash."""
from pathlib import Path
import fnmatch
import hashlib
import json
import os
import re
import shlex
import stat
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parent.parent
PRACTICE = ROOT / 'cviceni'
CACHE = Path.home() / '.cache' / 'bio-explorer' / hashlib.sha256(os.fsencode(ROOT)).hexdigest()[:16]
LIMIT = 1500
SKIP_RECURSE = {'.git', '__pycache__', 'node_modules', '.venv', 'venv'}
ALLOWED = {'ls','pwd','cd','cd..','mkdir','rmdir','mv','cp','rm','touch','cat','grep','wc','head','tail','chmod','history','mafft','for','./mafft.sh','conda','echo','clear'}

def absolute(p, cwd=ROOT):
    return os.path.abspath(os.path.join(os.fspath(cwd), os.path.expanduser(os.fspath(p))))

def within(p, base=ROOT):
    try:
        return os.path.commonpath([os.fspath(base), p]) == os.fspath(base)
    except ValueError:
        return False

def cache_file(session, name):
    key = hashlib.sha256(str(session).encode()).hexdigest()[:24]
    return CACHE / (key + '-' + name + '.json')

def read_cache(session, name, default):
    try:
        return json.loads(cache_file(session,name).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default

def write_cache(session, name, data):
    CACHE.mkdir(parents=True, mode=0o700, exist_ok=True)
    target=cache_file(session,name)
    tmp=target.with_name(target.name+'.'+uuid.uuid4().hex)
    try:
        with os.fdopen(os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf-8') as f:
            json.dump(data,f,ensure_ascii=True,separators=(',',':'))
        os.replace(tmp,target)
    finally:
        try: tmp.unlink()
        except FileNotFoundError: pass

def entry(p):
    try:
        s=os.lstat(p)
        mode=s.st_mode
        kind='link' if stat.S_ISLNK(mode) else 'dir' if stat.S_ISDIR(mode) else 'file' if stat.S_ISREG(mode) else 'other'
        return {'path':p,'name':os.path.basename(p) or '/', 'type':kind,
                'size':s.st_size,'mode':stat.filemode(mode),'executable':bool(mode & stat.S_IXUSR),
                'mtime':s.st_mtime_ns,'id':f'{s.st_dev}:{s.st_ino}'}
    except OSError:
        return None

def listing(p):
    rows=[]
    try:
        with os.scandir(p) as it:
            for d in it:
                n=entry(d.path)
                if n is not None: rows.append(n)
    except OSError:
        pass
    rows.sort(key=lambda x:(x['type']!='dir', x['name'].casefold(),x['name']))
    return {'path':p,'entries':rows[:LIMIT],'total':len(rows),'truncated':len(rows)>LIMIT}

def snapshot(cwd):
    # Complete small teaching repo; outside it, only the current directory and its parent.
    out={}
    budget=LIMIT
    def walk(p,depth):
        nonlocal budget
        n=entry(p)
        if not n or budget<=0: return
        if p not in out:
            out[p]=n; budget-=1
        if n['type']!='dir' or depth<=0 or n['name'] in SKIP_RECURSE: return
        for c in listing(p)['entries']:
            if budget<=0: break
            if c['name'].startswith('.trainer'): continue
            walk(c['path'],depth-1)
    walk(str(ROOT),9)
    # Always include the actual current directory, even if recursive budget ran out.
    for p in (cwd,os.path.dirname(cwd)):
        for n in [entry(p),*listing(p)['entries']]:
            if n: out[n['path']]=n
    return out

def changes(before, after):
    added={p:n for p,n in after.items() if p not in before or n['id']!=before[p]['id']}
    removed={p:n for p,n in before.items() if p not in after or n['id']!=after[p]['id']}
    # Changes due solely to moving the observation scope outside the repo are not file operations.
    moved=[]
    for p,n in sorted(list(added.items()),key=lambda x:x[0].count('/')):
        if p not in added: continue
        candidates=[q for q,m in removed.items() if m['id']==n['id'] and m['type']==n['type']]
        if len(candidates)!=1: continue
        q=candidates[0]; moved.append({'from':q,'to':p,'type':n['type']})
        added.pop(p);removed.pop(q)
        if n['type']=='dir':
            for child in list(added):
                if child.startswith(p+'/'):
                    old=q+child[len(p):]
                    if old in removed and removed[old]['id']==added[child]['id']:
                        added.pop(child);removed.pop(old)
    modified=[p for p,n in after.items() if p in before and n['type']!='dir' and any(n[k]!=before[p][k] for k in ('id','size','mtime','mode'))]
    return {'added':list(added),'removed':list(removed),'moved':moved,'modified':modified}

def tokenize(command):
    # Retain distinction between a quoted ">" and shell redirection.
    raw=re.findall(r"""(?:'[^']*'|"[^"]*"|\\.|[^\s|><;&'"\\])+|[|><;&]+""",command)
    out=[]
    for t in raw:
        if t[0] in '|><;&': out.append((t,True,False))
        else:
            try: value=shlex.split(t)[0]
            except (ValueError,IndexError): continue
            out.append((value,False,t.startswith(("'",'"'))))
    return out

def expand(token,cwd,index):
    value,_,quoted=token
    if not value or '$' in value: return []
    p=absolute(value,cwd)
    if not quoted and any(x in value for x in '*?['):
        # Match each path component separately: '*' must not cross a slash.
        pp=p.split('/')
        def matches(q):
            qq=q.split('/')
            return len(pp)==len(qq) and all((not b.startswith('.') or a.startswith('.')) and fnmatch.fnmatchcase(b,a) for a,b in zip(pp,qq))
        return sorted(q for q in index if matches(q))
    return [p]

def operation(command,status,before,after,old,new):
    tokens=tokenize(command)
    kind=tokens[0][0] if tokens else ''
    d=changes(old,new)
    # Navigation and read-only commands must never imply mass deletion on scope changes.
    if kind not in {'mkdir','rmdir','mv','cp','rm','touch','chmod','cat','history','mafft','for','./mafft.sh','echo'}:
        d={'added':[],'removed':[],'moved':[],'modified':[]}
    if not command or kind not in ALLOWED: 
        return {'id':uuid.uuid4().hex,'kind':'','command':'','status':status,'before':before,'cwd':after,'targets':[],'outputs':[],'scan':[],'diff':{'added':[],'removed':[],'moved':[],'modified':[]}}
    segments=[[]]; outputs=[]; i=0
    while i<len(tokens):
        t,is_op,_=tokens[i]
        if is_op and t in ('>','>>','<') and i+1<len(tokens):
            if t=='<': segments[-1].append(tokens[i+1])
            else: outputs.extend(expand(tokens[i+1],before,new))
            i+=2;continue
        if is_op and t=='|': segments.append([])
        else: segments[-1].append(tokens[i])
        i+=1
    targets=[];scan=[]
    for seg in segments:
        if not seg:continue
        cmd=seg[0][0]
        args=[x for x in seg[1:] if not x[1] and not x[0].startswith('-')]
        if cmd in ('grep','chmod'): args=args[1:]
        if cmd in ('head','tail') and args and args[0][0].isdigit():args=args[1:]
        if cmd in ('mv','cp') and len(args)>=2:
            dest=expand(args[-1],before,new)
            outputs.extend(dest);args=args[:-1]
        if cmd=='ls':
            dirs=[p for a in args for p in expand(a,before,new)] if args else [before]
            for p in dirs:
                if (new.get(p) or entry(p) or {}).get('type')=='dir':
                    scan.append(p)
                    hidden=any(a[0]=='--all' or a[0]=='--almost-all' or (a[0].startswith('-') and not a[0].startswith('--') and any(c in a[0][1:] for c in 'aA')) for a in seg[1:])
                    targets.extend(e['path'] for e in listing(p)['entries'] if hidden or not e['name'].startswith('.'))
                else:targets.append(p)
        elif cmd in ('cat','grep','wc','head','tail','mafft','rm','mkdir','rmdir','mv','cp','touch','chmod'):
            targets.extend(p for a in args for p in expand(a,before,old if cmd in ('mv','rm','rmdir') else new))
        elif cmd=='./mafft.sh':
            targets.extend(p for p in old if os.path.dirname(p)==before and p.endswith('.fas'))
    if kind in ('cd','pwd'): targets=[after]
    if kind=='for':
        targets=[p for p in old if os.path.dirname(p)==before and p.endswith('.fas')]
    if kind=='mv':
        # The observed inode-based move is authoritative, including wildcards after files disappeared.
        targets.extend(m['from'] for m in d['moved']);outputs.extend(m['to'] for m in d['moved'])
    if kind in ('mkdir','touch','cp','mafft','for','./mafft.sh','history','cat','echo'):
        outputs.extend(d['added']);outputs.extend(d['modified'])
    if kind in ('rm','rmdir'):targets.extend(d['removed'])
    # Do not expose shell secrets or arbitrary commands in the panel. Only exercise command names are tracked.
    return {'id':uuid.uuid4().hex,'kind':kind,'command':command[:4096],'status':status,'before':before,'cwd':after,
            'targets':list(dict.fromkeys(targets))[:LIMIT],'outputs':list(dict.fromkeys(outputs))[:LIMIT],
            'scan':list(dict.fromkeys(scan))[:30],'diff':d}

def record(session,status,before,after,command):
    before=absolute(before);after=absolute(after)
    old=read_cache(session,'snapshot',{})
    new=snapshot(after)
    if not old:old=new
    event=operation(command,status,before,after,old,new)
    write_cache(session,'snapshot',new)
    write_cache(session,'state',{'cwd':after,'operation':event})

def state(session='main', browse=None):
    data=read_cache(session,'state',{})
    cwd=data.get('cwd',str(PRACTICE if PRACTICE.is_dir() else ROOT))
    op=data.get('operation')
    focus=absolute(browse) if browse else cwd
    # A click may browse any directory displayed by the local terminal, never execute a command.
    paths={cwd,focus,os.path.dirname(cwd),os.path.dirname(focus),str(ROOT)}
    if op:
        paths.update(op.get('scan',[]))
        for p in [*op.get('targets',[])[:20],*op.get('outputs',[])[:20]]:
            paths.add(os.path.dirname(p))
            if os.path.isdir(p) and not os.path.islink(p): paths.add(p)
    folders={p:listing(p) for p in sorted(paths) if os.path.isdir(p)}
    return {'version':4,'session':session,'root':str(ROOT),'cwd':cwd,'focus':focus,'operation':op,'folders':folders}

def preview(p):
    p=absolute(p)
    # Reading content is confined to regular, non-symlink files in the training repository.
    if not within(p) or not within(os.path.realpath(p)) or os.path.islink(p):
        return {'path':p,'text':'','available':False}
    n=entry(p)
    if not n or n['type']!='file' or any(x.startswith('.trainer') for x in Path(p).parts) or '.git' in Path(p).parts:
        return {'path':p,'text':'','available':False}
    try:
        with open(p,'rb') as f:raw=f.read(16001)
        if b'\x00' in raw:return {'path':p,'text':'','available':False}
        text=raw[:16000].decode('utf-8','replace')
        return {'path':p,'text':text,'available':True,'truncated':len(raw)>16000}
    except OSError:return {'path':p,'text':'','available':False}

if __name__=='__main__':
    action=sys.argv[1]
    if action=='record':record(sys.argv[2],int(sys.argv[3]),*sys.argv[4:7])
    elif action=='state':print(json.dumps(state(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else None),ensure_ascii=True))
    elif action=='preview':print(json.dumps(preview(sys.argv[2]),ensure_ascii=True))
