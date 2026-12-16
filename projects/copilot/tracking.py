"""Measure real projected rulings in the production vertex program.

The camera runs as usual. Transform feedback records points on the working
surfaces before rasterization. UI and sound don't enter these measurements.
"""
from film import *
from press import Press
from guard import report

class Probe:
    def __init__(self,lens,source_program):
        self.lens=lens
        self.ctx=ctx=lens.ctx
        vertex=source_program('press.vert')
        vertex=vertex.replace('void main()', 'out vec4 clipPoint;\nvoid main()')
        vertex=vertex.replace('gl_Position=project(q);','gl_Position=project(q); clipPoint=gl_Position;')
        self.p=p=ctx.program(vertex_shader=vertex,varyings=['clipPoint','where','local'])
        # Six long edges on each of the 24 leaves, from hinge to tip.
        pts=np.asarray([(u,y,0.,s) for s in (0.,1.) for u in (0.,.5,1.)
                        for y in np.linspace(0.,1.,19)],dtype='f4')
        self.vao=ctx.vertex_array(p,[(ctx.buffer(pts),'4f','tile')])
        self.buffer=ctx.buffer(reserve=24*len(pts)*11*4)
        self.count=len(pts)
        self.result=None
    def render(self,instances):
        self.vao.transform(self.buffer,mode=gl.POINTS,vertices=self.count,instances=instances)
        raw=np.frombuffer(self.buffer.read(),'f4').reshape(instances,2,3,19,11)
        if not np.all(np.isfinite(raw)):raise ArithmeticError('Nonfinite projection')
        if np.max(raw[:,:,:,:,3])<.001:raise ValueError('No transform feedback')
        self.result=raw

class Skip:
    def __call__(self,*args,**kwargs):return self
    def __getattr__(self,key):return self

class Dummy:
    def __init__(self,lens,program):
        self.lens=lens
        self.press=Press(lens)
        self.probe=Probe(lens,program)
        self.press.surface=self.probe
        self.press.p=self.probe.p
        send(self.press.p,atlas=0)
        self.res=.5
        self.typecase=self.rail=Skip()
    def __getattr__(self,key):return Skip()

class Camera:
    expose=Film.expose
    def __init__(self,program=source):
        self.lens=Device(128,1.)
        self.edition=0
        self.stage=Dummy(self.lens,program)
    def sample(self,k,alternate=None):
        self.lens.begin()
        self.stage.probe.result=None
        if alternate is None:self.expose(k/60.,k/60.)
        else:alternate(self.stage,k)
        return self.stage.probe.result

def projected(raw):
    clip=raw[...,:4].astype('f8')
    p=(clip[...,:2]/clip[...,3:4]+1.)*np.array([960.,540.])
    valid=((p[...,0]>-4)&(p[...,0]<1924)&(p[...,1]>-4)&(p[...,1]<1084)&
           (clip[...,3]>.005)&(np.abs(clip[...,2])<clip[...,3]))
    return p,valid

def summarize(k,now,prior):
    p,mask=projected(now)
    prev,visible=projected(prior)
    cover=visible|mask
    if 1584<=k<1614:
        # Transparency on the old upper row depends on its distance from
        # the stem. An invisible face mustn't drive a shutter choice.
        f=k-register.PRESS
        index=np.arange(24.)[:,None,None,None]
        group=np.where(index<12,index/12.+.095,np.floor((index-12.)/2.)/6.)
        reveal=(f-48.)/31.-.327*group-.232
        cover&=(group==0.)|(reveal>.035)
    if not np.any(cover):return None
    d=np.sqrt(np.sum((p-prev)**2,axis=-1))
    v=d[cover]
    idx=np.unravel_index(np.argmax(d*cover),d.shape)
    front=p.reshape(-1,2)
    lo,hi=np.min(front,axis=0),np.max(front,axis=0)
    return dict(frame=k,visible=len(v),p50=round(float(np.quantile(v,.5)),3),
                p95=round(float(np.quantile(v,.95)),3),p99=round(float(np.quantile(v,.99)),3),
                maximum=round(float(v.max()),3),location=[int(x) for x in idx],
                xy=np.round(p[idx],2).tolist(),bounds=np.r_[lo,hi].round(2).tolist(),
                samples=time_samples(k,6),shutter=shutter(k))

def anchor(raw,k):
    p,_=projected(raw)
    if 755<=k<=768:
        # Arrow arm centerlines and its common tip. Use only visible leaves.
        first=.5*(p[0,0,0,0]+p[0,1,2,0])
        left=.5*(p[12,0,0,-1]+p[13,1,2,-1])
        right=.5*(p[0,0,0,-1]+p[0,1,2,-1])
        stem=.5*(p[4,0,0,-1]+p[4,1,2,-1])
        return np.round([first,left,right,stem],3).tolist()
    if k==1591:
        return np.round([p[12,0,0,0],p[13,1,-1,0],p[12,0,0,-1],p[13,1,-1,-1]],3).tolist()

def track(directory='research/trace',ranges=((0,281),(439,768),(1584,2616)),inspector=None):
    out=ROOT/directory;out.mkdir(parents=True,exist_ok=True)
    metadata=[]
    points={}
    camera=Camera()
    for a,b in ranges:
        last=None
        for k in range(a,b):
            budget(ROOT)
            r=camera.sample(k)
            if r is not None:
                if inspector is not None:inspector.sample(k,r)
                if last is not None:
                    q=summarize(k,r,last)
                    if q:metadata.append(q)
                row=anchor(r,k)
                if row is not None:points[k]=row
            last=r
    peaks=[]
    for name,start,end in PARTS:
        segment=[row for row in metadata if start<=row['frame']<end]
        if not segment:continue
        hi=max(segment,key=lambda row:row['p95'])
        peaks.append(dict(chapter=name,**hi))
        print(name,hi['frame'],hi['p95'],hi['maximum'],hi['xy'],flush=True)
    record=dict(units='native pixels per frame at 60 fps',samples=metadata,joins=points,peaks=peaks)
    (out/'rulings.json').write_text(json.dumps(record,indent=2),'utf8')
    print(points.get(760),points.get(1591),flush=True)
    if inspector is not None:inspector.finish(out)
    return record
if __name__=='__main__':track()
