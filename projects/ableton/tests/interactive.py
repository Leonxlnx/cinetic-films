"""Trace the composited positions of cursor and targets through active camera moves."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from repetitions import *
import json

def gate_for(b):
    if b<18.64:return exposed_gate(b)[0]
    if b<24.:return crossing_gate(b)[0]
    if b<40.06:return snare_gate(b)[0]
    return rush_gate(b)[0]
def tip(b):
    return gate_for(b).map(interaction(b))
def describe(a,d,output):
    n=round(a*FPS*T)
    end=round(d*FPS*T)
    x0,y0=tip(a)
    for f in range(n,end):
        b=f/(T*FPS)
        x,y=tip(b)
        g=gate_for(b)
        gap=min(x-10,1920-x-85,y-10,1080-y-98)
        output.append(dict(frame=f,beat=round(b,5),x=round(x,2),y=round(y,2),
                           move=round(hypot(x-x0,y-y0),2),margin=round(gap,2),scale=round(g.z,4)))
        x0,y0=x,y

def report():
    rows=[]
    describe(6.23,18.64,rows);describe(36.16,46.86,rows)
    (C/'cursor.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    for a,d in [(6.23,7.71),(7.71,10.5),(10.5,11.58),(11.58,12.67),(12.67,15.25),(15.25,16.56),(16.56,18.64),
                (36.14,36.89),(36.89,38.85),(38.85,40.1),(40.1,43.73),(43.73,44.98),(44.98,46.86)]:
        sel=[q for q in rows if a<=q['beat']<d]
        peak=max(sel,key=lambda k:k['move'])
        edge=min(sel,key=lambda k:k['margin'])
        print(f'{a:.2f} {d:.2f} max {peak["move"]:6.2f}px per frame at b{peak["beat"]:.2f}  margin {edge["margin"]:7.1f} at b{edge["beat"]:.2f}')
    for b,i,j,v in ACTIVATE:
        x,y=tip(b)
        q,r=gate_for(b).map((U0+j*DX,row_y(i)))
        radius=gate_for(b).z*34.
        assert hypot(x-q,y-r)<radius-11.
        print(f'{b:5.2f} {NAMES[i]:12s} ({x:4.0f},{y:4.0f}) tip {hypot(x-q,y-r):3.1f} px from centre')
if __name__=='__main__':report()

