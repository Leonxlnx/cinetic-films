"""Release both jump heights into type and carry the new fall value.
The extracted words and values are editorial. The actual editor at either
end is drawn by question.height_pair, including the native gray insertion.
"""
from question import *
assert arrival('taller') == 35

X_DIG=(FIRST_DIGITS,NEXT_DIGITS)
DOMINO=(PA,PB)
CAP = code('184').cy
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
def numeric(c,group,x,y,size,ink,a=1.,minus=KEY):
    if a<.002:return
    q=code('-'+group)
    org=(x-(len(group)+1)*.3*size,y-CAP*size)
    q.stamp(c,org,size,minus,a,q.glyph[0])
    q.stamp(c,org,size,ink,a,q.part(1))
def tone(c,f,dy):
    first=ease(f,1036.,1060.)*(1.-smooth(f,1104.,1118.))
    if first>.001:
        accents(c,[(anchor(0)[0],Y_DIG[0]+dy,SZ,.39*first,114.)])
        rect(c,0.,Y_DIG[1]+dy-66.,W,132.,BASE_EDITOR,.48*first)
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
def paired(c,f):
    """Set the two values and the actual JavaScript names side by side.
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

def shutter_profile(f,quality):
    """Use a very short exposure only at the two high-speed transfers."""
    assert 1102<=f<=1214
    if f in (1137,1138,1173) or 1174<=f<=1187:return 0.,1
    width,n=.24,3
    if 1109<=f<=1131 or 1188<=f<=1207:width,n=.165,19
    if 1132<=f<=1136:width,n=.232,7
    if 1139<=f<=1172:width,n=.239,9
    if quality=='proxy':n=min(9,n)
    if quality=='timing':n=1 if n<=3 else min(5,n)
    return width,n
