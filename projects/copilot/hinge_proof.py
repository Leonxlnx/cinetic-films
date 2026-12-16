"""Check the real curved contact on the GPU and compare the front face with the editor."""
from device import *
from press import Press,view
from diecut import X0,X1,Y0,Y1
from editor import Number
from stage import Stage
import transfer as sculpt

N=73
class Feedback:
    def __init__(self,lens,filename,attributes,program,points,count):
        self.p=p=lens.ctx.program(vertex_shader=program(filename),varyings=['where'])
        self.shape=(count,2,N,3)
        self.buffer=lens.ctx.buffer(reserve=4*int(np.prod(self.shape)))
        layout=' '.join(['4f']*len(attributes))
        src=lens.ctx.buffer(np.asarray(points,'f4'))
        self.mesh=lens.ctx.vertex_array(p,[(src,layout,*attributes)])
        self.answer=None
    def render(self,instances=1):
        self.mesh.transform(self.buffer,mode=gl.POINTS,vertices=2*N,instances=instances)
        self.answer=np.frombuffer(self.buffer.read(),'f4').reshape(self.shape).astype('f8')
        if not np.all(np.isfinite(self.answer)):raise ArithmeticError('Nonfinite coordinate')
        if self.answer.max()<=0.:raise ValueError('Empty transform feedback')
        return self.answer
def screen(raw,cam):
    pos=(raw-np.array(cam['aim']))@cam['turn'].T
    return pos[...,:2]*cam['extent'][1]/(1.-pos[...,2:]/cam['extent'][0])+np.array([960.,540.])

def series(lens,method=5,design=source):
    press=Press(lens)
    steps=np.linspace(0.,1.,N)
    plate_points=[(x,t,0.,x) for x in [0.,1.] for t in steps]
    probe=Feedback(lens,'press.vert',['tile'],design,plate_points,24)
    press.surface=probe
    press.p=probe.p
    send(probe.p,atlas=0)
    joints=[(u,Y0+t*(Y1-Y0),k,.0,.0,.0,.0,.0) for k,u in [(-1.,X0),(1.,X1)] for t in steps]
    hinge=Feedback(lens,'cast.vert',['section','rim'],source,joints,1)
    send(hinge.p,gauge=(X0,X1,Y0,Y1),atlas=1,edition=method)
    # Extreme horizontal points on both outside flaps, in type units.
    # Check all heights as a stronger condition than the actual contours.
    reach=[(u,Y0+t*(Y1-Y0),k,.0,.0,.0,.0,.0) for k,u in [(-1.,X0-26.),(1.,X1+65.296)] for t in steps]
    tip=Feedback(lens,'cast.vert',['section','rim'],source,reach,1)
    send(tip.p,gauge=(X0,X1,Y0,Y1),atlas=1,edition=method)
    records=[]
    for f in np.arange(36.,59.75,.25):
        budget(ROOT)
        lens.begin()
        cam=sculpt.optical(f)
        die,slit,progress=sculpt.dimensions(f)
        press.draw((1548.+f)/60.,cam,split=(2.6,.0),splitDelay=.0756,
              spread=(.31,.31),light=.17,slit=slit,wind=0.,curl=.41,
              die=die,dieTime=(progress,1.9,1.,0.))
        guide=np.stack([probe.answer[12,0],probe.answer[13,1]])
        press.atlas.use(1)
        send(hinge.p,**cam,die=die,slit=slit,unfold=f,progress=progress,thickness=.0,rounding=.0)
        raw=hinge.render()[0]
        overlap=raw.copy()
        raw[...,2]-=.06
        pos=screen(guide,cam)
        residual=np.linalg.norm(screen(raw,cam)-pos,axis=2)
        visible=np.linalg.norm(screen(overlap,cam)-pos,axis=2)
        send(tip.p,**cam,die=die,slit=slit,unfold=f,progress=progress,thickness=.0,rounding=.0)
        outside=tip.render()[0].copy()
        outside[...,2]-=.06
        tip_distance=np.linalg.norm(screen(outside,cam)-pos,axis=2)
        center=np.linalg.norm(guide-raw,axis=2)
        records.append(dict(relative=float(f),frame=1548.+float(f),peak_px=round(float(residual.max()),7),
                            farthest_corner_px=tip_distance.max(axis=1).round(5).tolist(),
                            depth_rounding_px=round(float(visible.max()),7),mesh_error=round(float(center.max()),7)))
    rec=dict(contact_rows=N,projections=N*2*len(records),frames=len(records),
             flat_px=max(max(r['farthest_corner_px']) for r in records if r['relative']>=56.25),
             maximum_px=max(r['peak_px'] for r in records),with_ink_bias_px=max(r['depth_rounding_px'] for r in records),
             largest_mesh_difference=max(r['mesh_error'] for r in records))
    print(rec,flush=True)
    return dict(**rec,samples=records)
def front(lens,method=5):
    st=Stage(lens)
    block=sculpt.Numeral(lens)
    cam=view()
    out=[]
    for size in (1.,2.,8.1):
        budget(ROOT)
        def face(use):
            def expose(t,tm):
                st.open()
                if use:
                    die=(960.+size*((X0+X1)*.5-90.),540.+size*((Y0+Y1)*.5-71.5),(X1-X0)*size,(Y1-Y0)*size)
                    block.draw(st,24.,die,42.,0.,cam)
                else:
                    st.draw(st.glyph('12'),(180,143),(960.,540.,0.),z=size,ink=Number,camera=cam)
            return lens.output(expose,0.,1)
        a,b=face(False),face(True)
        m,n=a[:,:,1]>118,b[:,:,1]>118
        ref=int(m.sum())
        both=int((m|n).sum())
        coverage=float((m&n).sum())/both
        h,w=m.shape
        y,x=np.mgrid[:h,:w]
        def centroid(pic):
            weight=np.maximum(0.,pic[:,:,1].astype('f8')-13.)
            return np.array([(d*weight).sum()/weight.sum() for d in (x,y)])
        offset=centroid(a)-centroid(b)
        row=dict(scale=size,area_reference=ref,area_mesh=int(n.sum()),coverage_iou=round(coverage,6),
                 centroid_difference=offset.round(4).tolist(),width=w)
        print(row,flush=True)
        out.append(row)
    return out
def proof(gate=960,method=5,design=source,tag='hinge'):
    lens=Device(gate,2.)
    data=series(lens,method,design)
    data['font_registration']=front(lens,method)
    (ROOT/'research'/(tag+'-proof.json')).write_text(json.dumps(data,indent=2),'utf8')
    if max(data['maximum_px'],data['flat_px'])>.021:raise AssertionError('The numerical plate and first curl do not coincide.')
if __name__=='__main__':proof()
