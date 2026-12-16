"""Locate the visible contacts in the production camera without opening a graphics context."""
from bridges import Measured,project_flat
from movie import *
from receipt import save,jsonread
from types import SimpleNamespace
import argparse

def noop(*a,**k):pass
def rounded(p):return [round(float(x),3)for x in p]

class Markers(Measured):
    look=2
    counter_style=3
    mobile_ink=True
    tap_ending=True
    right_stop=True
    aspect=1.
    ms=SimpleNamespace(clear=noop)
    gl=SimpleNamespace(enable=noop,disable=noop)
    title=noop
    filler=noop
    draw_strip=noop
    typefield=noop
    signature_load=noop
    draw_word=noop
    art=noop
    finish=noop
    def prepare(self,t,bg=None,view=None):
        self.view=view or camera()
        self.t=t
        self.xy=[]
    def draw(self,tag,ms,n=3,**fields):
        if not tag.startswith('press'):return
        i=int(tag[-1])
        ring=outline(HEADS[i])[1][-1]+[4./512,.302]
        center=.5*(ring.min(axis=0)+ring.max(axis=0))*fields['em']+[fields['leftX'],0.]
        pos,scale=project([*center,.0],fields)
        self.hit=pos
    def stamp(self,pos,r,glow=0.,identity=.5,col=INK,opacity=1.,view=None):
        state=view or self.view
        a=state['angle']
        rot=np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
        point=rot@(np.asarray(pos)-state['pan'])*state['zoom']+state['optical']+[960.,540.]
        self.xy.append((point,float(r)*state['zoom'],float(opacity)))
    def lead_load(self,tag):
        width=ceil(512.*labelshape(*lead_forms[tag])[1]+8.)/512.
        return tag,width,1.42
    def solid(self,tag,em,view,x=0.,y=0.,center=.5,**kwargs):
        return x+self.lead_load(tag)[1]*em*(1.-center)
    def sample(self,t,s,i):
        if s=='Opening':
            Opening.begin(self,t,take=2)
        elif s=='Hero':
            self.hit=None
            Pick.frame(self,t-17.25)
            return self.hit,None
        elif s=='Bullets':
            self.resolve(t-26.25)
        elif s=='Lock':
            Signature.sign(self,t,2)
        else:raise ValueError(s)
        p,r,o=self.xy[i]
        assert o>.8,(s,t,i,o)
        return p,r

def inspect(key):
    cues=jsonread(V/(key+'-cues.json'))
    scene=Markers()
    events=[]
    def mark(name,frame,xy,diameter=None,detail=None):
        point=rounded(xy)
        assert .0<point[0]<1920. and .0<point[1]<1080.,(name,point)
        n=round(frame)
        row=dict(name=name,frame=n,at_frame=round(frame,5),seconds=round(frame/60.,6),
                 xy=point,diameter=round(diameter,3)if diameter is not None else None,
                 cue_indices=[i for i,v in enumerate(cues)if v['frame']==n],
                 exposures=samples(n/60.),detail=detail)
        events.append(row)
        print(f'{name:30} F{frame:8.3f} {point}',flush=True)
    for i in range(3):
        t=.9375+.1875*i
        p,r=scene.sample(t,'Opening',i)
        mark('Ellipsis '+str(i+1),t*60.,p,r*2.)
    for t,name in [(10.5,'Writing Tools release'),(15.,'Key Points release')]:
        p=project_flat(lens(t),controls(t)['cursor'])
        mark(name,t*60.,p)
    source=next(entry for entry in cues if entry['source']=='triplet.wav')
    for i in range(3):
        stamp=source['timeline_sample']+round(48000.*(.438+.09375*i))
        t=stamp/48000.
        nominal=15.283333+(i-1)*.09375
        assert abs(nominal-t)*48000.<.5
        p=project_flat(lens(t),[M.POP_X+22.94-3.47,M.POP_Y+184.76+(i-1)*2.61])
        mark('Button contact '+str(i+1),t*60.,p,(.55+.152)*2.*lens(t)[2],dict(audio_sample=stamp))
    for label,local in [('Hero',POINTS),('Bullets',LAND)]:
        for i,k in enumerate(local):
            t=(17.25 if label=='Hero' else 26.25)+k
            p,r=scene.sample(t,label,i)
            mark(label+' '+DETAILS[i],t*60.,p,r*2. if r else None)
    for i,t in enumerate([35.8125,36.1875,36.5625]):
        j=[1,1,2][i]
        p,r=scene.sample(t,'Lock',j)
        mark(['Right stop','point i','point stop'][i],t*60.,p,r*2.)
    for i in range(3):
        t=40.5+i*.75
        p,r=scene.sample(t,'Lock',i)
        mark('Signature '+str(i+1),t*60.,p,r*2.)
    save(V/(key+'-contacts.json'),dict(plane=[1920,1080],events=events,cues_sha256=digest(V/(key+'-cues.json')),
        method='Subframe camera coordinates evaluated at the target contact. Cue indices at the nearest full frame are zero based.'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='master-a')
    inspect(p.parse_args().key)

