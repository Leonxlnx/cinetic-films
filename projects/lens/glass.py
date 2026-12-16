"""Frost on glass. The suspended full stop lands on the blue pupil."""
from lettering import *
IMPACT=40.
CUE=38.75
PUPIL=v(.0,337.-540.+16.*410./512.)
@cache
def lockup(n):
    page,c=sheet(1920.,1080.,n)
    c.clear(sk.ColorWHITE)
    icon=sk.Image.open(str(D/'source/play-icon.png'))
    blit(c,icon,960.-205.,337.-205.,410.)
    type_on(c,'Google Lens',960.,602.,144.,474,0x202124,track=-.018)
    type_on(c,'Translate with your camera.',960.,758.,62.,424,0x5F6368,track=-.006)
    return pixels(page)
def aim(t):
    k=ee(39.825,42.397,t)
    travel=step(38.75,40.119,t)
    angle=(1.-k)
    center=v(.0,PUPIL[1]*(1.-step(40.349,42.266,t)),.0)
    center[:2]+=v(8.,56.)*(travel-1.)
    z=math.exp(mix(math.log(9.18),.0,k))
    z*=1.-.137*(1.-travel)
    z*=1.+.0017*(1.-step(42.,44.6,t))
    cam=Eye(center,2390./z,2390.,(-28.*angle,-13.*angle,13.*angle))
    return cam
def expose(s,t,jitter=(0.,0.)):
    if 'signature' not in s.bank:s.bank['signature']=s.texture(lockup(2 if s.fine else 1))
    cam=aim(t)
    ready=step(40.309,41.372,t)
    s.start(cam,Shot(t,exposure=1.,glare=(.716-.624*step(39.897,40.172,t))*(1.-ready),rain=.0,grain=1.-.976*ready,clean=ready),jitter)
    street=s.photo('nakamise','city0.jpg',3800 if s.fine else 2240)
    x,y=cam.project(v(*PUPIL,0.))
    u=max(0.,t-CUE)
    k=step(CUE,IMPACT,t)
    radius=156.408+450.*u-316.*u*u+79.*u*u*u
    r=radius*(1.+.613*step(IMPACT,IMPACT+.165,t))
    cx=960.-91.*math.sin(k*PI)+(float(x)-960.)*k
    cy=540.-216.*math.sin(k*PI)+(float(y)-540.)*k
    s.screen(s.hdr,'mist.glsl',dict(card=s.bank['signature'],memories=street),
             source=tuple(PUPIL),bead=(cx,cy,r,t-IMPACT))
    if t<IMPACT+.171:
        s.ctx.copy_framebuffer(s.bloom,s.hdr)
        plate=s.bloom.color_attachments[0]
        s.mipmap(plate)
        s.screen(s.hdr,'brothdrop.glsl',dict(inside=plate,memories=street),closing=1.,
                 drop=(cx,cy,r,t-36.321),anchor=(cx,cy-6.*r,.0,.0),
                 landing=step(IMPACT-.019,IMPACT+.167,t))
if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='glass')
    args=parser.parse_args()
    t0=time.monotonic();s=Stage(args.width)
    for t in args.times or [38.755,39.46,40.,40.14,40.36,40.77,41.3,41.7,42.1]:
        guard.budget(D);s.frame();expose(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
        print(t,round(time.monotonic()-t0,2),flush=True)

