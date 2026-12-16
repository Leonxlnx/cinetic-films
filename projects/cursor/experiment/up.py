"""A locked-camera study for the second code value. Imports the cut read-only."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
sys.path.insert(0,str(EX.parent/'earlier'))
from question import *
import question as approved

assert P == EX.parent/'earlier'
assert arrival('taller') == 35

# Exact signed columns, centers and baselines from the two real lines.
FIRST=0
SECOND_ROW=1
X_DIG=(FIRST_DIGITS,NEXT_DIGITS)
DOMINO=(PA,PB)
IND=(END_0,END_1)
ACTIVE_ARROW=(0,1)
CAP = code('184').cy
POINTED=(FIRST_DIGITS+.899*SZ,NEXT_DIGITS+.899*SZ)
Y_DIG=tuple(y+CAP*SZ for y in BASELINES)
def anchor(row,length=3):
    return X_DIG[row]+(.3*length-.3)*SZ,Y_DIG[row]
def rail(c,f,dy):
    if f<1026.:query(c,f)
    else:title_change(c,f)
    c.save()
    c.translate(0.,dy)
    height_pair(c,f)
    c.restore()
def accents(c,centers):
    """Cover image with linear, optically soft exposure falloff outside the data.
    There are no added lines, gradients on top of type, new fields or UI."""
    for x,y,z,dark,span in centers:
        if dark<.002:continue
        axis=((x-495.,0.),(x+495.,0.))
        a=color(BASE_EDITOR,dark)
        b=color(BASE_EDITOR,0.)
        gradient=sk.GradientShader.MakeLinear(axis,[a,b,b,a],[.01,.5-span/990.,.5+span/990.,.99])
        rect(c,0.,y-66.,W,132.,BASE_EDITOR,pen=sk.Paint(Shader=gradient))
def lower_field(c,amount):
    rect(c,0.,409.,W,H-409.,BASE_EDITOR,amount)
def numeric(c,group,x,y,size,ink,a=1.,signed=True,minus=KEY):
    if a<.002:return
    q=code(('-' if signed else '')+group)
    org=(x-(len(group)+int(signed))*.3*size,y-CAP*size)
    if signed:q.stamp(c,org,size,minus,a,q.glyph[0])
    q.stamp(c,org,size,ink,a,q.part(int(signed)))
def tone(c,f,dy):
    first=ease(f,1036.,1060.)*(1.-smooth(f,1104.,1118.))
    if first>.001:
        accents(c,[(anchor(0)[0],Y_DIG[0]+dy,SZ,.39*first,114.)])
        rect(c,0.,Y_DIG[1]+dy-66.,W,132.,BASE_EDITOR,.48*first)
def origin(c,f):
    next_edit(c,f)
def leap(c,f):
    """B. Lift the actual number out of the editor and land as a gray suggestion."""
    dy=65.*smooth(f,1021.,1040.)*(1.-smooth(f,1219.,1254.))
    rail(c,f,dy)
    tone(c,f,dy)
    t=f-1120.
    # Take the entire first row out for the flight, restoring it shortly
    # after contact. The source and its copy can never collide in descent.
    first=(smooth(f,1112.,1120.)-smooth(f,1156.,1168.))
    if first>.0:
        y0=Y_DIG[0]+dy
        rect(c,0.,y0-66.,W,132.,BASE_EDITOR,first)
        if t<=0.:numeric(c,'184',anchor(0)[0],y0,SZ,NUMBER,first)
    second=(smooth(f,1126.,1137.)-smooth(f,1154.,1169.))
    if second>.001:
        accents(c,[(anchor(1)[0],Y_DIG[1]+dy,SZ,.64*second,148.)])
    lock=smooth(f,1156.,1170.)*(1.-smooth(f,1227.,1242.))
    if lock>.001:
        accents(c,[(anchor(r)[0],Y_DIG[r]+dy,SZ,.53*lock,95.) for r in (0,1)])
    if 0.<t<35.:
        v=vertical(t,'taller')
        rx=smooth(t,.0,18.)
        t2=ease(t,18.,34.,(.44,.004,.28,.97))
        x=lerp(lerp(anchor(0)[0],997.,rx),anchor(1)[0],t2)
        y=Y_DIG[0]+dy+v+(Y_DIG[1]-Y_DIG[0])*max(0.,(t-16.)/19.)**2
        k=smooth(t,0.,10.)*(1.-smooth(t,22.,34.))
        size=lerp(SZ,144.,k)
        col=combine(NUMBER,GHOST,smooth(t,20.,34.))
        if t>=33.:
            # At the last two frames the browser would reserve all proposed
            # characters, with the insertion point fixed at its own column.
            row=Y_DIG[1]+dy
            rect(c,NEXT_DIGITS-2.,row-59.,347.,118.,ACTIVE_ROW)
            js(c,PB,START_X,BASELINES[1]+dy,SZ,remove=tuple(i for _,i,*_ in lex(PB) if i<=END_1))
            accents(c,[(anchor(1)[0],row,SZ,.64*second,148.)])
        numeric(c,'184',x,y,size,col,minus=combine(KEY,NUMBER,k*(1.-smooth(t,20.,34.))))
        if t>=33.:edit_bar(c,NEXT_DIGITS,BASELINES[1]+dy,SZ)
LEFT=623.
RIGHT=2*X-LEFT
CREST=658.
LAB_Y=826.
DIG_SIZE=146.
VERB_SIZE=88.
AIR_IN=1138.
AIR_OUT=AIR_IN+arrival("taller")
def blade(f):
    onset=ease(f,1109.,1131.,(.43,.025,.28,.995))
    return onset-ease(f,1188.,1207.,(.43,.01,.23,.99))
def position(f,r):
    lifted=blade(f)
    tx=RIGHT if r else LEFT
    shown='184' if r==0 or f>=AIR_OUT else '88'
    size=lerp(SZ,DIG_SIZE,lifted)
    sx,sy=anchor(r,len(shown))
    x=lerp(sx,tx,lifted)
    j=lifted*lifted*(2.-lifted)
    y=lerp(sy,CREST,j)+(-79. if r==0 else -15.)*sin(lifted*pi)
    col=NUMBER if r==0 or f<AIR_OUT else combine(GHOST,0xB8C2CE,lifted)
    label='rise' if r==0 else 'fall'
    base_x=START_X+SZ*code(DOMINO[r]).part(6,10).cx
    b_y=BASELINES[r]+SZ*code(label).cy
    lx=lerp(base_x,tx,lifted)+(-139. if r==0 else 31.)*sin(lifted*pi)
    ly=lerp(b_y,LAB_Y,1.-(1.-lifted)**2)
    return (shown,x,y,size,col),(label,lx,ly,lerp(SZ,VERB_SIZE,lifted))
def folded(c,f):
    """C. Set the two values and the actual JavaScript names side by side.
    Their type is the code's own ink. Nothing else appears on stage."""
    fade=smooth(f,1101.,1109.)*(1.-smooth(f,1207.,1213.))
    lifted=blade(f)
    rail(c,f,0.)
    tone(c,f,0.)
    if f>1206.:
        light=smooth(f,1202.,1211.)*(1.-smooth(f,1231.,1248.))
        accents(c,[(anchor(r)[0],Y_DIG[r],SZ,.53*light,92.) for r in (0,1)])
    if fade<=.0:return
    lower_field(c,fade)
    t=f-AIR_IN
    for r in (0,1):
        (shown,x,y,size,col),(label,lx,ly,vsize)=position(f,r)
        # Deliver the left copy from behind a fixed baseline as the first
        # leaves. Both have a visible gap at every phase of that lift.
        if r==0 or f<AIR_IN or f>=AIR_OUT:
            c.save()
            if r==0 and 0.<=t<=9.:
                clip(c,0.,0.,W,CREST+56.)
                y+=max(0.,135.+vertical(t,'taller'))
            if r==1 and f>=1130. and f<AIR_IN:
                clip(c,0.,0.,W,CREST+56.)
                y+=118.*smooth(f,1130.,AIR_IN)
            numeric(c,shown,x,y,size,col,fade,minus=combine(KEY,col,lifted))
            c.restore()
        mono(c,label,vsize,lx,ly,METHOD,fade,'c')
    if 0.<=t<35.:
        x=lerp(LEFT,RIGHT,progress(t,0.,35.))
        y=CREST+vertical(t,'taller')
        col=combine(NUMBER,0xB8C2CE,smooth(t,17.,35.))
        numeric(c,'184',x,y,DIG_SIZE,col,minus=col)

VERSIONS={'A':origin,'B':leap,'C':folded}
def draw(c,f,version):
    if f<1020. or f>=1260.:return ask_height(c,f)
    c.clear(color(BASE_EDITOR))
    VERSIONS[version](c,f)
if __name__=='__main__':
    print(now(),EX,POINTED,Y_DIG)
