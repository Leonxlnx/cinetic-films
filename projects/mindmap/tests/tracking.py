"""Optical tracking of the two outer diagonal pairs in the first title.

Project the two moving alphabets into the same co-moving plane. A positive
projected support gap ensures the letter contours do not meet. A negative
value asks for inspection of the rendered letters. The inset strip below
uses the real moving camera, exposure and display transform.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from preview import *
BEFORE='    p.y+=hand*(lead+power*(19.+hit*(11.+stem*133.)));'
SIMPLE=BEFORE+'''
    float extra=26.*curl+10.*power;
    float cut=dot(p-vec2(-505.265,-58.205),vec2(.929,.368));
    p.x+=extra*soft(11.,-11.-extra*.929,cut);'''
OPTICAL=BEFORE+'''
    // Keep the crossing of the two colors within each glyph. Open the
    // left diagonal only while its other-color neighbor approaches it.
    float offset=4.+76.*curl;
    float swell=power*(38.+11.*(pulse(1.25,.248,t)+pulse(1.75,.248,t)));
    vec2 shift=vec2(.17*offset+10.*power*sin(3.92*(t-.519)+1.194),offset+swell);
    vec2 n=vec2(.929,.368);
    float reach=abs(dot(shift,n))-(28.011-10.5);
    float blend=clamp((reach+3.)/6.,0.,1.);
    float extra=(blend*blend*3.+max(0.,reach-3.))/n.x;
    float cut=dot(p-vec2(-505.265,-58.205),n);
    p.x+=extra*soft(12.8,-1.75-extra*n.x,cut);
    // Let the w breathe as the second l leaves the baseline.
    float breathe=8.5*power*pulse(1.9,.384,t);
    float right=dot(p,vec2(.9572,-.28935))-362.399;
    p.x-=breathe*soft(-11.525,11.525+breathe*.9572,right);'''
SETS={'initial':BEFORE,'simple':SIMPLE,'optical':OPTICAL}

def replace(code,name):
    for text in (SIMPLE,OPTICAL,BEFORE):
        if text in code:return code.replace(text,SETS[name])
    raise ValueError('Check the production letter treatment')

def outlines():
    mask=plate('yellow',885,.009,92,8)
    n,marks,stats,_=cv.connectedComponentsWithStats(np.uint8(mask>127),8)
    glyphs=sorted([i for i in range(1,n) if stats[i][4]>85],key=lambda i:stats[i][0])
    assert len(glyphs)==6
    edges=[]
    for i in glyphs:
        contours,_=cv.findContours(np.uint8(marks==i),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)
        points=max(contours,key=cv.contourArea).reshape(-1,2)
        edges.append((points+.5-[mask.shape[1]/2,mask.shape[0]/2])/1.615)
    return edges

def offsets(t):
    curl=1.-ease(t,-.17,.73)
    power=soft(t,.049,.692)*soft(t,2.695,2.134)
    def pulse(b):return math.exp(-((t-b)/.248)**2)
    offset=4.+76.*curl
    swell=power*(38.+11.*(pulse(1.25)+pulse(1.75)))
    def gap(x,nx,ny,g):
        cycle=3.92*(t-.519)-2.02*x/855.
        across=.17*offset+10.*power*math.sin(cycle)
        return g-abs(across*nx+(offset+swell)*ny)
    reach=10.5-gap(-505.265,.929,.368,28.011)
    blend=np.clip((reach+3.)/6.,0.,1.)
    extra=(blend*blend*3.+max(0.,reach-3.))/.929
    return {'initial':0.,'simple':26.*curl+10.*power,'optical':extra}

AXES=[(-505.265,-58.205,.929,.368),(-209.,8.36,1.,0.),
      (-74.,0.,1.,0.),(62.,11.,1.,0.),(363.465,-51.395,.9572,-.28935)]
def supports(edges,t,extra,tail=0.):
    curl=1.-ease(t,-.17,.73)
    power=soft(t,.049,.692)*soft(t,2.695,2.134)
    lhs=np.full(5,-np.inf);rhs=np.full(5,np.inf)
    for i,edge in enumerate(edges):
        for k in (0,1):
            hand=1-2*k
            lead=2.+(39.-2.*k)*curl
            hit=math.exp(-((t-1.25-k*.5)/.248)**2)
            X=edge[:,0]-(extra if i==0 else 0.)+(tail if i==5 else 0.)
            # x fixed point has slope below .012, four rounds suffice.
            u=X
            for _ in range(4):
                wave=power*np.sin(3.92*(t-.519)-2.02*u/855.)
                u=X-hand*(.17*lead+5.*wave)
            stem=float(i==2+k)
            v=edge[:,1]-hand*(lead+power*(19.+hit*(11.+133.*stem)))
            for j in (i-1,i):
                if not 0<=j<5:continue
                x,y,nx,ny=AXES[j]
                proj=(u-x)*nx+(v-y)*ny
                if j==i:lhs[j]=max(lhs[j],proj.max())
                else:rhs[j]=min(rhs[j],proj.min())
    return rhs-lhs-1./1.615
def measurements():
    edges=outlines()
    # The e and y share a clear oblique cut even though the bounding boxes
    # overlap. Confirm that the temporary tracking mask excludes other ink.
    x,y,nx,ny=AXES[0]
    projected=[(e[:,0]-x)*nx+(e[:,1]-y)*ny for e in edges]
    margins=round(float(-projected[0].max()),3),round(float(projected[1].min()),3)
    print('Opening mask margins',margins,flush=True)
    records={name:[] for name in SETS}
    for f in range(0,116):
        if f%15==0:guard.budget(C,10)
        t=beat(f)
        initial=supports(edges,t,0.)
        for k,extra in offsets(t).items():
            spacing=initial.copy()
            if k=='optical':
                tail=8.5*soft(t,.049,.692)*soft(t,2.695,2.134)*math.exp(-((t-1.9)/.384)**2)
                spacing=supports(edges,t,extra,tail)
            elif extra>0.:
                spacing[0]=supports(edges[:2],t,extra)[0]
            records[k].append(dict(frame=f,extra=round(float(extra),3),gaps=np.round(spacing,3).tolist()))
    for k,data in records.items():
        gaps=np.array([r['gaps'] for r in data])
        print(k,'minimum support gaps',np.round(gaps.min(axis=0),2),'at',gaps.argmin(axis=0),
              'less than 5',np.count_nonzero(gaps<5.,axis=0),flush=True)
    return dict(records=records,margins=margins)

class Opening(Native):
    option='initial'
    def load(self,name,blocks):
        if name!='scan':return super().load(name,blocks)
        key=name+self.option
        if key not in self.passes:
            original='\n'.join(source(f) for f in blocks)
            self.passes[key]=self.pipeline(replace(original,self.option))
        return self.passes[key]
def study(folder):
    folder.mkdir(exist_ok=True,parents=True)
    report=measurements()
    stage=Opening(960)
    frames=(0,4,8,12,16,20,24,28,34,41,46,54,62,69,76,86,98)
    shots={};pocket={}
    for name in SETS:
        stage.option=name
        for f in frames:
            guard.budget(folder,10)
            raw=stage.frame(f)
            img=np.frombuffer(raw,'u1').reshape(540,960,3)[:,:,::-1]
            shots[name,f]=img[84:351,70:309].copy()
            pocket[name,f]=cv.resize(img,(384,216),interpolation=cv.INTER_AREA)
    report['frames']=frames
    master.write(folder/'tracking.json',report)
    for j,picks in enumerate((frames[:5],frames[5:10],frames[10:])):
        board(F/f'opening-gap-{j}.png',[shots[k,f] for f in picks for k in SETS],len(SETS))
    board(F/'opening-phone.png',[pocket[k,f] for f in (0,12,24,46,54,76) for k in SETS],len(SETS))
if __name__=='__main__':study(C/'read')
