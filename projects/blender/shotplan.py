"""Bake the film photographer's camera and the retimed operating mechanism.

The source of the mechanism is the 96-frame Aperture action. This table is
generated outside Blender from the very same shot functions as the master,
then injected into the second linked .blend scene as standard keyframes.
"""
from pathlib import Path
import math,sys,os,time,json,argparse,hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import direction as D
import numpy as np
from render import signature

def v(seq):return [round(float(x),9) for x in seq]
def mm(x):return round(float(x),9)

def camera(p):
    # The stage profile uses 32 mm to a Blender unit. Camera geometry still
    # follows Blender's convention of a horizontal 36 mm film gate.
    cx,cy=p.dest
    focus=(p.dist+p.focusOff)/32.
    lens=36.*p.dist/p.span
    radius=p.aperture*focus/p.focal
    aperture=min(128.,.0005*lens/radius) if radius>.00001 else 128.
    if not (.01<aperture<=128.):raise ValueError(aperture)
    return dict(pos=v(p.position/32.),axes=[v(e) for e in p.axes],
                lens=mm(lens),shift=v(((960.-cx)/1920.,(cy-540.)/1920.)),
                focus=mm(focus),fstop=mm(aperture),aim=v(np.asarray(p.aim)/32.),
                center=v(p.dest),checkpoints=[
                    dict(world=v(pt/32.),pixel=v(p.project(pt)))
                    for pt in (np.asarray(p.aim),D.KNOB,D.BUTTON,D.SLIT-D.vec(0.,p.slide+p.cell,0.))])

def take(f):
    plan=D.find(f).fn(f,float(f))
    p=plan.p
    state=dict(cell=mm(p.cell+p.slide),outer=mm(p.slide),
               focus=mm(p.focus),dial=mm(p.dial),iris=mm(p.iris),trigger=mm(p.press))
    if min(state.values())<-.00001:raise ValueError((f,state))
    return dict(film=f,scene=f-1965,view=camera(p),state=state,
                lights=dict(key=mm(p.key),fill=mm(p.fill),rim=mm(p.rim),
                            swing=mm(p.swing),strip=mm(p.lightRail),blade=mm(p.leafLight),
                            opening=mm(p.opening),power=mm(p.silkPower),
                            flash=mm(p.flash),expose=mm(p.exposure)))

TITLE={1966:'Glass',2048:'Aperture priority',2089:'Power',2110:'Stage one',
       2161:'Front cell',2212:'Focus',2293:'P28',2457:'Front view',
       2539:'Release',2598:'Exposure'}

def make(name='photography'):
    if not name.isidentifier():raise ValueError(name)
    D.load()
    guard.budget(P,10)
    path=P/'source'/(name+'.json')
    document=dict(title='Photography',first=1966,end_exclusive=2621,fps=60,
                  source_motion=signature(P/'source'/'native-motion.json'),
                  source_camera=signature(P/'source'/'native-camera.json'),
                  labels=[dict(film=f,scene=f-1965,caption=v) for f,v in TITLE.items()],
                  frames=[take(f) for f in range(1966,2621)])
    if len(document['frames'])!=655:raise ValueError('Coverage length')
    for f in document['frames']:
        if not math.isfinite(f['view']['fstop']):raise ValueError(f)
    path.write_text(json.dumps(document,allow_nan=False))
    stops=[k['view']['fstop'] for k in document['frames']]
    print(name,len(document['frames']),'frames',len(TITLE),'takes. F-stops',
          round(min(stops),3),round(max(stops),3),signature(path),flush=True)

if __name__=='__main__':make(sys.argv[1] if len(sys.argv)>1 else 'photography')

