"""A two-part control, built from matched Bézier profiles.

Two timelines key the silhouette. Horizontal low end, notches in the upper
register, and a narrow interior crease are separate dimensions. No image
morphs or simulated perspective involved.
"""
from vector import *
from dataclasses import dataclass
from contextlib import nullcontext
@dataclass(frozen=True)
class Voice:
    play:float=0      # 0 = idle (play sign), 1 = playing (pause sign)
    hover:float=0
    bass:float=0
    highs:float=0
    spread:float=0    # displacement at the edit, in local units
    open:float=0      # static crest position
    sheen:float=0
    skin:int=0
    tilt:float=0
    mood:int=0
    squash:float=0
    skew:float=0
    detail:float=1.

def rawpath(points):
    p=sk.Path()
    p.moveTo(*points[0])
    for a,b,c in points[1:].reshape(-1,3,2):
        p.cubicTo(*a,*b,*c)
    p.close()
    return p
def profile(first,*rows):
    return np.array([*first,*sum(rows,())],dtype=np.float64).reshape(-1,2)
CENTRE=[
    (117,222, 129,186, 128,152),
    (125,84, 74,37, 14,-13),
    (-43,-60, -104,-122, -100,-201),
    (-98,-256, -75,-307, -42,-334)
]
L0=profile((-42,-334),
    (-113,-373,-211,-424,-296,-468),
    (-368,-505,-423,-465,-423,-376),
    (-423,-311,-423,-248,-423,-188),
    (-423,-126,-423,-63,-423,0),
    (-423,63,-423,126,-423,188),
    (-423,248,-423,311,-423,376),
    (-423,465,-368,505,-296,468),
    (-165,400,-34,330,89,255),
    *CENTRE)
R0=profile((-42,-334),
    (71,-273,195,-209,302,-151),
    (331,-135,373,-113,399,-97),
    (418.5,-85,433.75,-72.75,444.125,-57.5),
    (454.5,-42.25,460,-24,460,0),
    (460,24,454.5,42.25,444.125,57.5),
    (433.75,72.75,418.5,85,399,97),
    (373,113,331,135,301,151),
    (233,188,153,227,89,255),
    *CENTRE)
LH=profile((-135,-346),
    (-212,-384,-263,-413,-340,-450),
    (-436,-497,-491,-447,-483,-341),
    (-479,-277,-474,-221,-471,-169),
    (-466,-101,-463,-45,-462,0),
    (-462,53,-466,95,-472,154),
    (-478,221,-487,270,-492,334),
    (-499,441,-421,483,-339,441),
    (-227,386,-124,325,-31,263),
    (32,222,44,170,28,119),
    (11,65,-80,23,-135,-21),
    (-216,-86,-266,-182,-191,-266),
    (-164,-298,-97,-328,-135,-346))
RH=profile((98,-288),
    (201,-239,279,-194,365,-144),
    (405,-120,435,-105,454,-91),
    (473,-78,486,-65,494,-48),
    (501,-33,505,-15,505,0),
    (505,17,501,33,494,48),
    (486,65,473,78,454,91),
    (435,105,399,124,367,144),
    (318,173,273,197,225,222),
    (183,243,154,236,147,192),
    (138,138,84,69,32,12),
    (-33,-61,-55,-151,-13,-237),
    (9,-282,55,-309,98,-288))
RB=profile((164,-449),
    (196,-449,224,-449,251,-449),
    (312,-449,350,-410,350,-349),
    (350,-295,350,-241,350,-188),
    (350,-126,350,-63,350,0),
    (350,63,350,126,350,188),
    (350,241,350,295,350,349),
    (350,410,312,449,251,449),
    (224,449,196,449,164,449),
    (108,449,74,414,74,357),
    (74,241,74,115,74,0),
    (74,-115,74,-241,74,-357),
    (74,-414,108,-449,164,-449))
# Full low end, preserved inner seam
RL=profile((164,-459),
    (214,-459,245,-458,278,-440),
    (337,-408,391,-362,440,-308),
    (492,-251,525,-207,553,-151),
    (579,-100,590,-55,590,0),
    (590,55,579,100,553,151),
    (525,207,492,251,440,308),
    (391,362,337,408,278,440),
    (245,458,214,459,164,459),
    (108,459,74,414,74,357),
    (74,241,74,115,74,0),
    (74,-115,74,-241,74,-357),
    (74,-414,108,-459,164,-459))
# Upper frequencies open a pinch in the interior space
RT_OPEN=profile((142,-477),
    (187,-477,226,-466,259,-452),
    (324,-424,353,-389,353,-313),
    (353,-266,338,-224,352,-174),
    (365,-125,413,-74,413,0),
    (413,74,365,125,352,174),
    (338,224,353,266,353,313),
    (353,389,324,424,259,452),
    (226,466,187,477,142,477),
    (81,477,46,430,45,375),
    (42,231,283,150,283,0),
    (283,-150,42,-231,45,-375),
    (46,-430,81,-477,142,-477))
RT_IN=profile((142,-477),
    (187,-477,226,-466,259,-452),
    (324,-424,353,-389,353,-313),
    (353,-250,291,-200,245,-158),
    (201,-118,175,-68,175,0),
    (175,68,201,118,245,158),
    (291,200,353,250,353,313),
    (353,389,324,424,259,452),
    (226,466,187,477,142,477),
    (81,477,46,430,45,375),
    (42,231,130,150,130,0),
    (130,-150,42,-231,45,-375),
    (46,-430,81,-477,142,-477))
RT_WAIST=profile((142,-477),
    (187,-477,226,-466,259,-452),
    (324,-424,364,-389,364,-313),
    (364,-255,337,-193,307,-143),
    (280,-98,256,-60,256,0),
    (256,60,280,98,307,143),
    (337,193,364,255,364,313),
    (364,389,324,424,259,452),
    (226,466,187,477,142,477),
    (81,477,46,430,45,375),
    (42,231,204,150,204,0),
    (204,-150,42,-231,45,-375),
    (46,-430,81,-477,142,-477))
RT=RT_WAIST
FLIP=np.array([-1,1])
TONE=[
    ['#882047','#F30058','#FF483C','#FF7627','#FFA41C','#FFDEA1'],
    ['#151440','#3728A1','#3063EB','#32A1FF','#75E7F5','#E5FAFA'],
    ['#24202E','#5D506F','#9883C5','#C7ACF7','#DEDAFF','#F9F3FF'],
    ['#11121A','#272635','#585967','#9B9EAB','#DBDDE0','#FFFFFF'],
]
def points(v:Voice,side):
    positive=side>0
    orig=R0 if positive else L0
    away=RH if positive else LH
    idle=orig+(away-orig)*v.hover
    playing=RB+(RL-RB)*v.bass+(RT-RB)*v.highs
    if not positive:playing=playing*FLIP
    a=mix(idle,playing,v.play)
    a[:,0]=(a[:,0]+v.skew*a[:,1])*(1+.18*v.squash)+side*v.spread
    a[:,1]*=1-.29*v.squash
    if v.tilt:
        t=side*v.tilt*pi/180
        a=a@np.array(((cos(t),sin(t)),(-sin(t),cos(t))))
    return a
def inner(a):
    return a[24:]
def sidepath(a,offset=0):
    p=sk.Path();p.moveTo(*a[0])
    for b,c,d in a[1:].reshape(-1,3,2):
        p.cubicTo(*b,*c,*d)
    return p
def seam(a,b):
    return np.r_[a[24:],b[36:23:-1]]
def sect(a,t):
    """Ribbon from the upper shoulder to the lower. Blend two cubic strips."""
    interior=a[36:23:-1]
    # subdivide inner cubics exactly to match the four upper and lower cubics
    u=interior[:-1:3];u1=interior[1::3];u2=interior[2::3];u3=interior[3::3]
    b=np.empty_like(a[:25])
    b[::6]=interior[::3]
    b[1::6]=(u+u1)/2
    b[2::6]=(u+2*u1+u2)/4
    b[3::6]=(u+3*u1+3*u2+u3)/8
    b[4::6]=(u1+2*u2+u3)/4
    b[5::6]=(u2+u3)/2
    return mix(b,a[:25],t)
def slice_(line):
    p=sidepath(line);p.close()
    return p
def railshade(c,a,p,v,side,scheme):
    center=a[12];seam=a[30];outer=a[6]
    dx=max(165,abs(center[0]-seam[0]))
    lo=seam[0]+side*(-.35+v.sheen*.5)*dx
    hi=center[0]+side*(.4+v.sheen*.5)*dx
    loud=v.bass*v.play
    attack=v.highs*v.play
    if side<0:
        pigment=linear((hi,-240),(lo,154),[scheme[5],scheme[4],scheme[3],scheme[2],scheme[1],scheme[0]],[0,.14,.27,.54,.79,1])
    else:
        pigment=linear((hi,-220),(lo,110),[scheme[3],scheme[2],scheme[1],scheme[0]],[0,.28,.8,1])
    fill(c,p,pigment)
    if v.skin==0 or v.detail<.001:return
    effect=v.sheen*.18+.22*attack
    # On a settled play or pause face the paired inner and outer cubics
    # already bound each material strip exactly. The hover bends require a clip.
    clean=v.skin==2 and (v.play==1 or (not v.play and not v.hover))
    with nullcontext() if clean else masked(c,p):
        if v.skin==1:
            # One printed fold, bright outside, rich interior
            rim=.35+.33*v.open+effect
            cut=sect(a,rim)
            fold=slice_(np.r_[cut,a[23::-1]])
            sh=linear((a[12,0],-400),(a[30,0],365),[scheme[4],scheme[3],scheme[1],scheme[0]],[0,.45,.87,1])
            fill(c,fold,sh,.96 if side<0 else .7)
        elif v.skin==2:
            # Fold upon fold. Broad fields, no raised edge or stroke.
            for i,t in enumerate((.76,.52,.33,.13)):
                r=t+.16*(v.open-.5)+effect*(1-t)
                cut=sect(a,r)
                z=[3,4,5,4][i]
                sh=linear((a[0,0],-390),(a[24,0],435),
                    [scheme[z],scheme[3-i//2],scheme[1],scheme[0]], [0,.38+.1*i,.79,1])
                fill(c,slice_(np.r_[cut,a[25:]]),sh,.965*v.detail)
        elif v.skin==3:
            # Partition against the inner seam
            t=.3+.3*sat(v.open)+effect
            cut=sect(a,t)
            fold=slice_(np.r_[cut,a[25:]])
            sh=linear((a[30,0],-467),(a[12,0],300),[scheme[5],scheme[3],scheme[1],scheme[0]],[0,.4,.77,1])
            fill(c,fold,sh)
            h=sect(a,t+.04)
            fill(c,slice_(np.r_[h,cut[-2::-1]]),scheme[5],.4)
            fold=slice_(np.r_[sect(a,.82+.12*effect),a[23::-1]])
            fill(c,fold,sh,.8)
        elif v.skin==4:
            t=.58+v.open*.18+effect
            for i in range(24):
                k=i/24
                h=sect(a,t*(1-k))
                j=sect(a,t*(1-k-.021))
                fold=slice_(np.r_[h,j[-2::-1]])
                fill(c,fold,scheme[0] if side>0 else scheme[4],.67*(1-k))
        elif v.skin==5:
            # One ruled, turning paper face
            for j in range(3):
                t=.74+.15*v.open-.23*j+effect*(j/2)
                cut=sect(a,t)
                cut[:,0]+=np.sin(np.linspace(-pi,pi,25)-.48)*.2*dx*sin(pi*t)
                cut[0]=a[0];cut[-1]=a[24]
                fold=slice_(np.r_[cut,a[25:]])
                sh=linear(tuple(cut[4]),tuple(cut[19]),[scheme[5],scheme[4],scheme[2],scheme[1],scheme[0]],[0,.24,.53,.78,1])
                fill(c,fold,sh,[.93,.7,.42][j])
        elif v.skin==6:
            # Two complementary flat pieces
            fill(c,p,scheme[1] if side>0 else scheme[2])
        elif v.skin==7:
            fill(c,p,scheme[2])
            for i in range(4):
                t=(i+1)/5+.07*v.open
                cut=sect(a,t)
                sh=linear(tuple(cut[0]),tuple(cut[-1]),[scheme[4],scheme[1],scheme[2]])
                fill(c,slice_(np.r_[cut,a[23::-1]]),sh,[.25,.4,.68,1][i])
def stage(c,v=Voice(),x=CX,y=CY,height=620,overlay=None,outline=False,custom=None):
    """Render a control. Heights refer to the unpressed mark."""
    if abs(height)<.02:return
    left,right=points(v,-1),points(v,1)
    with tx(c,x,y,height/960):
        if custom is not None and not (v.play or v.hover or v.spread or v.tilt or outline or overlay):
            solid=sidepath(np.r_[left[:25],right[23::-1]])
            solid.close()
            fill(c,solid,custom)
            return
        gap=(right[30,0]-left[30,0])*height/960
        if gap<1.6:
            seampts=(left[24:]+right[24:])*.5
            fill(c,sidepath(seampts),custom if custom else TONE[v.mood][1],
                 1-s(gap,.15,1.6),1.75*960/height,cap=False)
        for side,a in [(-1,left),(1,right)]:
            p=rawpath(a)
            if custom is not None: fill(c,p,custom)
            else:railshade(c,a,p,v,side,TONE[v.mood])
            if outline:fill(c,p,FOCUS,1,2.4*960/height)
        if overlay:overlay(c,left,right,v,height)
def samples(c):
    field(c,PAPER)
    for i,skin in enumerate([0,5,1,2,3,4,6,7]):
        row=i%4;col=i//4
        x=col*960
        y=row*270
        if row%2==1:box(c,x,y,960,270,INK)
        for j,k in enumerate([dict(),dict(hover=1,open=1),dict(play=1),dict(play=1,highs=.94,bass=.78)]):
            stage(c,Voice(skin=skin,**k),x+118+j*235,y+135,194)
if __name__=='__main__':print_still(samples,'split.jpg',850)
