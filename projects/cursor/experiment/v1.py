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
    """B. The inserted digits rise out of the editor in one 35-frame movement.
    Their arc, apex time and air time come directly from the -184 code change."""
    dy=64.*smooth(f,1021.,1040.)*(1.-smooth(f,1218.,1248.))
    rail(c,f,dy)
    tone(c,f,dy)
    t=f-1120.
    # Withdraw non-essential tokens only while overprinting -184.
    first=(smooth(f,1118.,1130.)-smooth(f,1153.,1168.))
    second=(smooth(f,1126.,1137.)-smooth(f,1154.,1169.))
    if first>.001:
        y0=Y_DIG[0]+dy
        rect(c,0.,y0-66.,W,132.,BASE_EDITOR,first*.98)
        numeric(c,'184',anchor(0)[0],y0,SZ,NUMBER,first)
    if second>.001:
        accents(c,[(anchor(1)[0],Y_DIG[1]+dy,SZ,.7*second,148.)])
    lock=smooth(f,1156.,1170.)*(1.-smooth(f,1227.,1242.))
    if lock>.001:
        accents(c,[(anchor(r)[0],Y_DIG[r]+dy,SZ,.63*lock,95.) for r in (0,1)])
    if 0.<t<35.:
        v=vertical(t,'taller')
        rx=smooth(t,.0,18.)
        t2=ease(t,18.,35.,(.38,.002,.25,.9))
        x=lerp(lerp(POINTED[0],1045.,rx),POINTED[1],t2)
        y=Y_DIG[0]+dy+v+(Y_DIG[1]-Y_DIG[0])*max(0.,(t-16.)/19.)**2
        k=smooth(t,0.,10.)*(1.-smooth(t,22.,35.))
        size=lerp(SZ,144.,k)
        col=combine(NUMBER,GHOST,smooth(t,23.,35.))
        numeric(c,'184',x,y,size,col,sat(t/2.5),signed=False)
    # The actual ghost is visible alone until the full syntax returns.
def folded(c,f):
    """C. Set the two values and the actual JavaScript names side by side.
    Their type is the code's own ink. Nothing else appears on stage."""
    enter=ease(f,1102.,1135.,(.48,.02,.22,1.))
    leave=ease(f,1191.,1216.,(.49,.01,.23,1.))
    lifted=enter-leave
    if lifted<=.00001:
        rail(c,f,0.)
        tone(c,f,0.)
        if f>1216.:paired_read(c,f)
        return
    rail(c,f,0.)
    fade=smooth(f,1101.,1115.)*(1.-smooth(f,1202.,1216.))
    lower_field(c,fade)
    crest=655.
    left=623.
    right=2*X-left
    # Hold the first number above the second as the lines start to open.
    for r,tx in enumerate((left,right)):
        shown='184' if r==0 or f>=1176. else '88'
        w=1. if r==0 or f>=1176. else 1.-smooth(f,1130.,1140.)
        size=lerp(SZ,147.,lifted)
        sx,sy=anchor(r,len(shown))
        x=lerp(sx,tx,lifted)
        j=lifted*lifted*(2.-lifted)
        y=lerp(sy,crest,j)+(-79. if r==0 else 47.)*sin(lifted*pi)
        col=NUMBER if r==0 or f<1176. else combine(GHOST,0xB8C2CE,lifted)
        numeric(c,shown,x,y,size,col,fade*w,minus=combine(KEY,col,lifted))
        # Move the two verbs clear of the numbers before the shift.
        lab='rise' if r==0 else 'fall'
        base_x=START_X+SZ*code(DOMINO[r]).part(6,10).cx
        b_y=BASELINES[r]+SZ*code(lab).cy
        x=lerp(base_x,tx,lifted)
        if r==0:
            x-=139.*sin(lifted*pi)
        else:
            x+=31.*sin(lifted*pi)
        y=lerp(b_y,827.,1.-(1.-lifted)**2)
        mono(c,lab,lerp(SZ,87.,lifted),x,y,METHOD,fade,'c')
    t=f-1141.
    if 0.<t<35.:
        x=lerp(left,right,progress(t,0.,35.))
        y=crest+vertical(t,'taller')
        col=combine(NUMBER,0xB8C2CE,smooth(t,19.,35.))
        numeric(c,'184',x,y,147.,col,smooth(t,0.,8.),minus=col)

VERSIONS={'A':origin,'B':leap,'C':folded}
def draw(c,f,version):
    if f<1020. or f>=1260.:return ask_height(c,f)
    c.clear(color(BASE_EDITOR))
    VERSIONS[version](c,f)
if __name__=='__main__':
    print(now(),EX,POINTED,Y_DIG)
