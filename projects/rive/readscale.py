"""Editorial sizes at representative settled layouts. Interface labels stay separate."""
from film import *

def measure():
    rows=[a for a in read(D/'edit.json') if a.get('line')]
    ems=[144,238,134,203,134,124,98,131,131,154,210,157,111,110,123,137,190,218,139,191,172]
    metrics=[]
    for i,(row,em) in enumerate(zip(rows,ems,strict=True)):
        line=row['line']
        x=1280 if i==13 else 603 if i==14 else CX
        run=Type(line,em,x=x)
        path=run.p
        if i==6:
            p0=Type('Give the press',98,x=698,y=540,align='r').p
            p1=Type('a little punch.',98,x=1222,y=540,align='l').p
            path=union(p0,p1)
        if i==18:
            path=finale.texts()[1].part('and its logic')
        if i==19:path=finale.texts()[2].p
        if i==20:
            run=finale.texts()[3]
            path=centered(run.p,CX,CY,421/run.w)
            em*=421/run.w
        left,top,right,bottom=bounds(path)
        safety=min(left,1920-right)
        r=dict(line=line,start=row['readable'],stop=row['read_until'],frames=row['read_until']-row['readable'],
               em=round(em,1),height=round(bottom-top,1),left=round(left,1),right=round(right,1),
               min_side_pct=round(safety/1920*100,2),em390=round(390*em/1920,1),em192=round(em*.1,1))
        metrics.append(r)
        print('%4d %5.2f %%   %5.1f px  %5.1f px    %s'%(r['start'],r['min_side_pct'],r['em390'],r['em192'],line))
    save(N/'scale.json',dict(context='Settled editorial layouts. Interface details and animated entries excluded.',lines=metrics))
if __name__=='__main__':measure()
