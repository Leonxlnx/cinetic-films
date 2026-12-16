"""Two voices arrive in register. Compare a moving bend with a two-note accent."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from glyph import *
from math import *
def pulse(t,c,w):return exp(-((t-c)/w)**2)
def S(a,b,x):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
def camera(t,x,y):
    turn=ease(t,2.07,4.27)
    roll=turn*(-.67+sin(2.7*t)*.115+sin(1.32*t)*.20)
    tilt=turn*(.965+.18*sin(1.52*t)-.128*sin(1.52*t))
    magnify=exp(mix(-.045+max(0.,t)*.024,5.16+.18*sin(2.45*t),turn))
    cx=126.*ease(t,1.41,3.38)+turn*((1.-turn)*20.+1.04*cos(t*2.7))
    cy=-24.*ease(t,1.41,3.38)+turn*.76*sin(t*1.78)
    u=cos(roll)*x+sin(roll)*y
    v=cos(roll)*y-sin(roll)*x
    z=np.maximum(.22,1.+v*tilt/1900.+u*tilt/3220.)
    return cx+u/(magnify*z),cy+v/(cos(tilt)*magnify*z)
def kinematics(x,y,t,k,style):
    # Opening silhouette and the first small roll are common to all takes.
    curl=1.-ease(t,-.17,.73)
    stagger=x/1590.
    u=1.-S(-.31+stagger*.32,.7+stagger*.32,t)
    path=sin(5.*t)*np.cos(stagger*5.2)*pulse(t,.25,.68)+cos(5.*t)*np.sin(stagger*5.2)*pulse(t,.25,.68)
    y=(y+u*(99.-68.*path))/(1.+.18*u)
    x=x/(1.+.28*u)
    h=1.-2.*k
    drive=soft(t,.049,.692)*soft(t,2.695,2.134)
    pitch=pulse(t,1.25+k*.5,.248)
    unit=x/855.
    if style==0:
        note=2.+(39.-2.*k)*curl+14.*pulse(t,1.26+k*.5,.21)
        x=x+.17*h*note
        y=y+h*note
    if style==1:
        # The two crests have the same frequency. R rises a half-beat
        # before G. The overlap travels to the o as the lens approaches.
        angle=2.76*(t-.314)-2.57*unit
        wave=np.sin(angle)
        crest=np.sin(angle-1.42*k)
        d=drive*(29.+pitch*54.)
        x=x/(1.-.032*drive*np.cos(angle))+.17*h*(2.+(39.-2.*k)*curl)+d*h*.181
        y=y/(1.+.109*drive*wave)
        y=y+drive*53.*wave+h*(2.+(39.-2.*k)*curl)+d*(.815*crest+.33*h)
    if style==2:
        # One swinging baseline with two fully separating channel planes.
        angle=2.63*(t-.305)
        swing=cos(angle)
        shift=sin(angle)
        drive=soft(t,.013,.712)*soft(t,2.661,2.043)
        hscale=1.+.173*unit*drive*swing
        x=x*hscale+.17*h*(2.+(39.-2.*k)*curl)+h*drive*(12.+17.*pitch)
        y=y*hscale-93.*drive*unit*shift+h*(2.+(39.-2.*k)*curl+drive*(22.+74.*pitch))
    if style==3:
        # The downstrokes of the two l characters take independent pitches.
        flex=np.sin(3.92*(t-.519)-2.02*unit)
        weave=drive*flex
        x=x+.17*h*(2.+(39.-2.*k)*curl)+h*weave*5.
        y=(y+weave*47.)/(1.+.18*weave)
        gate=1.-S(63.,75.,np.abs(x+143.96-k*139.))
        y=y+h*(2.+(39.-2.*k)*curl+drive*(19.+pitch*(11.+gate*133.)))
    return x,y
def picture(m,t,style,width=368):
    Y,X=np.mgrid[:width*9//16,:width].astype('f')
    X=(X+.5)*1920./width-960.;Y=(Y+.5)*1920./width-540.
    x,y=camera(t,X,Y)
    positions=[kinematics(x,y,t,k,style) for k in range(2)]
    def read(g):
        px,py=g
        u=px*1.615+m.shape[1]/2.-.5;v=py*1.615+m.shape[0]/2.-.5
        return cv.remap(m,u,v,cv.INTER_LINEAR).astype('f')/255.
    r,g=map(read,positions)
    y=np.minimum(r,g)
    base=np.array([[.038,.041,.046],[1.,.092,.147],[.053,.912,.429],[1.,.934,.074]],'f')
    color=np.stack((1.-np.maximum(r,g),r-y,g-y,y),-1)@base
    return (np.clip(color,0.,1.)*255.).astype('uint8')[:,:,::-1]
if __name__=='__main__':
    m=cv.GaussianBlur(plate('yellow',885,.009,92,8),(13,13),2.95)
    board=[]
    for b in (-.03,.263,.479,.695,1.03,1.25,1.48,1.75,2.,2.253,2.532):
        board.append(np.hstack([picture(m,b,k,320) for k in range(4)]))
    cv.imwrite(str(F/'openABC.png'),np.vstack(board),[cv.IMWRITE_PNG_COMPRESSION,1])
