from iron import *
from rhythms import exterior_gate,Gate,MID_X,MID_Y,DX,PAPER
from repetitions import START

def prepare_stage(studio):
    fit(studio);four_fixtures(studio)
    from switches import core
    studio.factories.update(core())

def gater(gate,fov=59.):
    w=1920./(gate.z*DX)
    aim=((gate.x-MID_X)/DX,(MID_Y-gate.y)/DX,0.)
    return orbit(aim,w/(2.*tan(radians(fov/2.))),0.,90.,0.,fov,0.)
def slide(a,d,p):
    return a+(d-a)*p
def vector(a,d,p):
    return tuple(slide(x,y,p) for x,y in zip(a,d))
def advance(b,start,end):
    return .86*soft(b,start,end)+.14*u(b,start,end)
def studio_keys(b):
    begin=exterior_gate(24.)
    g_in=gater(begin);g_out=gater(START)
    flat=(1.-soft(b,24.,25.27))+soft(b,35.04,36.)
    if b<28.:
        arrive=soft(b,24.,27.72)
        motion=smooth(b,24.,27.96,1.78)
        rise=advance(b,24.,28.)
        aim=vector((0.,0.,0.),(-6.19,-.494,.312),motion)
        cam=orbit(aim,slide(g_in.pos[2],4.974,motion),-24.8*arrive,
                  89.999-63.7*arrive,-8.7*rise,59.-6.7*arrive,.023*rise)
    elif b<30.:
        # Keep the optical axis moving along the playing row. The drum
        # pulses are heard on the same sixteenths as the physical descent.
        t=advance(b,28.,30.)
        x=-7.42+(b-28.)*3.89
        aim=(x,-.69,.363)
        cam=orbit(aim,5.398-1.621*t,-31.+18.*t,21.+9.*t,2.1-9.*t,54.-7.*t,.024)
    elif b<32.:
        t=advance(b,30.,32.)
        aim=(.55+(b-30.)*.052,-.927,.34+.054*t)
        cam=orbit(aim,2.638+.59*t,14.-37.*t,6.+13.5*t,6.52-9.71*t,41.+5.*t,.026)
    else:
        t=advance(b,32.,35.06)
        pull=smooth(b,34.4,36.,1.62)
        aim=vector((-4.761+.53*t,.303,.27),(.0,.0,.0),pull)
        cam=orbit(aim,slide(8.82+.64*t,g_out.pos[2],pull),(15.-19.*t)*(1.-pull),
                  slide(54.+15.*t,89.999,pull),(-7.+4.*t)*(1.-pull),slide(56.,59.,pull),.012*(1.-pull))
    smoothness=soft(b,24.02,27.23)*(1.-soft(b,34.82,35.96))
    lift=.698+.115*soft(b,27.58,28.7)
    ex=Exposure(gain=1.,grain=2.2*(1.-flat),vignet=.395*(1.-flat),key=(-.71,.343,.9),target=(0.,0.,.21),extent=17.981,
                dimmer=.88,flat=flat,profile=2,background=(.0048,.0052,.00566,0))
    return cam,ex,Sounding(),pads(b,smoothness,lift,scan=1.,flat=flat)

