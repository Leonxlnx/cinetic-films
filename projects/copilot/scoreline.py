"""One physical opening between the words and the active line of code."""
from groove_camera import *
import entry
from entry import TOPBAR,LEFT,TOP,ROW

# Main variants use an independent editor text zoom. Only complete lines
# are scrolled away, so the top of the file stays true to the open program.
CHOICES=[(.466,0),(.594,2),(.646,2),(.712,3)]

def geometry(mode):
    z,start=CHOICES[mode]
    center=TOPBAR+(TOP-.5-start)*z*ROW
    return z,center
def shell(st,mode):
    size,inset=geometry(mode)
    def draw(c):
        with patch.multiple(entry,SMALL=size,INSET=inset):entry.shell(c)
    return st.make('file-'+str(mode),(1920,1080),st.res,draw)

def through(q,mode):
    z,center=geometry(mode)
    Z=(960.-LEFT)/z
    Y=540.-(center-540.)/z
    p=ease(q,296.,373.,2.22)
    focus=ease(q,238.,280.,1.98)
    strike=pulse(q,249.,14.)
    motion=pulse(q,335.,12.)
    shift=(1.-p)
    v=zoom(1.055,z,focus)
    x=mix(916.,Z,focus)
    y=mix(540.,Y,focus)
    # Match the original tight shot exactly once the edit is in focus.
    x=mix(x,917.,p)
    y=mix(y,548.,p)
    x+=5.8*ramp(q,250.,304.)-3.5*ramp(q,332.,397.)
    y-=3.*ramp(q,285.,324.)
    roll=1.28*motion-1.6*strike
    pitch=6.9*pulse(q,329.,17.)-4.1*strike
    yaw=-4.*pulse(q,324.,16.)+2.5*strike
    v=zoom(v,1.121,p)
    return view(x,y,v,yaw,pitch,roll)

class Rail:
    def __init__(self,st):
        self.st=st
        self.ctx=st.ctx
        self.p,self.mesh=st.lens.program('scoreline.frag','scoreline.vert',12,135)
    def show(self,tex,mode,q,cam):
        z,center=geometry(mode)
        corner=(-LEFT/z,540.-center/z,0.)
        dims=(1920./z,1080./z)
        if q>=273.:
            self.st.draw(tex,dims,corner,anchor=(0.,0.),camera=cam)
            return
        if mode==1:
            edge=step(q,239.,271.)
            length=mix(-98.,max(center,1080.-center)/z+12.,edge**1.61)
        else:
            edge=step(q,239.,272.)
            a=ramp(q,239.,248.)
            b=step(q,247.,272.)
            length=mix(-105.,72.,a)+(max(center,1080.-center)/z+13.)*b**1.48
        travel=sin(pi*edge)
        tex.use(0)
        send(self.p,**cam,dims=dims,corner=corner,seam=center/z,opening=length,
            radius=66.+16.*travel,drift=74.*travel,bank=39.*travel,icon=0,shine=1.-ramp(q,243.,276.))
        self.ctx.enable_only(gl.BLEND)
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.mesh.render(instances=2)
        self.ctx.enable_only(gl.NOTHING)

def caption(st,q):
    press=typecase(st)
    open_=(q-144.)/30.
    close=(241.-q)/20.
    shine=-.36+1.86*step(q,166.,229.)
    tilt=pulse(q,164.,23.)+pulse(q,236.,15.)
    press.line([('Change',IVORY),('one',ACID),('thing.',IVORY)],960.,530.,175.,
             q,open_,close,delay=.73,wave=.23+.64*tilt,sweep=shine,
             camera=view(z=1.+.012*ramp(q,150.,239.)),space=-.012)

def lead(st,q,style=1,rail=2):
    if q<217.:
        imprint(st,q,style)
        return
    if not rail:
        send(st.press.p,study=0)
        intro(st,q)
        return
    if q>=363.:
        entry.first_edit(st,q)
        return
    if not hasattr(st,'rail'):st.rail=Rail(st)
    bg=ramp(q,247.,266.)
    st.open(tuple(mix(i,31.,bg) for i in (8,12,16)))
    if q>=239.:
        lens=through(q,rail)
        st.rail.show(shell(st,rail),rail,q,lens)
        if q>350.:
            im=st.ui('before',top='6',mode='before',hot=TOP,blink=1.)
            st.full(im,camera=lens,opacity=ramp(q,350.,362.))
    if q<247.:caption(st,q)
    if q<283.:
        clear=step(q,242.,273.)**1.55
        gap=168.+632.*clear
        st.press.draw(q/60.,camera(q),split=(0.,0.),spread=(0.,0.),light=.18,
                      slit=gap,curl=0.,wind=.7,release=clear*2.,
                      amount=1.,stamp=1.,study=style)
def frames(keys,gate=480):
    st=Pilot(Device(gate))
    for k,i in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:lead(st,t*60.,1,i),k/60.)
        Image.fromarray(p).save(OUT/f'rail-{i}-{k}.png')

if __name__=='__main__':frames([(k,i) for i in (1,2,3) for k in (248,258,278,313)])
