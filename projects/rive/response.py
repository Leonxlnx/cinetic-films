"""Recover the two musical controls from the finished picture.

A horizontal section through the center of the playing button has four
crossings. The center gap depends only on the high register. The outside
width depends on both controls, and is linear in the bass once the high
contribution has been removed. This inverse is evaluated on actual decoded
pixels. Only the shot's programmed center and scale are used from the film.
No expected sound level enters the inverse.
"""
from desk import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import floor

def observation(mask,x0,y0,height,width,f):
    from performance import camera
    x,y,h,_=camera(f)
    # Use three adjacent native rows, or one row at thumbnail size.
    mid=round(y*height/1080-.5)-y0
    radius=1 if height>650 else 0
    row=np.median(mask[max(0,mid-radius):mid+radius+1,:],axis=0)>128
    center=round(x*width/1920)-x0
    ids=np.flatnonzero(row)
    left=ids[ids<center];right=ids[ids>=center]
    if min(len(left),len(right))<2:return None
    scale=width/1920*h/960
    inward=.5*(right[0]-left[-1]-1)/scale
    outward=.5*(right[-1]-left[0]+1)/scale
    # In the original vector profile, the inside changes from 74 to 204 units.
    # The outer radius changes from 350 to 590 on bass or to 256 on treble.
    top=(inward-74)/130
    low=(outward-350+94*top)/240
    return dict(bass=round(float(low/.70),5),highs=round(float(top/.62),5),
           inner_units=round(float(inward),3),outer_units=round(float(outward),3))
def metric(wanted,found):
    p=np.asarray(wanted)
    q=np.asarray(found)
    delta=q-p
    return dict(r=round(float(np.corrcoef(p,q)[1,0]),6),mae=round(float(np.mean(abs(delta))),5),
        median=round(float(np.median(delta)),5),p95=round(float(np.percentile(abs(delta),95)),5),
        maximum=round(float(np.max(abs(delta))),5))
def measured_trace(sample,ids):
    # The decoded level analysis runs at 500 Hz. Evaluate at frame centers.
    return np.interp(np.asarray(ids)*500./60,np.arange(len(sample)),sample)
def plot(rows,label):
    face=ImageFont.truetype(str(A/'Inter.ttf'),19)
    small=ImageFont.truetype(str(A/'Inter.ttf'),14)
    specs=ImageFont.truetype(str(A/'Mono.ttf'),14)
    bg='#121215';white='#F3F4F4';muted='#A9A9B2';accent='#FFA956';blue='#5BC4FF'
    graphic=Image.new('RGB',(1416,774),bg)
    pen=ImageDraw.Draw(graphic)
    pen.text((34,26),'What if play listened back?',white,font=face)
    pen.text((34,58),'Actual 60 fps picture, sound and scale. The two complete control views are shown at equal time scale.',muted,font=small)
    pen.line((866,42,899,42),white,3)
    pen.text((907,31),'Decoded audio',white,font=small)
    pen.line((1057,42,1090,42),accent,3)
    pen.text((1098,31),'Picture at source size',accent,font=small)
    pen.line((1267,42,1300,42),blue,3)
    pen.text((1308,31),'192 px',blue,font=small)
    fs=rows['ids']
    for i,name in enumerate(('bass','highs')):
        y=114+319*i
        color=accent if not i else '#F36398'
        if i:
            pen.line((1057,48,1090,48),color,2)
        pen.text((34,y),('Bass    39–115 Hz' if not i else 'Highs    5,120–13,600 Hz'),white,font=face)
        pen.text((353,y+4),'Shape recovered from '+('outside width and center gap' if not i else 'the center gap'),muted,font=small)
        for start,end,offset in [(1391,1471,0),(1578,1626,80)]:
            x=34+10*offset+49*(offset>0)
            yy=y+49
            w=(end-start)*10
            pen.rectangle((x,yy,x+w,yy+188),'#1A1A20')
            for n in range(5):pen.line((x,yy+14+40*n,x+w,yy+14+40*n),'#2B2A31',1)
            for k in range(0,end-start,12):
                pen.line((x+k*10,yy,x+k*10,yy+188),'#24242C',1)
                pen.text((x+k*10,yy+199),str(start+k),muted,font=specs)
            for values,ink,width in [(rows['audio'][name],white,4),(rows['full'][name],color,2),(rows['tiny'][name],blue,1)]:
                points=[(x+10*(f-start)+4,yy+174-160*max(-.075,min(1.075,v))) for f,v in zip(fs,values) if start<=f<end]
                if len(points)>1:pen.line(points,ink,width,joint='curve')
        pen.text((34,y+276),f"Correlation to decoded score    {rows['main_width']} px    {rows['stats'][rows['main_width']][name]['r']:.4f}                  390 px    {rows['stats']['390'][name]['r']:.4f}                  192 px    {rows['stats']['192'][name]['r']:.4f}",muted,font=specs)
    graphic.save(P/f'{label}-response-trace.png')
def audit(path,features,label):
    observed=read(path)
    widths=sorted(observed.keys(),key=int,reverse=True)
    intersections=set.intersection(*(set(int(f) for f,v in observed[w].items() if v is not None) for w in widths))
    ids=sorted(intersections)
    if len(ids)<3:return dict(status='too few complete scan lines',frames=len(ids))
    sample={key:measured_trace(features[i,1],ids) for i,key in enumerate(('bass','highs'))}
    stats={}
    all_values={}
    for w in widths:
        values={name:[observed[w][str(f)][name] for f in ids] for name in sample}
        stats[w]={name:metric(sample[name],values[name]) for name in sample}
        all_values[w]=values
    info=dict(ids=ids,audio={k:[round(float(x),6) for x in v] for k,v in sample.items()},
        main_width=widths[0],stats=stats,full=all_values[widths[0]],tiny=all_values[widths[-1]])
    save(N/f'{label}-response-inverse.json',info)
    plot(info,label)
    summary=dict(observations=len(ids),scheduled=128,metrics=stats)
    print('inverse from picture',len(ids),[(w,k,v['r']) for w,s in stats.items() for k,v in s.items()],flush=True)
    return summary
