"""Source-faithful Slack type, portrait crops and reaction controls."""
from pathlib import Path
import math,sys
from functools import lru_cache
from dataclasses import dataclass
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
sys.path.insert(0,str(PROJECT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(PROJECT.parents[1]/'cinetic-studio'/'scripts'))
import lettering
import cv2
import numpy as np
import skia as sk
cv2.setNumThreads(1)
from .conversation import *
from movement import Motion,curve,interp,smooth,soft,bound,finish,Page,tone,inkpaint,blend,rectangle,left,keep

BACK=0x07090C
PAPER=0xF5F7FA
BODY=0xECEFF3
NOTE=0xA3A6AD
MENTION=0x80C7F7
CHIP=0x12374A
REACT=0x232933
TEAL=0x54B9A6
DARK=0x243A39
EDGE=0x8ACEFF
COLD=0x81BADD
SKY=0x7CACD0
CYAN=0x53DFF5
WHITE=0xFFFFFF
SIZE=70.
BASE=142.
X=170.
PICS=PROJECT/'signal'/'source'/'people.png'
BOT_PIC=PROJECT/'product'/'profile-launch-tile.png'
EMOJI={'heart':'2764','up':'1f44d','check':'2705','clap':'1f44f'}
LINEAR=sk.SamplingOptions(sk.FilterMode.kLinear)
CUBIC=sk.SamplingOptions(sk.CubicResampler.Mitchell())

@lru_cache(maxsize=3)
def image(source):
    pic=sk.Image.MakeFromEncoded(sk.Data.MakeWithCopy(source.read_bytes()))
    if pic is None:raise ValueError(source)
    return pic

def picture(g,i,x=0.,y=0.,size=136.):
    canvas=g.canvas
    dest=rectangle(x,y,size,size)
    if i<0:
        canvas.drawImageRect(image(BOT_PIC),dest,CUBIC)
        return
    pic=image(PICS)
    w=pic.width()*.25
    h=pic.height()*.25
    src=rectangle((i%4)*w+6.,(i//4)*h+6.,w-12.,h-12.)
    with g.clip(x,y,size,size,size*.181):
        canvas.drawImageRect(pic,src,dest,CUBIC)
    g.area(x+.52,y+.52,size-1.04,size-1.04,WHITE,.14,rad=size*.181,stroke=1.04)

@lru_cache(maxsize=8)
def glyph(name):
    svg=HERE/'reactions'/(EMOJI[name]+'.svg')
    dom=sk.SVGDOM.MakeFromStream(sk.MemoryStream(svg.read_bytes()))
    if dom is None:raise RuntimeError('SVG unavailable')
    dom.setContainerSize(sk.Size.Make(36.,36.))
    return dom

def reactions(g,msg):
    for i,(name,count) in enumerate(msg.reactions):
        x,y=X+i*152.,175.
        g.area(x,y,140.,68.,REACT,rad=34.)
        with g.group(x+18.,y+10.,48./36.):
            glyph(name).render(g.canvas)
        g.center(str(count),40.,x+99.,y+34.,'message',0xC5C9CE)

@dataclass(frozen=True)
class Composition:
    author:object
    time:object
    body:object
    badge:float|None
    width:float
    height:float

@lru_cache(maxsize=164)
def layout(msg):
    author=left(msg.name,X,52.,65.6,'sender')
    marker=author.ink[2]+26. if msg.user<0 else None
    clock_x=author.ink[2]+29. if marker is None else marker+127.
    stamp=left(msg.stamp,clock_x,52.,43.9)
    line=left(msg.text,X,BASE,SIZE)
    return Composition(author,stamp,line,marker,
             math.ceil(max(stamp.ink[2],line.ink[2])+6.),250. if msg.reactions else 168.)

def byline(g,msg):
    design=layout(msg)
    picture(g,msg.user)
    g.text(design.author,PAPER)
    if design.badge is not None:
        x=design.badge
        g.area(x,1.,107.,59.,0x33373D,rad=9.)
        g.center('APP',39.5,x+53.5,30.5,'sender',0xCFD2D7)
    g.text(design.time,NOTE)

def wording(g,msg):
    line=layout(msg).body
    if msg.text.startswith(TAG):
        phrase=line.select(TAG)
        l,u,r,d=phrase.ink
        g.area(l-10.,BASE-61.5,r-l+20.,84.,CHIP,rad=11.)
        g.text(phrase,MENTION)
        g.text(line.select(msg.text[len(TAG):].strip()),BODY)
    else:g.text(line,BODY)

def row(g,msg):
    byline(g,msg)
    wording(g,msg)
    reactions(g,msg)

START=675
STOP=1068
ENTER=Motion(214.,428.)
LEAVE=Motion.pinned(960.,540.,88./SIZE,*layout(ANSWER).body.anchor())

def pose(g,msg,where):
    with g.group(where.x,where.y,where.k):row(g,msg)

def boundary(g,last=False):
    g.clear(BACK)
    pose(g,ANSWER if last else QUESTION,LEAVE if last else ENTER)

def coverage():
    src=image(PICS)
    assert src.width()==1254 and src.height()==1254
    for msg,position in [(QUESTION,ENTER),(ANSWER,LEAVE)]:
        obj=layout(msg)
        print(msg.text,np.round(position.box(obj.body.ink),2),'baseline',position.map(0.,BASE)[1])
    print('enter',ENTER,'leave',LEAVE,'threads',len(THREADS),'messages',sum(map(len,THREADS)))
