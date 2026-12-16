"""Transcribe contacts from the actual changing stride and incline."""
from pathlib import Path
import math,sys,subprocess as sp
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import json,numpy as np
from cut import *
from stride_check import toes

def track(b):
    t=(b-52.)*4/7
    stage=arrival(b,52.,53.52,2.1)
    breakaway=pulse(b,64.,.71)
    phase,rate,airborne=bound(b)
    travel=(366.52+49.95*cos(t*1.41)/rate)/1.14
    th=-6.+4*sin(t*2.7)-10*breakaway
    taking_off=ease(b,67.17,68.61,1.78)
    h=125*airborne+123*taking_off
    return toes(phase,th,travel)[:,1]*1.14+h
if __name__=='__main__':
    a=number(52.);z=number(68.)
    j=np.arange(a,z)
    q=np.stack([track(beat(i/60.)) for i in j])
    old=[c['frame'] for c in json.loads((D/'cues.json').read_text('utf8')) if 'Grass contact ' in c['action']]
    on=np.min(q,axis=1)<4.
    intervals=np.flatnonzero(on & (~np.r_[False,on[:-1]]))
    for k in intervals:
        end=k
        while end+1<len(j) and on[end+1]:end+=1
        nearest=min(old,key=lambda c:abs(c-j[k]))
        print(f'{j[k]} b{beat(j[k]/60):.3f} through b{beat(j[end]/60):.3f} {end-k+1}f    old {nearest}-{j[k]}={nearest-j[k]}')
    print('Old',[(i,round(beat(i/60),2),round(q[i-a].min(),1) if i>=a else None) for i in old])

