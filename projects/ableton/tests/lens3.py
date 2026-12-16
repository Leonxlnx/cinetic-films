"""Control halo spill on the foreground grain and the dark side of the keys.
The lower right image of each comparison uses the current film lens.
"""
from pathlib import Path
import sys,time,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render as r
import cinema
import cut
from clockwork import FPS,T
from paths import guard,ROOT,C,F,np,cv

GUIDE="""
        // A coarse mip can mix a sharp surface into distant pixels.
        // Recover the depth discontinuity before integrating the disk.
        vec4 sharp=textureLod(studio,uv+p,0.);
        float disagreement=abs(k.a-sharp.a)*px;
        float refine=smoothstep(.72,2.1,disagreement);
        k=mix(k,sharp,refine);
"""
IRIS="""
    vec2 v=vec2(cos(u_azimuth),sin(u_azimuth));"""
def revised(index):
    source=Path(__file__).with_name('lens-flat.frag').read_text(encoding='utf8')
    if index==0:return source
    source=source.replace('uniform float u_tap;','uniform float u_tap;\nuniform float u_azimuth;')
    source=source.replace('    vec2 v=vec2(1.,0.);',IRIS)
    if index==1:return source
    depth=GUIDE
    source=source.replace('        float nRadius',depth+'        float nRadius')
    source=source.replace('float reach=smoothstep(rr-spread,rr+spread,nRadius);',
                'float coverWidth=mix(spread,.82,refine);\n        float reach=smoothstep(rr-coverWidth,rr+coverWidth,nRadius);')
    return source

class Studio(r.Studio):
    def __init__(self,width=1920):
        super().__init__(width,1)
        self.takes=[]
        for trial in range(3):
            frag=revised(trial)
            prog=self.ctx.program(vertex_shader=cinema.VERT,fragment_shader=frag)
            prog['u_gate']=(self.w,self.h)
            prog['u_tap']=24.
            prog['studio']=2
            array=self.ctx.vertex_array(prog,[])
            self.takes.append((prog,array))
        self.takes.append((self.lens,self.iris))
    def select(self,i):
        self.lens,self.iris=self.takes[i]

PANELS=[
    (2628,849,304,472,291),
    (2626,879,406,472,291),
    (2637,817,344,472,291),
    (2289,1138,558,472,291),
    (880,1024,325,472,291),
    (1627,557,311,472,291),
    (15,731,429,472,291)
]
def render(s,f,x,y,w,h):
    shots=[]
    report=[]
    for i in range(len(s.takes)):
        t=time.perf_counter()
        s.select(i)
        raw=cut.photo(s,f/FPS,0)
        full=np.frombuffer(raw,'u1').reshape(1080,1920,3)[:,:,::-1]
        q=full[y:y+h,x:x+w].copy()
        footer=np.full((22,w,3),23,'u1')
        name=['original','rotated','depth','occlusion'][i]
        cv.putText(footer,f'{f}   /  {name}',(8,16),cv.FONT_HERSHEY_DUPLEX,.46,(163,193,221),1,cv.LINE_AA)
        if i==0:prior=q.astype('f')
        diff=np.abs(q.astype('f')-prior)
        report.append(dict(lens=name,elapsed=round(time.perf_counter()-t,3),
                           mean_error=round(float(diff.mean()),3),p98=round(float(np.percentile(diff,98)),3)))
        shots.append(np.vstack([q,footer]))
    board=np.vstack([np.hstack(shots[:2]),np.hstack(shots[2:])])
    cv.imwrite(str(F/f'iris{f}.png'),board)
    print(f,report,flush=True)
    return report
if __name__=='__main__':
    s=Studio()
    r.prepare_stage(s);r.prepare_resonator(s)
    summary={}
    for entry in PANELS:
        summary[entry[0]]=render(s,*entry)
    (C/'iris.json').write_text(json.dumps(summary,indent=2),encoding='utf8')

