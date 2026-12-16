"""Second Tab lands and the two rows line up."""
from stage import *
FPS=60.
BASE_BEAT=60./93.
FIRST=1452
LAST=2010
PRESS=1548
LATCH=1703
SWING=1858

def key_motion(st,q,x=1606.,y=523.,hue=1.,cam=None):
    if q< -62. or q>26.:return
    arrive=ease(q,-62.,-31.,1.95)
    lead=pulse(q,-29.,4.7)
    a=1.-arrive
    b=ease(q,10.,27.)
    p=ramp(q,-5.,-.2)*(1.-ramp(q,1.8,9.5))
    weight=ramp(q,-61.7,-52.)*(1.-ramp(q,9.3,22.))
    st.key(x+462.*a-18.*lead+56.*b,y-69.*a+26.*b,
           (.87+.11*a-.024*p)*(1.-.085*b),15.1*a-1.42*lead-3.1*b,p,weight,hue,cam)

def proof_camera(q):
    r=ramp(q,-170.,-35.)
    p=pulse(q,1.,3.8)
    review=ease(q,-229.,-157.,2.16)*(1.-ease(q,-134.,-65.,1.95))
    wide=1.028+.017*r+.004*p
    z=wide+.426*review
    x=960.+9.*r
    # Keep both digits of 23 inside the gate during the push. Anchor the
    # zoom to the left of the 2, then settle between lines 22 and 25.
    if review>0.:x=110.+(x-110.)*wide/z
    return view(x,540.-5.*r+2.*p+111.*review,z)

def ink_motion(st,q):
    # The two states meet at the physical contact of the second key.
    f=q-PRESS
    c=proof_camera(f)
    st.open((31,31,31))
    if f<.5:
        im=st.ui('review',top='12',row=BOTTOM+.24,mode='review',hot=BOTTOM,insert=1.,hint=1.)
    else:
        im=st.ui('accept',top='12',bottom='12',row=BOTTOM+.24,mode='blank',hot=BOTTOM,blink=1.)
    st.full(im,camera=c)
    key_motion(st,f,cam=c)
    if f>=.5:
        x,w=caret(BOTTOM,'12')
        st.draw(st.glyph('12'),(180,143),(x+.5*w,540.-.24*ROW,0.),ink=Number,camera=c)

def press_motion(st,q):
    f=q-PRESS
    settle=ease(f,89.,170.,2.08)
    follow=ramp(f,89.,198.)
    relief=ramp(f,153.,243.)
    breathe=ramp(f,178.,283.)
    paperOpen=ease(f,269.,427.,2.26)
    lift=pulse(f,351.,37.)*(1.-ramp(f,387.,426.))
    fall=ease(f,352.,426.,2.25)
    turn=1.-settle
    st.open()
    # The camera shifts just enough to keep all 24 tips in the gate.
    # Turn off the local opening as the next camera takes over at f1974.
    drive=ramp(f,236.,263.) if round(q)<1974 else 0.
    corr=lift if round(f)>=236 and round(q)<1974 else 0.
    aim=view(x=960.+120.*turn-74.*lift+98.*corr,
             y=540.+63.*turn+41.*lift-82.*corr,
             z=1.+1.81*turn+.125*settle-.097*relief+.265*lift-.135*corr,
             yaw=-18.*turn-26.*lift,
             pitch=-39.*turn-18.*lift,
             roll=7.*turn-20.*lift,
             d=2300.-890.*turn-620.*lift)
    # By f=170 both rows are twelve, registered and quiet enough to count.
    slit=23.*(1.-settle)+26.*lift
    split=clip((f-82.)/38.+.03)*2.34
    stagger=.0756 if f<160. else .0
    shine=mix(.17,.95,follow)-.71*breathe+.9*paperOpen
    st.press.draw(q/60.,aim,split=(2.6,split),splitDelay=stagger,
                  spread=(.31*turn+paperOpen*1.36,.31*turn+paperOpen*1.36),
                  stagger=.031*paperOpen,light=shine,slit=slit+356.*(1.-ease(f,57.,89.,1.62)),
                  wind=paperOpen,curl=.41*turn+lift,amount=(1.-.47*fall),
                  ctrl=(f,.62*drive,.85*drive))
