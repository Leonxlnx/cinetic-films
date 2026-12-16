"""Test the opening of the root label across the negative space in RGB screens.

Measure how many letters are simultaneously split between two polarities,
from the actual 8x title atlas and the actual time of the node accent.
Inspect the image strips after the native H.264 transform. The measurements
describe the shape of the opening. The contact must also feel musical.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from preview import *
import retina,anchors
from director import labels
from notebook import TITLE
A0,A1=frame(22.058),frame(22.537)+1
ACCENT=22.28
ORIGINAL='''    vec2 offset=vec2(158.,0.)*arc;
    vec2 halfbox=vec2(111.664,37.)*on;'''
SEAM='''    // The fold opens from the gap between the B and the first s.
    vec2 offset=vec2(158.*arc-24.336*(1.-on),0.);
    vec2 halfbox=vec2(111.664*on,37.*soft(.0,.13,on));'''
LEFT='''    vec2 offset=vec2(158.*arc-111.664*(1.-on),0.);
    vec2 halfbox=vec2(111.664*on,37.*soft(.0,.13,on));'''
OPTIONS={'center':ORIGINAL,'seam':SEAM,'travel':LEFT}
def replace(code,name):
    for text in OPTIONS.values():
        if text in code:return code.replace(text,OPTIONS[name])
    raise ValueError('Check root gate changes')
def glyphs():
    y,x=np.nonzero(labels()[:640,:]>128)
    x=(x+.5)/8.-150.
    y=(y+.5)/8.-40.
    bounds=anchors.detail(TITLE,32)
    result=[]
    for i,(char,_,low,high) in enumerate(bounds):
        keep=(x>=low-.125)&(x<=high+.125)
        assert keep.sum()>555
        result.append((char+str(i),x[keep],y[keep]))
    return result
def inspect(name,t,parts):
    u=ease(t,22.058,22.537)
    z=ease(t,22.423,23.682)
    center=158.*z-{'center':0.,'seam':24.336,'travel':111.664}[name]*(1.-u)
    w=111.664*u+619.*z*z
    h=37.*(u if name=='center' else soft(u,0.,.13))+341.*z*z
    radius=min(10.+73.*math.sin(math.pi*z),h)
    opacity=soft(u,0.,.052)
    result={}
    for key,x,y in parts:
        qx=np.abs(x-center)-w+radius
        qy=np.abs(y)-h+radius
        inside=(np.maximum(qx,0.)**2+np.maximum(qy,0.)**2)<radius**2
        result[key]=round(float(inside.mean()*opacity),4)
    partial=[k for k,v in result.items() if .04<v<.96]
    return dict(beat=t,letters=result,split=partial,total=len(partial))
class Demo(Native):
    variant='center'
    def graph(self,b,j,v):
        key='gate-'+self.variant
        if key not in self.passes:
            original=replace(source('title.glsl'),self.variant)
            code=source('mapB.frag').replace('// INSERT TRIAD',source('triad.glsl'))
            self.passes[key]=self.pipeline('\n'.join([source('color.glsl'),original,code]))
        self.passes['branch']=self.passes[key]
        return super().graph(b,j,v)
def validate(file,folder):
    """Measure the last lit R, G and B and the first inversion of the s.

    Sample the centers of the original type atlas on the decoded picture.
    Bright letters become dark when the traveling node reaches them.
    """
    parts=glyphs()[:4]
    strips=[];measure=[]
    for f,pic in retina.frames(file,A0,A1,native=True):
        t=beat(f)
        zoom=mix(6.97,2.09,ease(t,22.46,24.81))
        aim=soft(t,22.13,22.871)*max(25.,min(279.,867./zoom-118.))
        readings={}
        for name,x,y in parts:
            u=np.clip(np.int32((x-aim)*zoom+960.),0,1919)
            v=np.clip(np.int32(y*zoom+540.),0,1079)
            light=pic[v,u].max(axis=1)>145
            readings[name]=round(float(light.mean()),4)
        measure.append(dict(frame=f,bright_ink=readings))
        if f in (940,942,944,945,946,947,949,952):
            im=cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)
            strips.append(im[43:173].copy())
    board(folder/'title-print.png',strips,2)
    order={}
    for name,_,_ in parts:
        order[name]=next((r['frame'] for r in measure if r['bright_ink'][name]<.5),None)
    result=dict(screen=file.name,accent_frame=frame(ACCENT),half_frames=order,readings=measure)
    master.write(folder/'title-print.json',result)
    print('RGB screens, polarity crossings',order,'node note',frame(ACCENT),flush=True)
    return order

def study(folder):
    folder.mkdir(exist_ok=True,parents=True)
    stage=Demo()
    parts=glyphs();data={};shots={}
    for name in OPTIONS:
        stage.variant=name
        rows=[inspect(name,beat(f),parts) for f in range(A0,A1)]
        summary=dict(total=sum(r['total'] for r in rows),worst=max(r['total'] for r in rows),
                     accent=inspect(name,ACCENT,parts))
        print(name,summary,flush=True)
        data[name]=dict(rows=rows,summary=summary)
        path=folder/(name+'.mp4')
        stream=encode(path,**AVC)
        try:
            for f in range(A0,A1):
                guard.budget(folder,10);stream.stdin.write(stage.frame(f))
        finally:
            stream.stdin.close()
            if stream.wait():raise OSError(name)
        master.check(path,A1-A0)
        for i,pic in retina.frames(path,0,A1-A0):
            shots[name,A0+i]=pic[45:171,:].copy()
    print('Frames',A0,A1,'strike',frame(ACCENT),flush=True)
    for k in (0,1):
        ids=list(range(A0+k,A1,2))
        board(F/f'root-{k}.png',[shots[n,f] for f in ids for n in OPTIONS],len(OPTIONS))
    master.write(folder/'root.json',data)
if __name__=='__main__':
    study(C/'root')
    if '--only' not in sys.argv:
        # Keep the three short comparisons on one queue turn.
        import handoff,master_sample
        handoff.comparison(C/'handoff')
        master_sample.review(C/'fit')

