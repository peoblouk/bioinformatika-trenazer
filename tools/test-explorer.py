"""Regression test: real Bash and real filesystem in an isolated temporary directory."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys

source = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix='bio-explorer-test-') as tmp:
    root = Path(tmp)/'repo'
    (root/'tools').mkdir(parents=True)
    (root/'cviceni').mkdir()
    home=Path(tmp)/'home';home.mkdir();(home/'.bashrc').touch()
    for name in ('panel.py','trainer.bashrc'):
        shutil.copy(source/'tools'/name,root/'tools'/name)
    for name in ('atp6.fas','cox1.fas','nad1.fas','mafft.sh'):
        shutil.copy(source/'seed'/name,root/'cviceni'/name)
    (root/'README.md').write_text('# Test\n')
    (root/'seed').mkdir()
    (root/'cviceni'/'.hidden').write_text('hidden')
    env=dict(os.environ,HOME=str(home),BIO_EXPLORER_SESSION='test',TERM='dumb',PS1='',PROMPT_COMMAND='')
    env.pop('BASH_ENV',None)
    commands=[
      'ls','cd ..','ls','pwd','cd cviceni','mkdir project_folder',
      'mv *.fas project_folder','cd project_folder','ls -lha',
      'cat atp6.fas','cat *.fas > all.fasta','grep ">" all.fasta',
      'cat *.fas | grep -c ">"','cp atp6.fas copy.fas','mv copy.fas renamed.fas',
      'rm renamed.fas','cd ..','ls -a','cd ..','cat README.md',
      'cd ..','ls','cd repo','ls','cd cviceni','cd..'
    ]
    state_cmd=f'python3 {root}/tools/panel.py state test'
    script='\n'.join(c+'\n'+state_cmd for c in commands)+'\nexit\n'
    proc=subprocess.run(['bash','--noprofile','--rcfile',str(root/'tools/trainer.bashrc'),'-i'],input=script,text=True,cwd=root/'cviceni',env=env,capture_output=True,timeout=90)
    events=[]
    for line in proc.stdout.splitlines():
        try:
            s=json.loads(line)
            if isinstance(s,dict) and s.get('version')==4:events.append(s)
        except ValueError:pass
    assert len(events)==len(commands),(len(events),len(commands),proc.stdout[-4000:],proc.stderr[-4000:])
    for command,event in zip(commands,events):
        assert event['operation']['command']==command,(command,event['operation'])
    def op(i):return events[i]['operation']
    cv=str(root/'cviceni');project=cv+'/project_folder'
    assert events[1]['cwd']==str(root) and op(2)['scan']==[str(root)]
    assert str(root/'README.md') in op(2)['targets']
    assert events[4]['cwd']==cv
    assert project in op(5)['diff']['added']
    assert len(op(6)['diff']['moved'])==3,op(6)
    assert set(m['to'] for m in op(6)['diff']['moved'])=={project+'/'+x for x in ('atp6.fas','cox1.fas','nad1.fas')}
    assert op(8)['scan']==[project]
    assert op(9)['targets']==[project+'/atp6.fas']
    assert op(10)['outputs']==[project+'/all.fasta']
    assert op(11)['targets']==[project+'/all.fasta'] and not op(11)['outputs']
    assert len(op(12)['targets'])==3 and not op(12)['outputs']
    assert project+'/copy.fas' in op(13)['diff']['added']
    assert op(14)['diff']['moved'][0]['to']==project+'/renamed.fas'
    assert project+'/renamed.fas' in op(15)['diff']['removed']
    assert cv+'/.hidden' in op(17)['targets']
    assert op(19)['targets']==[str(root/'README.md')]
    assert events[20]['cwd']==str(root.parent) and op(21)['scan']==[str(root.parent)]
    assert events[22]['cwd']==str(root)
    assert op(25)['status']!=0 and events[25]['cwd']==cv
    result=json.loads(subprocess.check_output(['python3',str(root/'tools/panel.py'),'preview',project+'/atp6.fas'],text=True,env=env))
    assert result['available'] and '>vzorek_A_atp6' in result['text']
    if '--json' in sys.argv:
        print(json.dumps({'events':events,'preview':result},ensure_ascii=True))
    else:
        print('PASS: 26 real Bash commands, navigation, glob move, redirection, grep, copy, rename, delete, outside repo and preview.')
