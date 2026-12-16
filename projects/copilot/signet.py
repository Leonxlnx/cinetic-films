"""Turn the original print and read its reverse. Every plane has two sides."""
from stage import *
from register import PRESS,press_motion
from press import controls
from paper import fan,edge
from rhetoric import IVORY
HERO=1974
FINISH=2616
SIGN=(627,100,88)
SUB=(475,100,38)
GRAPHITE=0x080C10
SHEET=0xF5F7F1

def folds(c,x,y,dx,dy,shape=0,mode=0):
    # The print on the back is made from the same cubic rulings as its front.
    c.save()
    c.translate(x,y)
    c.scale(dx,dy)
    c.translate(-960.,-540.)
    for sign,colors in [(-1,(0x0F8A32,0x0FBF3E,0xB7FF51,0x07482E)),(1,(0x5942D0,0x725AFF,0xBA82FF,0x3E297F))]:
        for i,strip in enumerate(fan(12)):
            for margin in range(2):
                start,stop=strip[margin:margin+2]
                a,b=[edge(u,sign,shape) for u in (start,stop)]
                p=sk.Path().moveTo(*a[0]).cubicTo(*a[1],*a[2],*a[3]).lineTo(*b[3]).cubicTo(*b[2],*b[1],*b[0]).close()
                b0,b1,b2,b3=colors
                if mode==1:
                    b0,b1,b2,b3=(0x121B13,0x193120,0x020705,0x09110B)
                if margin:
                    pal=[b3,b0,b1]
                else:pal=[b1,b0,b2]
                ink=paint()
                ink.setShader(sk.GradientShader.MakeLinear([a[0],b[3]],[m|0xff000000 for m in pal],[0.,.31,1.]))
                c.drawPath(p,ink)
    c.restore()
def label(c,version):
    base=[SHEET,0x0FBF3E,0x090D12,SHEET][version]
    c.clear(0xff000000|base)
    ink=IVORY if version==2 else GRAPHITE
    if version==0:
        folds(c,960.,-145.,1.62,1.,.04)
        folds(c,960.,1242.,1.62,1.,.04)
        text(c,'GitHub Copilot',960.,462.,188.,ink,SIGN,-.008,.5)
        text(c,'Next edit suggestions',960.,670.,89.,ink,SUB,-.007,.5)
    if version==1:
        text(c,'GitHub',158.,348.,221.,ink,SIGN,-.008)
        text(c,'Copilot',158.,561.,221.,ink,SIGN,-.008)
        text(c,'Next edit suggestions',166.,803.,72.,ink,SUB,-.007)
        folds(c,1515.,535.,.593,.82,.19,1)
    if version==2:
        text(c,'GitHub Copilot',960.,448.,190.,ink,SIGN,-.008,.5)
        text(c,'Next edit suggestions',960.,666.,87.,0xADF76B,SUB,-.007,.5)
    if version==3:
        folds(c,960.,302.,.387,.387,.91)
        text(c,'GitHub Copilot',960.,628.,188.,ink,SIGN,-.008,.5)
        text(c,'Next edit suggestions',960.,820.,81.,ink,SUB,-.007,.5)

def sheet(st,edition):
    return st.make('verso-'+str(edition),(1920,1080),st.res,lambda c:label(c,edition))

def signature(st,q,style=0):
    if q<HERO:
        press_motion(st,q)
        return
    st.open()
    breathe=ramp(q,HERO,2102.)
    wind=ease(q,2064.,2217.,2.34)
    turn=step(q,2186.,2364.)
    settle=ease(q,2343.,2482.,1.97)
    away=ramp(q,2477.,2616.)
    swing=sin(pi*wind)
    # Retain the fully opened print inside the frame on its return swing.
    drift=swing*cos(pi*wind)
    fall=pulse(q,2275.,56.)
    tension=1.-settle
    z=1.028-.028*ramp(q,HERO,2047.)+.064*ramp(q,2047.,2115.)+.129*swing+.07*fall+.013*away
    # The final load transfers from outside leaves to the center crease.
    # Keep the wordmark rigid and let the printed ends absorb the recoil.
    easeOut=ease(q,2254.,2356.,1.95)*(1.-ease(q,2355.,2495.,1.73))
    wake=pulse(q,2478.,37.)*(1.-ramp(q,2509.,2585.)) if q>=2254. else 0.
    lift=pulse(q,2477.4,8.6)
    tilt=easeOut*mix(1.,-.12,step(q,2271.,2463.))
    position=view(x=960.+86.*swing+9.*drift+(13.*easeOut+1.81*wake),
                  y=540.+11.*swing+12.*drift-(6.5*easeOut+.88*wake),
                  z=z+(.093*easeOut-.0045*lift+.0075*wake),
                  yaw=-28.*swing+8.*fall+3.1*tilt,
                  pitch=16.*swing+14.*fall-1.6*tilt,
                  roll=23.*swing-6.*fall-.82*tilt,
                  d=2300.-450.*swing)
    paper=sheet(st,style) if q>=2186. else None
    depth=.53-.53*ramp(q,HERO,2047.)+ramp(q,2047.,2126.)
    shine=1.13-1.11*ramp(q,HERO,2204.)+.91*turn
    nextTurn=max(-1.,(q-2186.)/74.)
    st.press.draw(q/60.,position,split=(1.,1.),spread=((1.-wind)*1.36,)*2,
        stagger=.031*(1.-wind),light=shine,wind=1.+wind,curl=-.38*swing,amount=depth,
        turnPages=(nextTurn,.109,.123,.66*fall),rear=paper,tension=tension,pressSheet=(1924.,1082.25),
        seamStyle=4 if q>=2186. else 0)

def stills(keys,name='close-a'):
    st=Stage(Device())
    for k,i in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:signature(st,t*60.,i),k/60.)
        Image.fromarray(p).save(OUT/(f'{name}-{k}-{i}.png'))
