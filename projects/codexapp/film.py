"""Editorial position. Zero-based 60 Hz. All geometry is continuously sampled."""
from signature import *
HOLD_RESULT=17.
PROOF_EDGE=DOCK+HOLD_RESULT
CARET_CONTACT=TAPIN+HOLD_RESULT
ENDPOINT=DROP+HOLD_RESULT
def local_frame(f):
    if f<DOCK:return f
    if f<PROOF_EDGE:return DOCK
    return f-HOLD_RESULT*(1.-smooth(f,ENDPOINT,2542.))
def bridge_pointer(scene,f,t):
    # Return to the app with a mouse, clear of the symbol's hit-test rectangle.
    if f<=2286. or t>2356.:return
    q=scene.ui
    cam,limit,lead=ask_look(q,2356.)
    x,y=point(cam,231.,791.)
    k=coast(f,2286.,2356.+HOLD_RESULT)
    mx,my=arc((1769.,837.),toward_input(x,y),k,-66.,-47.)
    q.pointer(mx,my,88.,False,.0,smooth(f,2286.,2303.))
    scene.flush()
def cut(scene,f,variant=2):
    t=local_frame(f)
    # The geometry has a handed 17-frame pause. Independent micro-motion stays on the source clock.
    caret(scene,t,variant)
    bridge_pointer(scene,f,t)
def source_light(f):
    v=1.
    if f<69.:x,y,z,_,v,_=showpage(None,f).cursor
    elif 1012.<f<1040.:
        x,y=site_cursor(LEAVE,(.246,.39))
        u=coast(f,1012.,1040.)
        x+=43.*(1.-u);y+=17.*(1.-u)
        z=83.
        v=smooth(f,1019.,1036.)
    elif 1040.<=f<1081.:
        cam=view_at(f,0)
        x,y=site_cursor(cam,exit_tip(f))
        z=83.
    elif 1183.<=f<1385.:
        cam=view_at(f,0)
        x,y=site_cursor(cam,sweep(f))
        z=mix(76.,98.,sin(pi*ramp(f,1183.,1385.)))
    else:return NEUTRAL
    return (x,y,z,.912*v)

class Movie(Stage):
    def stage(self,t):
        self.needle=source_light(t*60.)
        cut(self,t*60.)
def marks(scene,f):cut(scene,f,2)
if __name__=='__main__':
    posebook(marks,'clock',[
        [1959,1973,1982,1989,2001,2013,2024,2035,2047],
        [2253,2278,2293,2309,2325,2341,2357,2371,2381],
        [2392,2417,2440,2463,2477,2486,2492,2503,2549]])
