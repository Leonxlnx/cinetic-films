"""Compare the white paper rim with independently integrated contact strips.
Only the rolling stock and two flat backing values enter this optical test.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from PIL import Image,ImageDraw
from plates import *
from exposure import scene_white,display_white,plan

WW,HH=156,104
SW=scene_white(np.arange(256,dtype=np.float32)/255.)
RESP=("line","silk","milk","shine")


def pose(t):
    return stock_pose(float(t))


def strip(t,x0,y0,scale,response,bright):
    size=HH*scale,WW*scale,4
    a=np.empty(size,np.uint8)
    panel=skia.Surface(a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=panel.getCanvas()
    c.clear(argb(0xE2E1E0 if bright else BLACK))
    c.scale(scale,scale)
    c.translate(-x0,-y0)
    y,n,lhs,rhs,radius=pose(t)
    outline=path([(-6,-8),(1926,-8),(1926,rhs),(-6,lhs)])
    cast=linear((960,y),(960+n[0]*117,y+n[1]*117),[(0,0,.68),(.18,0,.36),(.44,0,.124),(1,0,0)])
    c.drawPath(path([(-6,lhs),(1926,rhs),(1926,rhs+145),(-6,lhs+145)]),cast)
    floor=linear((960-n[0]*radius,y-n[1]*radius),(960,y),
        [(0,PAPER),(.17,0xF9F8F5),(.48,0xFFFFFF),(.74,0xF1EFEB),
         (.91,0xD6D1CA),(.971,0xC4BDB3),(1,0x9E988D)])
    c.save()
    c.clipPath(outline,skia.ClipOp.kIntersect,True)
    rect(c,-4,-4,W+4,H+4,floor)
    c.restore()
    lip(c,y,n,lhs,rhs,response)
    return SW[a[:,:,1]]


def test(f,x,bright,scale,count,variant):
    apex,normal,l,r,radius=pose(f)
    left=x-WW//2
    top=round(mix(l,r,(x+6)/1932)-HH*.5)
    delta=np.arange(count,dtype=np.float32)-(count-1)*.5
    weights=.83+.17*np.cos(2*np.pi*delta/count)
    w=weights/weights.sum()
    blend=np.zeros((HH*scale,WW*scale),np.float32)
    offset=plan(f).shutter/count
    for j,d in enumerate(delta):blend+=w[j]*strip(f+float(d)*offset,left,top,scale,variant,bright)
    if scale>1:blend=blend.reshape(HH,scale,WW,scale).mean(axis=(1,3))
    return np.rint(255*display_white(blend)).astype(np.uint8)


def compare():
    poses=[(1615,1470,False),(1623,1222,True),(1635,1021,False),
           (1638,1681,True),(1640,1282,False),(1648,518,False)]
    opts=[("line",5),("silk",5),("milk",5),("shine",5),("line",9),("silk",9),("milk",9),("shine",9)]
    poster=Image.new("L",((WW+7)*(1+len(opts)),(HH+22)*len(poses)),48)
    labels=ImageDraw.Draw(poster)
    stats=[]
    for j,state in enumerate(poses):
        f=state[0]
        master=test(*state,4,19,"line")
        pos=(2,j*(HH+22))
        poster.paste(Image.fromarray(master),pos)
        labels.text((2,pos[1]+HH+2),f"{f}   4x19",fill=224)
        entries=[]
        sel=(master>20)&(master<185)
        for k,(style,taps) in enumerate(opts,1):
            arr=test(*state,1,taps,style)
            x=k*(WW+7)
            poster.paste(Image.fromarray(arr),(x,pos[1]))
            error=np.abs(arr.astype(np.int16)-master)[sel]
            metrics=(float(np.mean(error)),float(np.percentile(error,95)),float(np.max(error)))
            entries.append(metrics)
            labels.text((x,pos[1]+HH+2),f"{style} {taps}   {metrics[0]:.1f} {metrics[1]:.0f}",fill=224)
        stats.append(entries)
    mean=np.mean(stats,axis=0)
    for opt,r in zip(opts,mean):print(opt, np.round(r,2),flush=True)
    poster.save(ROOT/"review"/"rim.png")


if __name__=="__main__":compare()
