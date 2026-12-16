"""The unchanged words 'a website' and 'bloom' travel from question to prompt."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from stage import *
from interface import composer,press,textcursor,PROMPT
from motion import curve
from ink_join import change as punctuation
from leading import phrase as carry_prompt

TYPE=0x141414
WEIGHT=450
SIZE=72.
TRACK=-.035
QUESTION='Can a website bloom?'
FORM=(960.,613.,3.02)
ARRIVAL=245.
DOWN=362
CUT=376

@cache(32)
def measure(s,z=SIZE,b=WEIGHT,k=TRACK):
    path,w,em=shaping(s,b,k,False)
    r=path.computeTightBounds()
    return tuple(i*z/em for i in (r.left(),r.top(),r.right(),r.bottom()))

def line_center(s,x=960.,y=540.,z=SIZE,b=WEIGHT,k=TRACK):
    l,t,r,d=measure(s,z,b,k)
    return x-(l+r)*.5,y-(t+d)*.5-z*.346

def word_width(s):
    return advance(s,SIZE,WEIGHT,TRACK)
def at(s,anchor):
    n=s.index(anchor)
    if n==0:return 0.
    return word_width(s[:n+len(anchor)])-word_width(anchor)
def question_layout():
    x,y=line_center(QUESTION)
    left=x+at(QUESTION,'?')
    dot=(left+SIZE*.2765,y+SIZE*(.346-.06))
    return x,y,dot
QX,QY,TARGET=question_layout()
PX,PY=line_center(PROMPT)

def positions(f):
    expansion=curve(f,(113,0.),(124,.043),(137,.58),(149,.933),(169,1.))
    shiftX=curve(f,(0,55.),(17,34.),(27,8.),(47,0.))
    where0=QX+at(QUESTION,'website')
    where1=PX+at(PROMPT,'website')
    bloom0=QX+at(QUESTION,'bloom')
    bloom1=PX+at(PROMPT,'bloom')
    website=interp(where0,where1,expansion)
    bloom=interp(bloom0,bloom1,expansion)-shiftX*.58
    a=website-(where0-QX-at(QUESTION,' a '))
    prefix='Can' if f<127.5 else 'Build'
    start=a-at(QUESTION if f<127.5 else PROMPT,' a ')
    y=interp(QY,PY,expansion)
    return expansion,shiftX,website,bloom,a,prefix,start,y

def line(c,f):
    if f<8:return
    exp,shift,website,bloom,a,prefix,start,y=positions(f)
    # A rim covers the first impression while the central word expands its measure.
    def word(s,x,opacity=1.):
        label(c,s,x,y,SIZE,TYPE,WEIGHT,TRACK,0,opacity)
    appear=smooth(9,17,f)
    if f>=171:
        word(PROMPT,PX)
        return
    word('website',website,appear)
    with move(c):
        cut(c,0.,y-46.,website-3.,95.)
        word(' a ',a+shift*.2,smooth(15,26,f))
        word(prefix,start+shift*.61,smooth(17,26,f))
    if f>=130.:
        # Keep the actual sidebearings and both word spaces intact.
        # The new phrase takes the available measure in one expansion.
        fragment='where a lotus'
        left=website + at(PROMPT,'where')-at(PROMPT,'website')
        right=bloom - (at(PROMPT,'bloom')-at(PROMPT,'where')-word_width(fragment))
        measure=cap((right-left)/word_width(fragment))
        with move(c,left,y,measure):
            label(c,fragment,0.,0.,SIZE,TYPE,WEIGHT,TRACK,0,smooth(130.,141.,f))
    word('bloom',bloom,smooth(20,30,f))
    q=bloom+at(QUESTION,'?')-at(QUESTION,'bloom')
    if f<119.:
        with move(c):
            # Leave the square Geist dot for the actual droplet to occupy.
            if f<67.5:cut(c,q-4.,y-53.,57.,y+SIZE*(.346-.167)-(y-53.))
            word('?',q,smooth(22,32,f))
    elif f<139.:
        punctuation(c,bloom+at(PROMPT,'s.')-at(PROMPT,'bloom'),y,between(119.,139.,f),1)
    else:
        word('s.',bloom+at(PROMPT,'s.')-at(PROMPT,'bloom'))

def blade_pose(f):
    gap=curve(f,(0,-.049,.0021),(7,.02),(14,.096),(22,.267),(33,.481),(51,.55),(80,.612),(112,.653),(125,.7),(146,.847),(176,1.135),(209,1.674),(235,2.25))
    slide=curve(f,(0,-.46,.012),(43,.009),(112,.231),(175,.435),(226,.712))
    focus=curve(f,(0,.327),(35,.183),(105,.114),(167,.046),(220,-.045))
    tilt=curve(f,(0,.751,.0009),(50,.806),(129,.791),(217,.685))
    return mount(True,tilt,slide,gap,time=f/60.,aperture=7.6,focal=focus,sun=-.31+.00194*f)

def droplet(stage,f):
    if f>68:return
    tx,ty=TARGET
    x=curve(f,(0,1166.,1.4),(13,1194.),(34,1248.),(50,tx-6),(62,tx))
    y=curve(f,(0,289.,1.7),(11,312.),(23,351.),(38,396.),(55,ty-29.),(61,ty),(63,ty+1.6),(68,ty))
    r=curve(f,(0,46.6),(26,48.2),(48,42.),(57,20.),(61,5.1),(66,SIZE*.0605))
    # Refraction and contact are kept local to the traveling point.
    alpha=1.-smooth(67.,68.4,f)
    stage.drop(x,y,r,turn=.85-f*.019,press=-.09*bell(49,8,f)+.098*bell(61.5,2.5,f),
              shape=smooth(58,65,f),dark=smooth(52,64,f),alpha=alpha)
    if f<39:
        stage.drop(x+51.+11.*math.sin(f*.055),y-37.-f*2.35,8.17,
                   turn=.62-.018*f,alpha=1.-smooth(15,39,f))

def submit_pose(f):
    x=curve(f,(285,1333.,1.1),(303,1423.),(320,1551.),(338,1619.),(350,1620.),(364,1621.),(376,1614.))
    y=curve(f,(285,824.,-.81),(303,768.),(320,728.),(337,699.),(350,696.),(364,698.),(376,710.))
    return x,y

def form(c,f,stage):
    x,y,z=FORM
    show=curve(f,(204,0.),(220,.368),(231,.924),(248,1.))
    active=smooth(324.,337.,f)
    tapped=press(f,DOWN,4)
    if show>.001:
        with move(c,x,y+(1.-show)*22.,z,alpha=show,bounds=rect(148,381,1624,440)):
            composer(c,'',False,active,tapped)
    # The complete v0 mark settles in its own space as the form takes the line.
    identity=smooth(222.,247.,f)
    if identity>.001:
        stamp(c,'v0',960.,282.+9.*(1.-identity),174.,0,identity)
    def phrase(f):
        left=curve(f,(197.,PX),(209.,PX-6.),(225.,310.),(245.,x-227.*z))
        mid=curve(f,(197.,PY),(217.,PY-1.),(245.,y-26.25*z))
        size=curve(f,(197.,SIZE),(213.,69.),(228.,53.7),(245.,16*z))
        u=smooth(205.,245.,f)
        carry_prompt(c,PROMPT,left,mid,size,u,blend(TYPE,BLACK,u))
    stage.layer(rect(193.,452.,1514.,174.),phrase,11 if 210<=stage.frame<=231 else 6)
    if 243.5<=f<DOWN-.5:
        a=(1.-smooth(264,268,f)+smooth(295,300,f))*(1.-smooth(346,351,f))
        if a>.002:
            spot=-225.7+advance(PROMPT,16,400,-.014)
            with move(c,x,y,z,alpha=a,bounds=rect(x+spot*z-7.,y-39.*z,16.,27.*z)):
                textcursor(c,spot,-26.1,16)
    if f>=285:
        def cursor_at(t):
            px,py=submit_pose(t)
            amount=smooth(285,303,t)*(1.-smooth(368,375,t))
            return px,py,1.87,'hand' if stage.frame>=328 else 'arrow',amount,press(t,DOWN,4)
        stage.cursor(cursor_at)

def first(stage):
    f=stage.f;c=stage.c
    # The first exposure actually occludes the caption. After clearance,
    # composite over opaque paper to avoid another full-resolution blend.
    clear=stage.frame>=69
    if clear and f<235.:
        p=blade_pose(f)
        p.matte=0.
        stage.specimen(p,path=blade_pose)
    if f<197.:stage.layer(rect(207.,424.,1506.,220.),lambda t:line(c,t),8 if 115<=stage.frame<=151 else 0)
    else:form(c,f,stage)
    if not clear:stage.specimen(blade_pose(f))
    droplet(stage,f)

def final_plate(c):
    stamp(c,'v0',960.,540.,252.,0)
