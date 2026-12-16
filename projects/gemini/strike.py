"""Editorial score landmarks in the final picture and in the cue list.

The current arrangement aims each selected onset at the nearest whole frame.
Earlier rhythmic sketches are accepted for comparison.
"""
import math,json,sys,hashlib
from pathlib import Path
from timing import *
D=Path(__file__).resolve().parent
def smooth(a,b,t):
    t=min(1.,max(.0,(t-a)/(b-a)))
    return t*t*(3.-2.*t)
def crossing(x,outgoing):
    # Solve the central staff line used by the concert-to-text wipe.
    origin=TYPE-.652 if not outgoing else ANSWER-.519
    end=TYPE-.026 if not outgoing else ANSWER-.021
    lo,hi=origin,end
    for _ in range(32):
        at=.5*(lo+hi)
        phase=smooth(origin,end,at)
        clock=at-ORDER_IN if outgoing else min(-.1,at-TYPE)
        edge=1920.*(1.27*phase-.63+.043*math.sin(math.pi*phase)*math.sin(-.679*clock))
        if edge<x:lo=at
        else:hi=at
    return .5*(lo+hi)
def fold(x,start):
    sheet=x/1920.+.5
    delay=.635*sheet+.235*smooth(.204,.35,sheet)+.13*smooth(.65,.801,sheet)
    return ORDER_IN+start+.531*delay+.441*.5
def landmarks():
    for label,time in (
        ('Send the prompt',PRESS),('Click Export to Sheets',EXPORT),
        ('Open Sheets',OPEN),('Select the earliest show',CHOOSE)):
        yield 'click',label,time,True
    for i in range(3):
        for j in range(4):
            center=FLIP+.255+.092*i+.047*j+.039*math.sin(math.pi+i*1.89)+.557*.5
            yield 'edge-on strip','Turn '+str(i+1)+' · strip '+str(j+1),center,True
    for label,time in (
        ('The first poster opens',.871),('Loop answers on the minor third',1.664),
        ('Kick 1',3.067+.387),('Kick 2',3.067+1.214),('Kick 3',3.067+1.902),
        ('HUSH catches',5.921+.418),('FM settles on the upper C',5.921+1.116)):
        yield 'poster impulse',label,time,False
    for k,x in enumerate((-656.,-2.,648.)):
        yield 'input seam','Time, name, stage in plain text '+str(k+1),crossing(x,False),False
        yield 'answer seam','Turn down each column '+str(k+1),crossing(x,True),False
        for j,name in enumerate(('KICK SUN','HUSH FM')):
            label=name+' · '+('time','name','stage')[k]+' crosses'
            yield 'row midpoint',label,fold(x,LIFT[j]),False
        # A diagonal accent from the first hour through the second name to
        # the last stage. The printed lettering reaches the three columns.
        center=28.912+.051*k+.271+.376*((k-1)*598.+894.)/1788.
        yield 'print wave','Print the data under '+chr(65+k),center,False
def check(cues):
    by_name={q['action']:q for q in cues}
    old='Time, act and stage · KICK SUN1' in by_name
    if old:
        for name in ('KICK SUN','HUSH FM'):
            for k,tag in enumerate(('time','name','stage')):
                by_name[name+' · '+tag+' crosses']=by_name['Time, act and stage · '+name+str(k+1)]
    result=[]
    for group,action,time,exact in landmarks():
        f=by_name[action]['frame']
        reference=FPS*time
        lag=round(f-reference,3)
        exact=exact or not old
        if exact and f!=round(reference):raise AssertionError(action+' missed picture contact')
        result.append(dict(group=group,action=action,exact=exact,quantized=f,optical=round(reference,3),difference_frames=lag))
    return sorted(result,key=lambda q:q['optical'])
def audit(source,dst):
    raw=source.read_bytes()
    checks=check(json.loads(raw))
    log=dict(source=source.name,sha256=hashlib.sha256(raw).hexdigest(),
        interpretation='Positive differences follow the optical center. The final arrangement hits each listed target within half a frame.',
        contacts=checks)
    dst.write_text(json.dumps(log,indent=2,ensure_ascii=False)+'\n','utf8')
    for item in checks:
        print(f"{item['group']:17} {item['optical']:8.2f} {item['quantized']:4d} {item['difference_frames']:6.2f}  {item['action']}")
if __name__=='__main__':
    source=D/(sys.argv[1] if len(sys.argv)>1 else 'cues.json')
    where=D/'cache'/(source.stem+'-strikes.json')
    audit(source,where)

