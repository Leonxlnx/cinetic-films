"""Project the two banks of type at quarter-frame intervals for the mix.
One projection also drives the opaque vector art that receives the pixel grid.
"""
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from studio import A,D,P,guard
import struct
def clamp(t):
    return np.clip(t,0.,1.)
def sm(a,b,f):
    x=clamp((f-a)/(b-a))
    return x*x*x*(10.+x*(6.*x-15.))
def table():
    data=np.fromfile(A/'paths.flt',dtype='<f4',offset=12).reshape((-1,6,4))
    t=np.arange(408,752.25,.25)
    ar=data.copy()
    for i,side in enumerate((-1,1)):
        times=np.array([439.,449.,455.,464.,472.,480.,486.,493.,499.,505.,512.,518.])
        xx=[0.,0.,241.,347.,415.,417.,389.,364.,339.,341.,354.,386.]
        yy=np.array([0.,0.,-27.,-58.,-70.,-72.,-57.,-21.,-4.,0.,0.,0.])*side
        z=np.array([0.,0.,46.,117.,67.,42.,36.,25.,13.,8.,5.,4.])
        points=np.array([np.array(xx)*side,yy-16.*sm(473.,496.,times),z*side]).T
        slope=np.gradient(points,times,axis=0)
        slope[1]=0.
        spline=CubicHermiteSpline(times,points,slope)
        new=spline(np.clip(t,times[0],times[-1]))
        new[:,:2]*=(1.-new[:,2:3]/1536.)
        mix=sm(510.,518.,t)[:,None]
        new=new*(1.-mix)+data[:,i,:3]*mix
        ar[:,i,:3]=new
        ar[:,i,3]=np.linalg.norm(np.gradient(new,t,axis=0),axis=1)
    with (A/'printgrid.flt').open('wb') as h:
        h.write(struct.pack('<III',6,len(t),4));h.write(ar.astype('<f4').tobytes())
    assert np.isfinite(ar).all()
def measure():
    import moderngl as gl
    import machine
    import json
    from pathlib import Path
    ctx=gl.create_standalone_context(require=330)
    park=ctx.simple_framebuffer((1,1));park.use()
    src=machine.projection('relay')
    # Measure after all perspective and camera transforms, before rasterisation.
    src=src.replace('void main(){','out vec4 projected;\nvoid main(){')
    src=src[:src.rfind('}')]+"""
    projected=vec4(loc.xy/depth,loc.z,paintCell.a*halfsize*halfsize/(depth*depth));
}
"""
    pg=ctx.program(vertex_shader=src,varyings=['projected'])
    vao=ctx.vertex_array(pg,[])
    tex=[]
    for n,name in enumerate(('spacingMap','paths')):
        shape,c,data=machine.floattex(('typeset','printgrid')[n])
        tex.append(ctx.texture(shape,c,data,alignment=1,dtype='f4'));tex[-1].use(n);pg[name].value=n
    N=tex[0].width*2
    table0=np.fromfile(A/'printgrid.flt','<f4',offset=12).reshape((-1,6,4)).copy()
    ftime=408+np.arange(len(table0))*.25
    out=ctx.buffer(reserve=16*N)
    rows=[]
    for j in np.nonzero((ftime>=451)&(ftime<=510))[0]:
        f=ftime[j]
        pg['frame'].value=f
        vao.transform(out,mode=gl.POINTS,vertices=1,instances=N)
        v=np.frombuffer(out.read(),'<f4').reshape((2,-1,4))
        assert np.isfinite(v).all()
        w=v[:,:,3:]
        focus=(w*v[:,:,:3]).sum(1)/np.maximum(.00001,w.sum(1))
        active=(w[:,:,0]>.01)
        if active.any():
            xy=v[active][:,:2]
            extents=np.abs(xy).max(axis=0)
            rows.append([float(f),*extents.astype(float).tolist(),*focus[:,0].astype(float).tolist()])
        for id in (0,1):
            if w[id].sum()<.05:continue
            blend=sm(451.,456.,f)*(1.-sm(496.,503.,f))
            q=focus[id].copy();q[:2]*=(1.-q[2]/1536.)
            table0[j,id,:3]=q*blend+table0[j,id,:3]*(1.-blend)
    assert ctx.error=='GL_NO_ERROR'
    for ob in tex+[out,vao,pg,park,ctx]:ob.release()
    vals=np.asarray(rows)
    assert len(rows)>190 and np.ptp(vals[:,3])>200.
    print('extent',vals[:,1:3].max(axis=0),'centres',vals[:,3:].min(axis=0),vals[:,3:].max(axis=0))
    assert np.all(vals[:,1:3].max(axis=0)<[927.,511.])
    print('pan cores 463 and 474',vals[np.isin(vals[:,0],[463.,474.])])
    with (A/'stereo.flt').open('wb') as h:
        h.write(struct.pack('<III',6,len(table0),4));h.write(table0.astype('<f4').tobytes())
    (D/'press-analysis.json').write_text(json.dumps(rows,indent=1),'utf8')
if __name__=='__main__':
    guard.budget(P,8)
    table()
    measure()
