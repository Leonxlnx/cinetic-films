"""Measure the drawn pointer against the drawn hit area on all four contacts.
Also read the visible glyph extents from the real camera transforms.
"""
from typecase import *
import gemini as g,interface as app,sheet as grid
from timing import PRESS,EXPORT,OPEN,CHOOSE
import json

def mapped(c,x,y):
    p=c.getTotalMatrix().mapXY(float(x),float(y))
    return np.array([p.x(),p.y()])*8.
def inspect(duration=False):
    seen={}
    chart=[v for row in ROWS for v in row]
    def button(c,x,y,w,h):
        seen['hit']=[mapped(c,x,y),mapped(c,x+w,y+h)]
    def shape_marker():
        def draw(c,x,y,w,h,*args,**kwargs):
            if (w,h) in [(168.,45.),(124.,40.)] or (w==46. and y==167. and h==24.):
                button(c,x,y,w,h)
        return draw
    def circle(c,x,y,r,*args,**kwargs):
        if r==21.:button(c,x-r,y-r,2.*r,2.*r)
    def cursor(c,x,y,scale=1.,angle=-4.,o=1.):
        if o>.95:seen['pointer']=mapped(c,x,y)
    def label_at(c,text,x,y,size,weight=500,ink=K,track=-.014,align=0.,o=1.,grade=0,family=UI,width=100,
                 baseline=False,slant=0.,scale=1.,stroke=0.):
        if o<.95 or text not in chart:return
        q,em,advance=shape(text,family,weight,track,width,grade)
        b=q.computeTightBounds()
        x0=x+(b.left()/em-advance*align)*size*scale
        x1=x+(b.right()/em-advance*align)*size*scale
        h=b.height()/em*size
        p=mapped(c,x0,y-h*.5);q=mapped(c,x1,y+h*.5)
        if min(*p)>=.0 and q[0]<=1920. and q[1]<=1080.:
            seen['text'].setdefault(text,[]).append([*p,*q])
    def blank(*args,**kwargs):pass
    for m in (app,g,grid):
        m.rr=shape_marker()
        m.disk=circle
        m.icon=blank;m.blit=blank;m.label=label_at;m.pointer=cursor
    p,c=sheet(1920.,1080.,.125)
    c.translate(960.,540.)
    def look(func,t):
        seen.clear();seen['text']={}
        c.save();func(c,t);c.restore()
    shots={}
    for name,t,func in (('Send',PRESS,app.query),('Export to Sheets',EXPORT,app.response),
                        ('Open Sheets',OPEN,app.response),('Select row 2',CHOOSE,grid.setup)):
        look(func,t)
        p,q=seen['hit'];tip=seen['pointer']
        gap=float(min(*(tip-p),*(q-tip)))
        if name=='Send':gap=float((q[0]-p[0])*.5-np.linalg.norm(tip-.5*(q+p)))
        if gap<=.0:raise ValueError('Pointer missed '+name)
        shots[name]=dict(frame=round(t*60),area_px=np.round(np.r_[p,q],2).tolist(),
            tip_px=tip.round(2).tolist(),minimum_inset_px=round(gap,2))
    readings={}
    for name,t,func in (('request',12.23,app.query),('answer',21.891,app.response),
                        ('first sheet',31.631,grid.setup),('sheet overview',33.031,grid.setup),
                        ('selected',35.511,grid.setup)):
        t=round(t*60)/60
        look(func,t)
        values=seen['text']
        missing=[s for s in chart if s not in values]
        if missing:raise ValueError(f'{name} missing {missing}')
        # A selected value may also appear above the grid in the formula bar.
        boxes=np.array([values[s][-1] for s in chart])
        xspan=float(boxes[:,2].max()-boxes[:,0].min())
        h=boxes[:,3]-boxes[:,1]
        readings[name]=dict(time=t,frame=round(t*60),all_nine_fields=True,visible_span_pct=round(100.*xspan/1920.,2),
            smallest_cap_at_360px=round(float(h.min()*360./1920.),2),
            boxes={v:list(x) for v,x in zip(chart,boxes.round(2).tolist())})
    report=dict(clicks=shots,frames=readings)
    if duration:
        spans={}
        for name,left,right,func in (('request',694,873,app.query),('answer',1256,1441,app.response),
                                     ('sheet',1883,2157,grid.setup)):
            caps=[]
            for f in range(left,right):
                look(func,f/60.)
                values=seen['text']
                if any(s not in values for s in chart):height=.0
                else:
                    boxes=np.array([values[s][-1] for s in chart])
                    height=float((boxes[:,3]-boxes[:,1]).min())*360./1920.
                caps.append(height)
            runs={}
            for h in (.1,6.,8.):
                mask=np.array(caps)>=h
                changes=np.diff(np.r_[0,mask.astype('i4'),0])
                a1=left+np.flatnonzero(changes>0);a2=left+np.flatnonzero(changes<0)
                runs[str(h)]=dict(frames=int(mask.sum()),seconds=round(float(mask.sum())/60.,3),
                    ranges_exclusive=list(map(list,zip(a1.tolist(),a2.tolist()))))
            spans[name]=dict(from_frame=left,to_exclusive=right,minimum_height_runs_at_360=runs)
        report['spans']=spans
    return report
if __name__=='__main__':
    data=inspect('--duration' in sys.argv)
    (D/'cache/geometry.json').write_text(json.dumps(data,indent=2),'utf8')
    for s,k in data['clicks'].items():print(s,k)
    for s,d in data['frames'].items():print(s,d['smallest_cap_at_360px'])
