"""Editorial, optics and player preflight. This path never opens a video encoder."""
from source import *
import story
import layout
import clearance
import pointproof
import pressurecheck
import delivery
import numpy as np
from contextlib import redirect_stdout

def reads(tag):
    observations=readjson('test/positions-'+tag+'.json')
    clock=[]
    used=[]
    for row in story.edit():
        if 'line' not in row:continue
        text=row['line']
        first,last=row['readable'],row['read_until']
        coords=observations[text]
        frames=list(range(first,last))
        missing=[f for f in frames if str(f) not in coords]
        captures=np.asarray([coords[str(f)] for f in frames if str(f) in coords])
        assert len(captures)>0,(row['label'],missing)
        warning=[]
        for f in frames:
            if f in missing:continue
            x,y,w,h,visible,alpha,soft,blur,safe=coords[str(f)]
            if visible<.985 or alpha<.80 or h<41 or safe<26 or blur>5.1 or soft>.07*h:
                warning.append(f)
        motion=np.linalg.norm(np.diff(captures[:,:2],axis=0),axis=1)
        w=dict(first=first,last=last,count=last-first,text=text,role=row['role'],
               ink=float(captures[:,3].min()),area=float(captures[:,4].min()),
               opacity=float(captures[:,5].min()),safe=float(captures[:,8].min()),
               streak=float(captures[:,7].max()),delta=round(float(motion.max()),3),
               missing=missing,check=warning)
        clock.append(w)
        used.extend(frames)
    assert len(set(used))==len(used)
    key=readjson('test/type-'+tag+'.json')
    assert key['overlap']==[]
    doc=dict(lines=clock,frames=len(used),quiet=2700-len(used),simultaneous=key['overlap'])
    exportjson('test/readings-'+tag+'.json',doc)
    return doc

def review():
    args=[sys.executable,'-B',str(STUDIO/'scripts'/'review.py'),
        '--plan','edit.json','--fps','60','--seconds','45']
    data=subprocess.run(args,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    obj=json.loads(data.stdout.decode('utf-8-sig'))
    exportjson('test/plan-review.json',obj)
    assert not obj['questions'],obj['questions']
    return obj

def actual(tag='edition'):
    log=Path('test/'+tag+'-plan.log')
    with log.open('w',encoding='utf8') as file,redirect_stdout(file):
        story.make()
        guard.budget(ROOT,10)
        pointproof.run()
        layout.main(tag)
        guard.budget(ROOT,10)
        clearance.run(tag)
        pressurecheck.measure(tag+'-ride')
        delivery.editorial()
        report=review()
        view=reads(tag)
        delivery.describe()
    print('Design preflight',tag,'scope',len(story.edit()),'beats',len(story.details()),'details')
    print('optical minima and end changes')
    for item in view['lines']:
        print(item['first'],item['text'],item['ink'],item['opacity'],item['area'],item['safe'],
              'streak',item['streak'],'delta',item['delta'],'missing',item['missing'][:4],'check',item['check'][:9])
    print('quiet positions',view['quiet'],'questions',report['questions'])
    print('pilot detail',story.details()[-3])
    print('Player error, ms',readjson('test/event-receipt.json')['maximum_delta_ms'])
    print('Evidence',log)
    size()

if __name__=='__main__':actual(*sys.argv[1:])

