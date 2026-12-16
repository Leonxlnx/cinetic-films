"""The signature, the working CLI, and a single caret crossing into sound."""
from interface import *

FIRST_TAPS=(163,165,166,168,170,172,174,175,177,179,180,183,185,187,188,190,192,193,195,197,199,201,203,205,207,209)
assert len(ASK)==len(FIRST_TAPS)
PROMPT_SIZE=62.

def flanks(t):
    slam=wind(57.,79.,t,.72,2.46)
    away=rise(58.,80.,t,2.35)
    early=fall(-7,33,t,4.4)
    shine=velvet(3.,72.,t)
    pulse=crest(5.,20.,39.,t)
    gap=337+118*(1.-early)+8.*sin(t*.061)-677.*slam
    amp=407+80.*(1.-early)+51.*pulse+585.*away
    tilt=20.+5.*cos(t*.065)-21.*away
    y=545-28*(1.-early)-18*away
    return dict(y=y,gap=gap,fade=401.-282.*slam,width=1130.,height=amp,depth=537.,pitch=tilt,
            fan=237-126.*away,yaw=-4.+2.*sin(t*.08),drift=.066,
            tint=.50,count=14,offset=.493-.026*(1.-early)+.00013*t,reach=.535,
            blur=.093+.018*pulse,soften=.41,edge=1.91,
            mid='B8462D',hot='F87550',lip='FFCEA8',fiber=.21,
            highlight=-320.+2735.*shine,spread=433)

def intro(c,a,t):
    c.world('151414','2C2523',lamp=(1100,485,930,780),grain=.011,shade=.062)
    away=rise(58.,80.,t,2.35)
    early=fall(-7,33,t,4.4)
    if t<73:
        lock(c,y=530.+6.*(1.-early),alpha=1.-ramp(64.,72.,t))
    a.light(**flanks(t))
    shutter=abs(velocity(lambda f:wind(57.,79.,f,.72,2.46)*677.-118.*fall(-7,33,f,4.4),t,.39))
    if shutter>.5 or away>.02:
        c.lens(shift=(.0,.0,-shutter/510.,.002*away),spot=(X,Y,250.*(1.-away),460.))

def aperture(t):
    opening=wind(75.,101.,t,.264,2.91)
    exit=ramp(144.,197.,t)
    depth=lerp(650.,510.,ramp(84.,153.,t))
    opening=-560.+712.*opening+733.*wind(141.,189.,t,.36,2.8)
    peak=651.-244.*exit
    return dict(x=X,y=Y,gap=0.,fade=.01,width=1510,height=peak,depth=depth,pitch=6.+3.*sin((t-77.)*.028),
            roll=0.,yaw=-7.+2.*ramp(91.,173.,t),offset=.398+.00025*(t-76.),reach=.53,
            blur=.089+.022*ramp(81.,137.,t),soften=.39,drift=.080,tint=.48,count=13,wall=1.,
            aperture=opening,decay=.04,edge=2.13,dark='3A1714',mid='AC3828',hot='F96E4A',lip='FFCDA7',
            fiber=.26,highlight=1160.-1290.*ramp(82.,185.,t),spread=503.)

def recess(c,a,t):
    exit=ramp(144.,197.,t)
    y=Y-8.
    c.world('151414','2C2523',lamp=(1100,485,930,780),grain=.011,shade=.062)
    alpha=visible(t,80.,89.,160.,170.)
    if t>=144:
        # The graphite negative space was the terminal's drawing surface.
        back=wind(144.,192.,t,.48,2.74)
        plate=stage(x=X,y=Y+92.*(1.-back),z=1.+.305*(1.-back))
        c.world('BE583F','E99068',lamp=(1090,260,1160,810),shade=.078,grain=.021)
        full_terminal(c,t,plate,text_alpha=ramp(157.,184.,t),welcome_alpha=ramp(159.,180.,t),
                      body=mix('221F1E',CLI_BG,back))
    if alpha>.001:
        thought(c,HEADING,x=X+18.*(1.-fall(81.,102.,t)),y=y-.5*exit,size=79.,alpha=alpha,
                shift=(velocity(lambda f:-18*fall(81.,102.,f),t),.0),soft=2.*(1.-alpha))
    # Top and bottom cut edges advance at the same time but at different rates.
    a.light(**aperture(t))
    shutter=velocity(lambda f:712.*wind(75.,101.,f,.264,2.91)+733.*wind(141.,189.,f,.36,2.8),t,.38)
    if shutter>.7:
        c.lens(shift=(0.,shutter,0.,0.),spot=(X,Y,55.,400.))

def full_terminal(c,t,plane=flat,text_alpha=1.,welcome_alpha=1.,body=CLI_BG):
    count=sum(t>=k for k in FIRST_TAPS)
    c.use(plane)
    chrome(c,body=body)
    shell(c,alpha=.94*welcome_alpha,size=50.)
    welcome(c,alpha=welcome_alpha,size=58.)
    shortcuts(c,alpha=.83*text_alpha,size=35.)
    prompt(c,count=count,alpha=text_alpha,size=PROMPT_SIZE)
    c.use()

def type_in(c,a,t):
    c.world('BE583F','E99068',lamp=(1090,260,1160,810),shade=.078,grain=.021)
    full_terminal(c,t)

def aim(t):
    # Hold the prompt's > at exactly the same x and y through the cut.
    # Settle on the visible sentence and leave the last typed cell in view.
    home=wind(234.,289.,t,.382,2.52)
    level=wind(234.,278.,t,.405,2.45)
    z=1.209+.026*ramp(234.,290.,t)
    centre=319.+PROMPT_SIZE*prompt_metrics(ASK)[2]
    x=lerp(260.,960.+z*(260.-centre),home)
    return stage(x,lerp(618.,536.,level),z,ox=260.,oy=618.)

PICK_UP=397.
KEY_BAR=224
BRAKE=2.4
def nominal(t,bar=KEY_BAR,aperture=BRAKE):
    """Normal playback speed, stopping with the tip on the selected sample."""
    at=(bar+.5)/320.
    if t>=PICK_UP:return at
    slope=1./(60.*LENGTH*BEAT)
    if t<=PICK_UP-aperture:
        return at+slope*(t-PICK_UP+.5*aperture)
    u=(t-PICK_UP+aperture)/aperture
    # Integral of one minus smoothstep. The phase stays strictly monotone.
    return at+slope*aperture*(u-u**3+.5*u**4-.5)

def fraction(t):return nominal(t)

def catch(t):
    """Same x coordinate as the terminal's insertion point until the handoff."""
    app=aim(t)
    n=sum(t>=k for k in FIRST_TAPS)
    x=app(319.+PROMPT_SIZE*prompt_metrics(ASK)[0][n]+4.,618.)[0]
    return lerp(x,160.+1600.*fraction(t),wind(294.,320.,t,.435,2.47))

class Lift(NamedTuple):
    seed: float
    ratio: float
    feather: float
    end: float

LIFT=Lift(300.75,.53,206.,298.)

class Contact(NamedTuple):
    shoulder: float
    occlusion: float
    gain: float
    light: float

CONTACT=Contact(9.,.57,.82,.74)

def bloom_profile(t,hand=None):
    """Keep the ink the moving caret leaves in its wake.

    The leading edge follows the caret. The trailing edge belongs to the
    actual position where it lit, before the head crossed that bar.
    """
    hand=LIFT if hand is None else hand
    v=1760.*wind(299.,342.,t,.416,2.35)
    if not hand:return v,73.+198.*ramp(305.,324.,t),.0
    head=catch(t)
    left=head-v
    right=catch(hand.seed)+hand.ratio*v
    centre=.5*(left+right)
    return max(.0,.5*(right-left)),lerp(hand.feather,hand.end,ramp(305.,324.,t)),centre-head

def prompt_frame(c,t,pl,focus):
    # Keep the actual input contour exactly registered at the first keypress.
    # Its upper edge moves to the ruler and its lower edge to the baseline of
    # the player's head. Only the upper rule stays visible when marks appear.
    if not 292.<=t<324.:return
    a,b=pl(207.,538.)
    r,d=pl(1713.,698.)
    op=wind(292.,319.,t,.458,2.47)
    widen=wind(293.,318.,t,.44,2.58)
    relax=wind(293.,309.,t,.48,2.48)
    x=lerp(a,160.,widen)
    right=lerp(r,1760.,widen)
    y=lerp(b,307.6,op)
    base=lerp(d,785.6,op)
    thickness=lerp(2.3*pl.a[0],1.48,relax)
    radius=19.*pl.a[0]*(1.-relax)
    tint=mix(mix('696967',CORAL,focus),'965539',ramp(294.,307.,t))
    c.box(x,y,right-x,base-y,tint,1.-ramp(297.,315.,t),r=radius,
          outline=thickness,plane=flat)
    c.box(x+radius,y,right-x-2.*radius,thickness,'C67850',.56*visible(t,298.,312.,314.,324.),
          plane=flat)

def ink_layer(c,a,t,slice_width=None):
    c.world(CLI_BG,shade=0.,grain=.004)
    v=wind(294.,320.,t,.435,2.47)
    q=sum(t>=k for k in FIRST_TAPS)
    pl=aim(t)
    px,py=pl(319.+PROMPT_SIZE*prompt_metrics(ASK)[0][q]+4.,618.)
    head=catch(t)
    focus=crest(286.,294.,302.,t)
    def blade(usual):
        return usual if slice_width is None else min(usual,slice_width)
    prompt_frame(c,t,pl,focus)
    c.use(pl)
    if t<308.:
        # The Return action pulls the entered text up into the stream.
        prompt(c,count=q,caret=0.,size=PROMPT_SIZE,focus=focus,y=618.-164.*rise(291.,310.,t,2.26),dx=(head-px)/pl.a[0],
               alpha=1.-ramp(294.,305.,t),field=float(t<292.),mark=1.-ramp(294.,301.,t),
               blur=(velocity(catch,t,blade(.37))/pl.a[0] if t>291. else .0,
                     velocity(lambda f:-164.*rise(291.,310.,f,2.26),t,blade(.47))))
    c.use()
    reach=wind(292.,319.,t,.458,2.47)
    mark=(head-160.)/1600.
    amber=visible(t,299.,312.,344.,361.)
    initial=PROMPT_SIZE*1.15*pl.a[0]
    length=lerp(initial,496.,reach)
    sub=lerp(py,537.6,reach)
    flag=12.*ramp(306.,319.,t)
    line=lerp(6.*pl.a[0],4.,v)+crest(290.,296.,307.,t)*4.
    smear=velocity(catch,t,blade(.216)) if t>291. else .0
    if 291.<t<332.:
        shine=visible(t,291.,302.,319.,332.)
        c.rect(head,sub,139.,length*.78,'B24427',.113*shine,r=44.,soft=107.)
        c.rect(head,sub,41.,length*.91,'D15A34',.18*shine,r=17.,soft=40.)
        c.rect(head,sub,line+10.,length+4.,'FF7746',.36*shine,soft=15.,blur=(smear,.0))
    if t>=301.:
        bloom,falloff,shift=bloom_profile(t)
        a.ui(mark,y=537.6,line=0.,ruler=ramp(305.,319.,t),done='EF8160',ahead='89513D',
             pin='FFB089',scale='CF8564',polish=.73*amber,
             grow=(bloom,falloff,.15,amber),growth_shift=shift)
    pen=mix(mix(CORAL,'FFD09E',v),'FFF0CA',crest(295.,308.,321.,t))
    if 300.<t<319.:
        # A bright source has a much wider footprint in the negative than
        # the narrow strip it resolves into at rest. The shade is in front
        # of the paper, underneath the light. Both share its swept path.
        amount=visible(t,300.,305.,312.,319.)
        path=abs(velocity(catch,t,.304))
        line+=max(.0,path-line)*CONTACT.gain*amount
        if CONTACT.occlusion>.0:
            c.rect(head,sub,line+2.*CONTACT.shoulder,length,'401509',
                   CONTACT.occlusion*amount,blur=(smear,.0),soft=4.)
        pen=mix(pen,'FFF9ED',CONTACT.light*amount)
    growth=velocity(lambda f:wind(292.,319.,f,.458,2.47),t,blade(.329))
    lift=velocity(lambda f:12.*ramp(306.,319.,f),t,blade(.329))
    span=496.-initial
    a.ui(mark,y=sub,height=length,solo=1.,ruler=0.,pin=pen,
         pen=line,flag=flag,pin_motion=(smear,growth*(537.6-py-.5*span),growth*(537.6-py+.5*span),lift))
    if 234.<t<290.:
        c.lens(path=StageExposure(aim,t,.225,.134),grain=.001)

def request(c,a,t,style=7,study=None):
    # Separate the very fast signed tips from the aperture of the incoming
    # paper. The advancing outline and the reveal keep their own clocks.
    if 300.<=t<=324. and study!=False:
        window,n=study or (.304,13)
        c.shutter(lambda q,dt:ink_layer(c,a,q,dt),t,window,n=n)
    else:
        ink_layer(c,a,t)
    if t>=320.:
        head=catch(t)
        frac=fraction(t)
        bloom,falloff,shift=bloom_profile(t)
        c.store()
        player(c,a,frac,head=ramp(337.,346.,t),buttons=ramp(330.,339.,t),
               headerY=-19.*(1.-fall(336.,354.,t,3.8)),footerY=22.*(1.-fall(328.,349.,t,3.6)),
               options={'grow':(bloom,falloff,.15,0.),'growth_shift':shift})
        light=wind(320.,355.,t,.38,2.6)
        bright=ramp(320.,327.,t)
        amount=crest(320.,332.,350.,t)
        half=248.+440.*wind(320.,329.,t,.457,2.62)
        trail=movement(lambda f:(catch(f),537.6,1390.*wind(320.,355.,f,.38,2.6),
                                440.*wind(320.,329.,f,.457,2.62)),t,.34)
        c.join(kind=style,origin=(head,537.6),distance=-19.+1390.*light,feather=4.+8.*amount,angle=0.,
               shadow=.226*bright,lit=.145*bright,refraction=.25+.46*amount,
               extra=(half,4.2*amount,113.*amount,0.),profile=a.tex,motion=trail)

def wish(c,a,t):
    fractionNow=fraction(t)
    player(c,a,fractionNow)

def show(c,a,t):
    if t<190.:
        from firstlight import show as start
        start(c,a,t)
    elif t<234.:type_in(c,a,t)
    elif t<355.:request(c,a,t)
    else:wish(c,a,t)

