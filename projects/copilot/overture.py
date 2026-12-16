"""From the pressed Tab to six pairs and an editable line of Python."""
from rhetoric import *
from geometry import point
import entry
from entry import LEFT

def camera(q):
    # The first camera runs along real edge embossing, over the curl, then
    # levels off on six matched prints. z interpolates geometrically.
    tug=ramp(q,-18.,49.)
    turn=ease(q,23.,112.,1.83)
    catch=pulse(q,78.,18.)
    kick=pulse(q,109.,11.)
    push=ramp(q,99.,162.)
    incision=ease(q,128.,197.,2.15)
    orbit=1.-turn
    return view(mix(788.+101.*tug,960.,turn),
                mix(199.+83.*tug,540.,turn),
                zoom(7.21-.88*tug,1.083,turn)*(1.+.117*catch-.019*kick-.057*push+.108*incision),
                -12.*orbit+39.*catch,(-21.+tug*9.)*orbit+27.*catch,
                (-2.-12.*tug)*orbit-19.*catch,
                mix(1420.,2190.,turn))
def angle(q,style):
    into=step(q,-6.,46.)
    arrive=ease(q,14.,53.,1.93)
    leave=1.-arrive
    glide=pulse(q,14.,13.)
    pulse1=pulse(q,2.,2.8)
    stock=camera(q)
    if style==0:return stock
    f=1170.+148.*into
    target=point(2,plane=f)
    if style in (1,4):
        yaw=-22.+9.*into
        pitch=-9.-11.*into
        roll=-19.+6.*into
        offset=(4.5-16*into,-2.4+5.8*into)
        z=22.94-4.9*into+1.6*glide
    if style==2:
        yaw=15.+12.*into
        pitch=-32.-13.*into
        roll=-8-13*into
        offset=(3.8-12*into,.8+4.3*into)
        z=24.2-6.1*into
    if style==3:
        yaw=-8.+5.*into
        pitch=-15.-8.*into
        roll=-25.+26*into
        offset=(13.-28*into,5.9-10*into)
        z=19.2+5.8*glide
    if style==5:
        yaw=-11.+12.*into
        pitch=6.-29.*into
        roll=-23.+11.*into
        offset=(6.-19.*into,-3.+9.*into)
        z=26.2-6.1*into+.45*glide
    if style==6:
        yaw=-24.+19.*into
        pitch=-12.-5.*into
        roll=-12.+6.*into
        offset=(6.-15.*into,-3.+9.*into)
        z=30.3-9.2*into
    # Match the shot's angular trajectory exactly after the stamp has passed.
    tug=ramp(q,-18.,49.)
    turn=ease(q,23.,112.,1.83)
    catch=pulse(q,78.,18.)
    yaw=mix(yaw,-12.*(1.-turn)+39.*catch,arrive)
    pitch=mix(pitch,(-21.+tug*9.)*(1.-turn)+27.*catch,arrive)
    roll=mix(roll,(-2.-12.*tug)*(1.-turn)-19.*catch,arrive)
    return view(mix(target[0]+offset[0],stock['aim'][0],arrive),
                mix(target[1]+offset[1],stock['aim'][1],arrive),
                zoom(z*(1.-.025*pulse1),stock['extent'][1],arrive),
                yaw,pitch,roll,mix(f,stock['extent'][0],arrive),depth=target[2]*leave)
def imprint(st,q,style):
    st.open()
    rotate=ramp(q,31.,86.)*(1.-ramp(q,86.,122.))
    press=ease(q,129.,182.,2.01)
    settle=pulse(q,180.,12.)
    clear=ease(q,226.,283.,2.08)
    advance=step(q,0.,139.)
    gap=168.*press+8.*settle+632.*clear
    if q>=136. and q<247.:caption(st,q)
    st.press.draw(q/60.,angle(q,style),split=(0.,0.),spread=(0.,0.),light=.29+.18*step(q,0.,38.)+.52*ease(q,33.,112.)-.81*ease(q,117.,210.),
                  slit=gap,curl=.64*rotate,wind=advance*.7,release=clear*2.,
                  amount=1.,stamp=1.,study=style)

class Rail:
    def __init__(self,st):
        self.st=st
        self.ctx=st.ctx
        self.p,self.mesh=st.lens.program('scoreline.frag','scoreline.vert',12,135)
    def show(self,tex,q,cam):
        z,center=entry.SMALL,entry.INSET
        corner=(-LEFT/z,540.-center/z,0.)
        dims=(1920./z,1080./z)
        if q>=273.:
            self.st.draw(tex,dims,corner,anchor=(0.,0.),camera=cam)
            return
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

def intro(st,q,style=4):
    if q<217.:
        imprint(st,q,style)
        return
    if q>=363.:
        entry.first_edit(st,q)
        return
    if not hasattr(st,'rail'):st.rail=Rail(st)
    bg=ramp(q,247.,266.)
    st.open(tuple(mix(i,31.,bg) for i in (8,12,16)))
    if q>=239.:
        lens=entry.page_lens(q)
        tex=st.make('shell',(1920,1080),st.res,entry.shell)
        st.rail.show(tex,q,lens)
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

def stills(keys,prefix='overture-a'):
    st=Stage(Device())
    for k in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:intro(st,t*60.),k/60.)
        Image.fromarray(p).save(OUT/(f'{prefix}-{k}.png'))
if __name__=='__main__':stills([0,24,46,57,76,108,148,162,183,211,235,254,273])
