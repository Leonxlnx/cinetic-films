"""Independent check of the camera in scan.frag, in phone pixels and
cycles per video frame. These are geometric forecasts, not decoder scores."""
from math import *
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parents[2]))
import guard
guard.gentle()
import json
from statistics import median
ROOT=Path(__file__).parents[1]
def sat(x):return min(1.,max(0.,x))
def ease(a,b,t):
    v=sat((t-a)/(b-a))
    return v*v*v*(10.-v*(15.-6.*v))
def soft(a,b,t):
    v=sat((t-a)/(b-a))
    return v*v*(3.-2.*v)
def camera(t):
    turn=ease(2.07,4.27,t)
    push=ease(4.44,7.27,t)
    roll=turn*(1.-push)*(.38+sin(2.7*t)*.115-1.05+sin(1.32*t)*.20)
    tilt=turn*(1.-push)*(.78+.18*sin(1.52*t)+.185-.128*sin(1.52*t))
    magnify=exp((-.045+max(0.,t)*.024)*(1.-turn)+(5.03+.18*sin(2.45*t)+.13)*turn)
    magnify=magnify*(1.-push)+624.*push
    move=ease(1.41,3.38,t)
    cx=126.*move+turn*(1.-push)**2*((1.-turn)*20.+1.04*cos(t*2.7))
    cy=-24.*move+turn*(1.-push)**2*.76*sin(t*1.78)
    aim=-508.*ease(5.32,7.51,t)
    c=cos(roll);s=sin(roll)
    def sample(x,y):
        x-=aim
        u=c*x+s*y
        v=c*y-s*x
        z=max(.22,1.+v*tilt/1900.+u*tilt/3220.)
        return u/(z*magnify)+cx,v/(z*magnify*cos(tilt))+cy
    return sample,magnify,roll,tilt
def field(f):
    b=(f/60.-.041)*85./60.
    d=.5*85./3600.
    m0,z,roll,tilt=camera(b)
    m1=camera(b-d)[0]
    m2=camera(b+d)[0]
    reveal=soft(20.,57.,z)
    points=[]
    for j in range(9):
        for i in range(17):
            x=(i/8.-1.)*923.;y=(j/4.-1.)*498.
            l,t=m0(x,y)
            X,U=m0(x+1.,y)
            Y,V=m0(x,y+1.)
            pitch=.2/max(hypot(X-l,Y-l)*3.,hypot(U-t,V-t)*1.36)
            a,c=m1(x,y)
            u,v=m2(x,y)
            speed=hypot((u-a)*2.84,(v-c)*.93)
            cycle=max(abs(u-a),abs(v-c)*.31)
            hard=min(1.,cycle/.5)
            visible=soft(.88,3.83,pitch)
            stop=soft(.85,3.36,speed)
            passage=max(1.-visible,.666*stop)
            softedge=soft(4.236,3.504,b)
            initial=max(soft(.9,2.3,speed)*.48,soft(.046,.18,max(hypot(X-l,U-t),hypot(Y-l,V-t))*2.))
            revised=initial+(max(passage,initial)-initial)*softedge
            shutter=sin(.44*cycle*pi)/(.44*cycle*pi) if cycle else 1.
            base=reveal*(1.-initial)*abs(shutter)
            new=reveal*(1.-revised)*abs(shutter)
            # Delay exposure under high image velocity, preserving the center.
            omega=max(abs(u-a),.41*abs(v-c))
            drift=.902*soft(.268,.936,omega)
            V=max(revised,drift*soft(4.037,3.742,b))
            speeded=reveal*(1.-V)*abs(shutter)
            later=soft(31.,93.,z)*(1.-revised)*abs(shutter)
            defocus=soft(27.,67.,z)*(1.-V)*abs(shutter)
            # Through a projected 4:2:0 panel. Estimate power above Nyquist.
            weight=soft(1.54,.8,pitch)+soft(.42,.91,cycle)
            risk=weight*new**2
            original=weight*base**2
            points.append((pitch,cycle,new,risk,original,base,
                           speeded,weight*speeded**2,later,weight*later**2,
                           defocus,weight*defocus**2))
    def avg(col):return sum(r[col] for r in points)/len(points)
    center=points[len(points)//2]
    return dict(frame=f,b=round(b,3),magnification=round(z,3),center_stripe_px=round(center[0],3),
                center_cycles=round(center[1],3),median_stripe_px=round(median(r[0] for r in points),3),
                median_cycles=round(median(r[1] for r in points),3),
                contrast_before=round(avg(5),3),contrast_after=round(avg(2),3),
                residual_before=round(avg(4),4),residual_after=round(avg(3),4),
                worst=round(max(r[3] for r in points),4),
                delayed=round(avg(8),3),delayed_residual=round(avg(9),4),
                velocity=round(avg(6),3),velocity_residual=round(avg(7),4),
                both=round(avg(10),3),both_residual=round(avg(11),4))
if __name__=='__main__':
    data=[field(f) for f in range(118,291)]
    (ROOT/'cache'/'optics.json').write_text(json.dumps(data,indent=2))
    print('f / contrast old default delayed velocity both / residual old default delayed velocity both')
    for row in data:
        if 137<row['frame']<168 and row['frame']%2==0:
            print(row['frame'],*(row[k] for k in ('contrast_before','contrast_after','delayed','velocity','both','residual_before','residual_after','delayed_residual','velocity_residual','both_residual')))
    for key in ('residual_before','residual_after','delayed_residual','velocity_residual','both_residual'):
        print(key,round(sum(r[key] for r in data),4),max(r[key] for r in data))

