"""Projection tests at 60 Hz. This file never creates a renderer."""
from delivery import *
import json,itertools
from math import degrees
from dataclasses import dataclass
from machine import CW,CH,CT

GUIDE=np.array([(-CW/2,-CH/2,CT/2),(CW/2,-CH/2,CT/2),(-CW/2,CH/2,CT/2),(CW/2,CH/2,CT/2),
                (0.,0.,0.),(0.,-.5*CH,0.),(0.,.5*CH,0.),(-.5*CW,0.,0.),(.5*CW,0.,0.)])
@dataclass
class Sheet:
    frame:float
    points:object
    angle:float
    index:float
    bg:float
    @property
    def facing(self):
        return abs(self.angle)<90.
    @property
    def slot(self):
        return int(np.floor(self.index+.5)) if self.facing else -1
    @property
    def width(self):
        return float(np.linalg.norm(self.points[8]-self.points[7]))
    @property
    def height(self):
        return float(np.linalg.norm(self.points[6]-self.points[5]))
    @property
    def x(self):return float(self.points[4,0])
    @property
    def y(self):return float(self.points[4,1])

def sheet(t):
    if t<1800:pose,act=deliver(t)
    elif t<2222:pose,act=standalone(t)
    else:pose,act=partners(t)
    world=(act.cardMat if act.cardMat is not None else ry(-act.turn))
    offset=np.array(act.cardOffset)+np.array((.0,act.feed,.0))
    eye=np.array(pose.a)+pose.mat()[2]*pose.focal/pose.s
    points=GUIDE@world.T
    z=act.curl*np.clip((points[:,1]+CH*.5)/CH,0.,1.)**2
    points[:,2]+=z
    ray=(eye-offset)@world
    theta=degrees(atan2(-ray[0],ray[2]))+act.tiltBias
    slot=float(np.clip((22.78-theta)/43.*11.,0.,11.))
    return Sheet(t,pose.point(points+offset),theta,slot,act.bg)

def delta(before,after):
    a=after.angle-before.angle
    wrapped=a-360.*round(a/360.)
    return float(np.max(np.linalg.norm(after.points[:4]-before.points[:4],axis=1))),wrapped

def row(t):
    item=sheet(t)
    dist,turn=delta(sheet(t-1),item)
    print(f'{t:6.1f} {item.x:6.1f} {item.y:6.1f} {item.width:7.1f} {item.height:6.1f} {item.angle:7.2f} {item.index:5.2f} {item.slot:2d} {dist:5.1f} {turn:5.2f} {item.bg:5.3f}')

def report():
    table=[sheet(k) for k in range(1800,2363)]
    def at(f):return table[f-1800]
    sections=[]
    for lo,hi in [(1800,1882),(1882,1969),(1969,2050),(2050,2175),(2175,2222),(2222,2300),(2300,2363)]:
        turns=[]
        for slot,g in itertools.groupby(table[lo-1800:hi-1800],key=lambda it:it.slot):
            items=list(g)
            turns.append([slot,items[0].frame,items[-1].frame])
        transitions=[delta(at(k-1),at(k)) for k in range(max(lo,1801),hi)]
        maxima=np.max(np.abs(transitions),axis=0)
        diffs=np.abs(np.diff(transitions,axis=0))
        peaks=np.argmax(diffs,axis=0)+max(lo,1801)+1
        sections.append(dict(first=lo,end=hi,slots=turns,peak_motion=maxima.tolist(),
                            peak_acceleration=diffs.max(0).tolist(),acceleration_frames=peaks.tolist()))
    return sections

def sample_corners():
    print(' frame center(x,y)    width height   angle slot  #  step   yaw field')
    for t in (1799,1800,1810,1837,1867,1882,1916,1949,1967,1968,1969,1970,1993,2015,2049,2050,2051,2087,2175,
            2219,2220,2221,2222,2223,2224,2225,2246,2268,2286,2316,2354,2362):row(t)
def save(name):
    data=report()
    for q in data:
        print(q['first'],q['end'],'peak acc',np.round(q['peak_acceleration'],3).tolist(),q['acceleration_frames'],'exposures',[(i,b-a+1) for i,a,b in q['slots']])
    if name:
        (P/(name+'.json')).write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':
    sample_corners()
    save(sys.argv[1] if len(sys.argv)>1 else None)
