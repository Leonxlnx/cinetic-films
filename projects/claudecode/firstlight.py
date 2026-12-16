"""Keep both banks in shot, bringing the ends through one another to open a sentence."""
from opening import *
from contours import expose,DEFAULTS

def contact(t):
    give=9.*wind(36.,57.,t,.47,2.45)
    old=flanks(t)['gap']+give
    if t<57.:return old
    if t<75.:
        start=337.+8.*sin(.061*t)+give
        return start-(start+18.)*rise(57.,75.,t,2.35)
    u=unit(75.,86.,t)
    return -18.-46.5*11.*u*(1.-u)**2-1492.*smooth(u)

def collision(t):
    if t<67.:
        out=flanks(t)
        out['tip']=contact(t)
        return out
    if t>=86.:
        return aperture(t)|dict(count=14)
    cover=wind(67.,86.,t,.56,2.42)
    prior=DEFAULTS|flanks(t)
    late=DEFAULTS|aperture(t)
    out={}
    for key in DEFAULTS:
        if key in ('dark','mid','hot','lip'):
            out[key]=mix(prior[key],late[key],cover)
        else:
            out[key]=lerp(prior[key],late[key],cover)
    out['count']=14
    out['details']=500
    out['tip']=contact(t)
    out['wall']=wind(74.85,85.4,t,.482,2.39)
    out['fade']=max(.0,prior['fade']*(1.-wind(76.,84.,t,.56,2.81)))
    return out

def banks(t,style=1):
    base=collision(t)
    phase=wind(72.,85.,t,.55,2.52)
    if style==1:base['mirror']=phase
    elif style==2:base['lead']=-.247*phase
    return base

def opening_word(c,t):
    alpha=visible(t,89.,95.,158.,166.)
    if alpha<.001:return
    # Stay in the approaching input when its upper rule enters. The first
    # typed word arrives to the left of the departing line.
    def y(f):return 532.+34.*wind(153.,168.,f,.56,2.4)
    thought(c,HEADING,x=X+18.*(1.-fall(81.,102.,t)),y=y(t),size=79.,alpha=alpha,
            shift=(velocity(lambda f:-18*fall(81.,102.,f),t),velocity(y,t,.31)),soft=2.*(1.-alpha))

def plate_at(t):
    p=wind(139.,191.,t,.404,2.50)
    return stage(x=X,y=Y-110.*(1.-p),z=1.+.475*(1.-p))

def negative(c,t):
    if t>=144.:
        back=wind(144.,192.,t,.48,2.74)
        plate=plate_at(t)
        c.world('BE583F','E99068',lamp=(1090,260,1160,810),shade=.078,grain=.021)
        full_terminal(c,t,plate,text_alpha=ramp(154.,171.,t),welcome_alpha=ramp(156.,171.,t),
                      body=mix('221F1E',CLI_BG,back))
        if t<190.:
            c.lens(grain=.001,path=StageExposure(plate_at,t,.231,.146))
    else:
        carry=wind(131.,144.,t,.52,2.25)
        c.world(mix('151414','221F1E',carry),mix('2C2523','221F1E',carry),lamp=(1100,485,930,780),
                grain=.011*(1.-carry),shade=.062*(1.-carry))

def exposed(c,a,t,style=1,stock=.0,pigment=.0,shutter=.357):
    if t>=190.:
        from opening import show as prior
        prior(c,a,t)
        return
    negative(c,t)
    if t<73.:
        early=fall(-7,33,t,4.4)
        lock(c,y=530.+6.*(1.-early),alpha=1.-ramp(60.5,68.5,t))
    opening_word(c,t)
    expose(a,lambda q:banks(q,style),t,shutter=shutter,taps=54.,stock=stock,pigment=pigment)

def show(c,a,t):
    stock=.78
    transmission=.21+.12*crest(46.,75.,106.,t)
    curve=visible(t,63.,73.,86.,93.)
    def paint(f,span):exposed(c,a,f,1,stock,transmission,span)
    # The crossing approaches 300 projected pixels per frame in some of
    # the outer slopes. Subdivide only that exposure. Text stays registered.
    if 64.<=t<=92.:c.shutter(paint,t,.357+.148*curve)
    else:paint(t,.357)

