"""Capture actual vertex trajectories for selecting the grain the lens follows.
The feedback pass is entirely offscreen. Each vertex ID corresponds to one seed.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cinema
from cut import *
import json

POINTS=142000
BEATS=[89.016,89.095,89.177,89.26,89.35,89.44,89.53,89.62,89.71,89.8,89.89,89.98,90.13,90.28,90.44,90.62]
class Recorder:
    def __init__(self):
        rng=np.random.default_rng(140615)
        grain=rng.random((164000,8),dtype='f')
        ctx=self.ctx=gl.create_standalone_context(require=430)
        self.raw=ctx.simple_framebuffer((1,1))
        self.raw.use()
        shader=source('sand.vert').replace('#include stage',source('stage.glsl'))
        self.pass1=ctx.program(vertex_shader=shader,varyings=['v_center','v_tone','v_size','v_depth','v_ao'])
        self.seed=ctx.buffer(grain)
        self.dest=ctx.buffer(cinema.destination(grain))
        self.passdata=ctx.vertex_array(self.pass1,[(self.seed,'4f 4f','seed','aux'),(self.dest,'2f','landing')])
        self.measure=ctx.buffer(reserve=POINTS*7*4)
    def run(self,b):
        guard.budget(ROOT)
        c,ex,sounding,items=result(b)
        stack=c.lens()
        stack.update(ex.light())
        stack.update(vars(sounding))
        stack['pixel']=1920./tan(radians(c.fov*.5))
        stack['shift']=(0.,0.)
        stack['obj']=cinema.transform()
        cinema.setvalues(self.pass1,stack)
        self.passdata.transform(self.measure,mode=gl.POINTS,vertices=POINTS)
        self.ctx.memory_barrier(gl.BUFFER_UPDATE_BARRIER_BIT)
        probes=np.frombuffer(self.measure.read(),'f').reshape(POINTS,7)
        assert np.isfinite(probes).all() and probes[:,4].max()>2.
        cam=stack['cam']
        p=probes[:,:3]@cam[:,:3].T+cam[:,3]
        safe=np.where(np.abs(p[:,3:4])<1e-7,1e-7,p[:,3:4])
        pos=p[:,:2]/safe
        radius=probes[:,4]
        depth=probes[:,5]
        ok=(np.abs(pos).max(1)<1.)&(depth>.062)
        x=np.clip(np.int32((pos[:,0]+1.)*135),0,269)
        y=np.clip(np.int32((pos[:,1]+1.)*76),0,151)
        near=np.full((152,270),1e3,'f')
        np.minimum.at(near,(y[ok],x[ok]),depth[ok])
        # Five-pixel bins and a conservative test against near neighbours.
        mask=cv.erode(near,np.ones((3,3),'u1'))
        out=np.zeros((len(depth),11),'f')
        out[:,:7]=probes
        out[:,7:9]=pos
        out[:,9]=np.where(ok,np.clip(depth-mask[y,x],0.,.192),.192)
        out[:,10]=1920.*c.iris*(1.-stack['stop']/np.maximum(depth,.1))
        return out

def follow():
    f=Recorder()
    candidates=None
    positions=[]
    for b in BEATS:
        shape=f.run(b)
        if candidates is None:
            ok=(np.abs(shape[:,7:9]).max(1)<1.12)&(shape[:,4]>14.)&(shape[:,3]>.41)&(shape[:,9]<.034)
            candidates=np.flatnonzero(ok)
            print('Starting candidates',len(candidates))
        positions.append(shape[candidates])
    x=np.array(positions)
    np.savez(C/'probes.npz',ids=candidates,x=x,beats=BEATS)
    return x,candidates

def choose(x,candidates):
    pos=x[:,:,7:9]
    offscreen=np.maximum(.0,np.abs(pos)-.78).sum(2)
    appeal=1.-np.abs(np.abs(pos)-.31).mean(2)
    clear=np.exp(-np.abs(x[:,:,10])*.122)
    visible=np.exp(-x[:,:,9]*167.)
    value=np.minimum(1.,x[:,:,4]/34.)*x[:,:,3]
    balance=appeal*.14+clear*.28+visible*.51+value*.43-offscreen*.48
    merit=balance[:11].mean(0)+balance[10:].mean(0)*.26+balance[:11].min(0)*.31
    order=np.argsort(merit)[::-1]
    result=[]
    for i in order:
        if len(result)>=16:break
        row=[(round(float(b),4),*[round(float(q),6) for q in v]) for b,v in zip(BEATS,x[:,i])]
        uid=int(candidates[i])
        result.append(dict(id=uid,score=round(float(merit[i]),4),path=row))
    (C/'probes.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    for candidate in result[:4]:
        print(candidate['id'],candidate['score'])
        for val in candidate['path'][::3]:
            b,X,Y,Z,tone,sz,d,ao,xs,ys,occ,blur=val
            print(f'  b{b:.2f} {xs:+.2f} {ys:+.2f} D {d:.3f} size {sz:.0f} occ {occ:.4f} blur {blur:+.1f}')
if __name__=='__main__':choose(*follow())
