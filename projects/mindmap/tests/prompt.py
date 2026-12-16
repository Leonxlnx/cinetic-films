"""Inspect the comma and space after Yellow as it lands in chat.

The active word uses the map atlas until the answer clears. The punctuation
is already part of the chat layer. Measure actual glyph support on both, in
native-pixel coordinates, while trying two disclosure times. Render the same
frames through the camera for visual comparison at two sizes.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from preview import *
from reply import labels,body_text,YELLOW

FIRSTLINE='    float write=soft(-.17,.03,t-34.52-line*.146-.125*field.x/1920.);'
PAIR=FIRSTLINE+'''
    // Let the final w clear its comma before the rest of the line prints.
    if(prompt.y>464.){
        float delay=prompt.y<572.?0.:.066;
        write=soft(-.08,.06,t-34.75-delay-.127*field.x/1920.);
    }'''
LOCAL=FIRSTLINE+'''
    // Only the punctuation and its two neighbors are under the moving w.
    if(prompt.y>464. && prompt.y<572.){
        float wait=soft(34.695,34.822,t);
        write=mix(write,min(write,wait),soft(874.,655.,field.x));
    }'''
VARIANTS={'early':FIRSTLINE,'pair':PAIR,'local':LOCAL}
def change(source_text,key):
    for text in (PAIR,LOCAL,FIRSTLINE):
        if text in source_text:return source_text.replace(text,VARIANTS[key])
    raise ValueError('Check the current response shader before comparing.')
def ramp(a,b,x):
    y=np.clip((x-a)/(b-a),0.,1.)
    return y*y*(3.-2.*y)
def envelope(name,t,x,y):
    base=ramp(-.17,.03,t-34.52-np.clip((y-364.)/327.,0.,1.)*.146-.125*x/1920.)
    if name=='early':return base
    if name=='local':
        amt=(y>464.)*(y<572.)*ramp(874.,655.,x)
        return base+amt*(np.minimum(base,ramp(34.695,34.822,t))-base)
    return np.where(y>464.,ramp(-.08,.06,t-34.75-(y>=572.)*.066-.127*x/1920.),base)
def audit():
    # The body atlas and held map text share the same camera at this point.
    table=labels()
    prompt=body_text()
    y,x=np.mgrid[356:700,332:1100].astype('f')+.5
    body=cv.remap(prompt[:,:,3],x*1.875-.5,(y-276.)*1.875-.5,cv.INTER_LINEAR).astype('f')/255.
    centers=[int(i) for i in np.flatnonzero(body.max(axis=1)>.25)]
    bands=[(356+int(g.min()),356+int(g.max())) for g in np.split(np.array(centers),np.flatnonzero(np.diff(centers)>1)+1) if len(g)]
    records={k:[] for k in VARIANTS}
    for f in range(1457,1485):
        t=beat(f)
        k=ease(t,33.825,34.806)
        z=mix(8.48,2.375,k)
        u=(x-mix(960.,YELLOW,k))/z
        v=(y-mix(540.,521.,k))/z
        word=cv.remap(table,(u+150.)*8.-.5,(v+360.)*8.-.5,cv.INTER_LINEAR).astype('f')/255.
        word*=((abs(u)<130.)&(abs(v)<32.))
        for name in VARIANTS:
            ink=body*envelope(name,t,x,y)
            both=(ink>.24)&(word>.25)
            row2=(y>464.)&(y<572.)
            masked=both&row2
            records[name].append(dict(frame=f,overlap=int(both.sum()),comma=int(masked.sum()),
                             strongest=round(float(np.max(ink*word)),4)))
    for name,r in records.items():
        print('Prompt',name,'intersections',[(v['frame'],v['overlap']) for v in r if v['overlap']],flush=True)
    return dict(rows=bands,metrics=records)
class Typesetter(Native):
    variant='early'
    def load(self,name,blocks):
        if name!='respond':return super().load(name,blocks)
        key=name+self.variant
        if key not in self.passes:
            self.passes[key]=self.pipeline(change('\n'.join(source(f) for f in blocks),self.variant))
        return self.passes[key]

def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    report=audit()
    stage=Typesetter(960)
    picks=(1463,1465,1466,1467,1468,1469,1470,1471,1472,1473,1475,1477,1480,1483)
    views={};phones={}
    for name in VARIANTS:
        stage.variant=name
        for f in picks:
            guard.budget(folder,10)
            raw=stage.frame(f)
            img=np.frombuffer(raw,'u1').reshape(540,960,3)[:,:,::-1]
            views[name,f]=img[222:295,164:478].copy()
            phones[name,f]=cv.resize(img,(384,216),interpolation=cv.INTER_AREA)
    report.update(frames=picks,order=list(VARIANTS))
    master.write(folder/'prompt.json',report)
    board(F/'prompt.png',[views[k,f] for f in picks for k in VARIANTS],len(VARIANTS))
    board(F/'prompt-phone.png',[phones[k,f] for f in (1465,1468,1471,1475,1480) for k in VARIANTS],len(VARIANTS))
if __name__=='__main__':run(C/'read')
