from pathlib import Path
import sys, json, time, uuid
root=Path(__file__).resolve().parent.parent
status,before,after,command=sys.argv[1:5]
# Only practice commands are retained locally; never send anything to an external service.
event={'id':uuid.uuid4().hex,'at':time.time(),'status':int(status),'before':before,'cwd':after,'command':command[:4096]}
with (root/'.trainer-events.jsonl').open('a',encoding='utf-8') as f:
    f.write(json.dumps(event,ensure_ascii=False)+'\n')
