from stage import *
from math import *
def hit(b,onset,len=.31,left=.13):
    return soft(b,onset-left,onset)*(1.-soft(b,onset,onset+len))
def burst(caps,x,z,width,frame,opacity,mirror=False):
    height=abs(width)*.58
    sign=-1. if mirror else 1.
    caps.append(((x+width*.005,-height*.42,z),(width*sign,height),frame,opacity))
def bounce(p):
    return .69*sin(2.94*p)*exp(-1.1*p)
def pass_through(studio,b):
    # The long axis of the ice O is the gate between two scales.
    portal=-.32278803571428566*1.65
    glyphs=[];spray=[]
    warm=ease(b,-1.62,-.87)
    boom=hit(b,-3.,.46,.13)
    close=soft(b,-3.19,-1.04)
    hinge=ease(b,-3.57,-1.91)
    rotate=soft(b,-2.61,-.58)
    if b<-.66:
        size=1.65
        for i,(layer,x,y,w,h,span) in enumerate(studio.layouts[0]):
            p=b+7.86-.29*i
            rise=ease(p,-.47,.52)
            shake=bounce(max(p-.27,0.))*(1.-hinge)
            lift=(rise-1.)*2.12+shake
            lift+=(1.-hinge)*(.068*sin(b*2.3-i*1.73)-.14*boom)+.034*(1.-rise)
            dx=.52*sin(i+2.17)*(1.-rise)
            pos=(x*size+dx,.78+lift,(.145*cos(i*1.53+b*.82)+.17*shake)*(1.-hinge))
            angle=((4.*sin(b-i*1.38)+44.*shake+8.*boom)*(1.-hinge),
                (4.4*sin(b*.74+i)+((i-1.6)*33.)*(1.-rise))*(1.-hinge),
                (.84*sin(2*b-i)+((i-1.6)*6.)*shake)*(1.-hinge))
            glyphs.append(Glyph(layer,pos,angle,(size,size,size)))
            frame=44.-(p+.45)*12.
            burst(spray,x*size,.52+.22*(i%2),3.7+.3*(i%2),frame,.88,i%2==1)
        burst(spray,-1.08,-.18,7.88,36.-(b+8.)*10.,.83)
        burst(spray,1.52,-.65,7.27,33.-(b+7.37)*8.,.95,True)
    if b>=-1.88:
        size=1.48
        for i,(layer,x,y,w,h,span) in enumerate(studio.layouts[1]):
            p=b-[0.,.20,.46,.74][i]
            impact=hit(b,3.,.43,.20)
            groove=hit(b,5.,.53,.20)
            recent=hit(p,.52,.33,.41)
            rise=soft(p,-.18,.44)
            hop=.45*max(0.,1.-((p-.64)/.63)**2)
            roll=(1.-ease(p,-.18,.93))*58.*(-1. if i%2 else 1.)
            lift=(rise-1.)*1.78+hop+.084*sin(2*b-i)+.19*groove-.19*impact
            wobble=sin(max(0.,p-1.24)*8.)*exp(-1.8*max(0.,p-1.24))
            pulse=1.+.14*recent-.17*impact+.098*groove-.14*wobble
            dx=.15*sin(i*1.86)*(1.-rise)
            pos=(x*size*1.025+dx,(y+.472)*size*pulse+lift,-6.12+.108*cos(i*1.6+b*.9)+.09*hop)
            angle=(6.*sin(b-i*1.38)+roll*.65+16.*wobble+8.*impact,
                   5.*sin(b*.74+i)+roll*.54-7.*groove,
                   2.67*sin(2*b-i)+roll*.39+7.*wobble+4.*groove)
            glyphs.append(Glyph(layer,pos,angle,(size/pulse**.30,size*pulse,size/pulse**.5),impact))
            burst(spray,x*size,-6.78,4.87,(p+.57)*18.,1.16,i%2==1)
            burst(spray,x*size,-5.58,2.65+.37*cos(i), (p-.50)*16.,.66,i%2==0)
            burst(spray,x*size,-5.42,2.30+.68*sin(i*1.79), (b-2.54)*18.+i*2.,.57,i%2==0)
        burst(spray,1.12,-6.62,8.79,(b+.51)*17.,1.1)
    if b<-1.39:
        groove=soft(b,-8.04,-4.11)
        lateral=sin(1.-groove*1.38)
        camera=(mix(2.35*lateral,portal,hinge),mix(.45+groove*.84,.78,hinge),
                  mix(4.93-groove*.53,-.351,close))
        aim=(mix(.09*lateral,portal,hinge),mix(.73,.78,hinge),-2.*hinge)
        fov=68.-6.*groove+19.*rotate
        roll=mix(-13.4,1.96,groove)-18.*rotate
    else:
        p=b+1.39
        spread=soft(p,.26,1.92)
        dolly=soft(b,.18,4.82)
        orbit=soft(b,3.42,7.62)
        angle=radians(27.5*(1.-dolly)-31.7*orbit)
        radius=5.68-dolly*.81+.18*sin(2.16*b)
        camera=(mix(portal,sin(angle)*radius,spread),
                mix(.78,.575+dolly*.71+.31*orbit,spread),
                mix(-.014-.46*(1.-exp(-3.64*p)),cos(angle)*radius-6.12,spread))
        aim=(mix(portal,0.,spread),mix(.78,.78-.127*dolly,spread),mix(-2.,-6.12,spread))
        fov=62.+19.*rotate-19.*soft(b,-.29,3.48)
        roll=1.96-18.*rotate+19.*soft(b,-.28,2.1)-6.*orbit
    spray.sort(key=lambda i:i[0][2])
    secs=-b*BEAT*.71 if b<0. else b*BEAT
    sun=(mix(-.39,.33,warm),mix(.26,.17,warm),-1.)
    return Scene(secs,warm,camera,aim,fov,glyphs,roll=roll,splash=1.21*hit(b,1.9,1.5,2.5)+boom,
      breaker=.36*hit(b,-7.2,1.72,.87),shade=1.,light=sun,spray=tuple(spray))

