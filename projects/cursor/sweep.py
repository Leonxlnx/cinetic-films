"""Pointer exposure checks for the final native pass. No pictures are drawn."""
from common import *
import intro, request, question, design, conditional, wetland, keep, sign, movie
from point import Spot,route,FIRST_PASS,curve,lerp,hypot,sin,cos,ease
from math import radians
import statistics

def arrow_open(f):
    left=960.-intro.TITLE.width*intro.TITLESIZE*.5-11.
    return Spot(lerp(1920.-left,left,intro.fast(f,99.,134.)),540.)

def first(f):return route(f,FIRST_PASS)
def ask(f):return route(f,question.QUERY_TRACK)
def high(f):return route(f,question.HIGH_TRACK)
def approaching(f):
    p=wetland.pressure_arrow(-35.)
    q=ease(f,1984.,1999.,(.54,.005,.32,1.))
    x,y=curve((586.,765.),(726.,690.),(p.x-29.,p.y+98.),p.pair(),q)
    return Spot(x,y,lerp(-17.,p.angle,q),lerp(1.37,p.scale,q))
def in_air(f):return wetland.pressure_arrow(f-2034.)

def edge(f):
    org,size=intro.title_place(f)
    k=size/intro.HEADSIZE
    return Spot(org[0]+intro.HEAD.cx*size+k*intro.printhead.front_x(f),540.)
def next_line(f):
    u=ease(f,172.,201.,(.51,.035,.28,1.))
    center=lerp(540.,422.,u)
    size=lerp(intro.PRINTSIZE,108.,u)
    org=intro.PRINT.locate(size,960.,center)
    x1=org[0]+intro.PRINT.ink[2]*size+18.
    x0=960.-intro.morph.A.width*intro.morph.START*.5-13.
    x,y=curve((x1,center),(x1,center+106.),(x0,553.),(x0,635.),intro.fast(f,171.,190.))
    return Spot(x,y)
def old_wipe(f):
    x=lerp(1927.,-17.,ease(f,269.,295.,(.54,.012,.26,1.)))
    return Spot(x,540.)
def leave(f):return Spot(960.,lerp(1100.,-22.,intro.fast(f,2377.,2406.)))
RANGES=(
 ('last_page',2378,2406,leave),
 ('ink',36,54,edge),
 ('caret',171,191,next_line),
 ('reversal',269,296,old_wipe),
 ('paint',0,98,intro.opening_arrow),
 ('select',98,135,arrow_open),
 ('Agent',326,496,request.arm),
 ('run',716,903,first),
 ('question',903,1020,ask),
 ('edit',1020,1135,question.gesture),
 ('higher',1260,1310,high),
 ('Design',1310,1637,design.probe),
 ('approach',1985,1999,approaching),
 ('landing',1999,2076,in_air),
 ('fold',2076,2129,keep.pull_cursor),
 ('Keep',2180,2390,keep.decision_cursor),
 ('finish',2412,2592,sign.pull_coat),
)
def sweep(p0,p1):
    def xy(p,x,y):
        a,b=p.scale*cos(radians(p.angle)),p.scale*sin(radians(p.angle))
        return p.x+a*x-b*y,p.y+b*x+a*y
    def speed(x,y):
        u,v=xy(p0,x,y)
        s,t=xy(p1,x,y)
        return hypot(u-s,v-t)
    return max(speed(*xy) for xy in ((0,0),(27,68),(49,39),(0,57)))
def measure():
    stats={}
    for name,start,end,get in RANGES:
        values=[]
        for f in range(start,end):
            w,n=movie.profile(f,'draft')
            if n==1:continue
            length=sweep(get(f-w/2),get(f+w/2))
            if length<.1:continue
            values.append([f,n,round(length,3),round(length/n,3)])
        large=sorted(values,key=lambda z:-z[3])
        stats[name]=dict(maximum=large[0],most_separated=large[:3],
              dense_where=[q[0] for q in values if q[3]>2.35],samples=values)
        print(name,large[:2],stats[name]['dense_where'])
    return stats
from shutter import proposed,SLEW
def edge_error(width,taps):
    # A fine vertical edge across a white selection stroke. Calculate the
    # worst brightness error against a continuous box-filtered shutter.
    import numpy as np
    dx=1./32.
    positions=np.arange(-width*.5-2.,width*.5+2.,dx)
    def spread(n):
        u=(np.arange(n)*2.+1.-n)/n
        center=(.881+.119*u*u)*u*width*.5
        return np.clip(positions[:,None]-center[None,:]+.5,0.,1.).mean(1)
    reference=spread(511)
    delta=spread(taps)-reference
    return round(float(220.*np.max(abs(delta))),2)
def compare(stats):
    extra=sum(proposed(f,movie.profile(f,'draft')[1])-movie.profile(f,'draft')[1] for f in range(2700))
    report=dict(extra_samples=extra,changes={})
    for key,v in stats.items():
        f,taps,width,gap=v['maximum']
        new=proposed(f,taps)
        if new==taps:continue
        width1=width*SLEW[f]/movie.profile(f,'draft')[0] if f in SLEW else width
        row=dict(frame=f,span=[width,round(width1,3)],taps=[taps,new],
             edge_peak_codes=[edge_error(width,taps),edge_error(width1,new)])
        report['changes'][key]=row
        print(key,row)
    print('Additional native samples',extra)
    return report
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='compare':
        save('proofs/edge-error.json',compare(load('proofs/sweep.json')))
    else:save('proofs/sweep.json',measure())
