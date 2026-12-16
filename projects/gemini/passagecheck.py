"""Follow the ink bounds of all nine data values through the text-box moves."""
from typecase import *
import gemini as g,interface as app
from timing import TYPE,PRESS,RANK,ANSWER,EXPORT,OPEN,TRANSIT
from itertools import combinations
import json

def ink_boxes():
    records={};items=[v for row in ROWS for v in row]
    def compact(c,text,x,y,size,weight=500,ink=K,track=-.014,align=0.,o=1.,grade=0,family=UI,width=100,
                 baseline=False,slant=0.,scale=1.,stroke=0.):
        if text not in items or o<.95:return
        p,em,advance=shape(text,family,weight,track,width,grade)
        bbox=p.computeTightBounds()
        xx=x-advance*align*size*scale
        l=xx+bbox.left()*size*scale/em;r=xx+bbox.right()*size*scale/em
        y0=y-bbox.height()*size/(2.*em);y1=2.*y-y0
        # The nine fields are already projected in the caller.
        records[text]=np.array((l,y0,r,y1))
    def none(*args,**kwargs):pass
    original=[]
    for mod in (g,app):
        for name,value in [('label',compact),('rr',none),('disk',none),('blit',none),('icon',none),('pointer',none)]:
            if hasattr(mod,name):
                original.append((mod,name,getattr(mod,name)))
                setattr(mod,name,value)
    page,c=sheet(1920.,1080.,.0625);c.translate(960.,540.)
    def sample(func,t):
        records.clear()
        c.save();func(c,t);c.restore()
        if len(records)!=9:raise ValueError(f'Unexpected field count {len(records)}')
        return dict(records)
    def restore():
        for mod,name,old in original:setattr(mod,name,old)
    return sample,restore

def spacing(bounds):
    for (first,a0),(second,b0) in combinations(bounds.items(),2):
        u=max(b0[0]-a0[2],a0[0]-b0[2]);v=max(b0[1]-a0[3],a0[1]-b0[3])
        if max(u,v)<=.0:gap=max(u,v)
        else:gap=math.hypot(max(.0,u),max(.0,v))
        yield first,second,round(float(gap),3)

def inspect(rate=180):
    parts=[('Input',app.query,TYPE,TYPE+1.013),('Read',app.query,TYPE+1.013,PRESS),
           ('Submit',app.query,PRESS,RANK),('Answer',app.response,ANSWER,ANSWER+1.12),
           ('Export',app.response,ANSWER+1.12,TRANSIT)]
    scan,restore=ink_boxes()
    result={}
    try:
        for name,func,start,end in parts:
            nearest={};count=0
            for t in np.arange(start,end,1./rate):
                bounds=scan(func,float(t))
                count+=1
                for a0,b0,gap in spacing(bounds):
                    label=' and '.join((a0,b0))
                    if label not in nearest or nearest[label]['gap']>gap:
                        nearest[label]=dict(gap=gap,frame=round(float(t*60.),3))
            ranked=sorted(nearest.items(),key=lambda z:z[1]['gap'])
            print(name,count,ranked[:3],flush=True)
            result[name]=dict(samples=count,minimum_pairs=nearest)
    finally:restore()
    (D/'cache/word-spacing.json').write_text(json.dumps(dict(samples_per_second=rate,intervals=result),indent=2),'utf8')
    return result
if __name__=='__main__':inspect()
