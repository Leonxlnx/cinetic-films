"""Conservative UTC creative window. Excludes entire heavy-work tickets.

Run from the shared workstation using the project root's .venv python.
The log contains only this project's own elapsed times. If there are idle
spans outside queue tickets, add them to "rest" in UTC before relying on
this count. No automation or waiting, only a design-time audit.
"""
from machine import *
import json
from datetime import datetime as Date,timezone,timedelta as Delta

start=Date.fromisoformat('2026-12-13T02:23:15+00:00')
rest=[]
def when(ts):return ts.strftime('%H:%M:%S')
def show(until=None):
    now=until or Date.now(timezone.utc)
    paths=P.parent.parent/'work'/'queue'
    jobs={}
    if (paths/'records.jsonl').is_file():
        for row in (paths/'records.jsonl').read_text(encoding="utf-8-sig").splitlines():
            if '"perplexity"' not in row:continue
            rec=json.loads(row)
            if rec['name']!='perplexity' or rec['event']!='exit':continue
            begin=Date.fromtimestamp(int(rec['id'].split('-')[0])/1e9,timezone.utc)
            end=Date.fromisoformat(rec['utc'])
            if end>=start and begin<now:jobs[str(begin)]=(max(start,begin),min(end,now))
    for job in paths.glob('*.job'):
        try:
            t=json.loads(job.read_text(encoding="utf-8"))
            if t['name']!='perplexity':continue
            begin=Date.fromisoformat(t['start'])
            if begin>=start and begin<now:jobs[str(begin)]=(max(start,begin),now)
        except (OSError,ValueError):pass
    total=Delta()
    ranges=sorted(list(jobs.values())+rest)
    for begin,end in ranges:
        print(when(begin),' to ',when(end),str(end-begin).split('.')[0])
        total+=end-begin
    print('UTC now',now.isoformat(timespec='seconds'))
    print('gross',str(now-start).split('.')[0],'fully excluded',str(total).split('.')[0],'net',str(now-start-total).split('.')[0])
    print('three hours floor without further exclusions',when(start+Delta(hours=3)+total))
if __name__=="__main__":
    show(Date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else None)
