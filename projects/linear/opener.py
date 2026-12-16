"""The departure, a missing word and the opening of the doors."""
from blocking import *
import express as X, bay
from signature import crest
PAPER=X.PAPER
ACCENT=X.ROUTE
COAL='172330'
# All place names are shared with the repair and its test.
FROM,HERE,TO=bay.STOPS
START_MAP=180
END_DOORS=214
K=1.168
YY=632
TRACK=YY+K*X.RAIL
SIZE=82.
SY=525.
LETTER=-.039
WEIGHT=508
BEFORE="Where’s"
AFTER="?"
def width(s):return tw(s,SIZE,WEIGHT,k=LETTER)
QW=width(BEFORE)+.245*SIZE+width(HERE)+width(AFTER)
Q0=960.-QW*.5
H0=Q0+width(BEFORE)+.245*SIZE
H1=H0+width(HERE)
QX=H1+width(AFTER)*.515
QY=SY+.283*SIZE
QW0,HBR=width(BEFORE),width(HERE)
def nose(f):
    return glide(f,[(-1,1413,7.4),(12,1515,8.5),(40,1977,30.6),(72,3850,70.75),(90,4994,54.46),(106,5808,49.8)])
def detachment(f):
    # The H stamped on the rear carriage breaks from the train just before its departure.
    x=nose(f)-2481*K
    y=YY+43*K
    u=p0(f,72,98)
    if f<72:return x,y,32*K
    start=nose(72)-2481*K
    land_x=H0+width('H')*.5
    x=glide(f,[(72,start,34.),(78,1080),(90,land_x-10),(99,land_x)])
    y=glide(f,[(72,y),(80,567,-19.2),(85,488),(98,SY)])
    w=32*K+23*land(f,72,97,.14,.59)
    return x,y,w
def train_shadow(c,f):
    p=nose(f);tail=p-3052*K
    x=max(-300,tail-10);e=min(2220,p+36)
    if e<=x:return
    box(c,x,TRACK-6.1,e-x,22.4,grad(x,0,e,0,[('182E3E',0),('152638',.42),('112943',.39),('213B4A',0)],[0,.12,.87,1]),13,b=11.)
def dropped_badge(c,f):
    if f<72 or f>100:return
    x,y,width=detachment(f)
    col0=blend('FFFDF3',COAL,sm(f,73,82))
    col1=blend('FFFDF3',ACCENT,sm(f,73,80))
    col2=blend('FFFDF3','1E92B9',sm(f,73,80))
    morph=sm(f,90,98)
    if morph<1:
        with layer(c,1-morph):
            crest(c,x,y,width,ink=col0,sun=col1,sea=col2)
def service_departure(c,f):
    if f<=108:
        v=1-sm(f,85,108)
        if v>0:
            with layer(c,v):
                train_shadow(c,f)
                X.rail(c,TRACK,1.14,True)
        if f<=105:
            X.train(c,nose(f),YY,K,f/60.,"Pier 8",True,marks=f<72)
        dropped_badge(c,f)
    # The top string is a small schematic spacing rule. Its terminal dots are the same stop markers.
    if f<116:
        expansion=sm(f,61,83)
        separation=glide(f,[(0,0),(50,0),(70,23,2.4),(81,62,7.6),(98,586,53),(109,1041)])
        a=699-separation;b=1329+separation
        y=glide(f,[(0,285),(43,285),(73,261,-1.7),(86,263,1.06),(117,339)])
        txt(c,FROM,a-47,y-2,64,COAL,499,align=1,k=-.038)
        txt(c,TO,b+47,y-2,64,COAL,499,k=-.038)
        if f<100:
            # One extra stop would go here. The rule briefly yields to a pressure below the line.
            k=glide(f,[(0,0),(35,0),(52,0),(67,18,3.8),(79,56),(93,0)])
            x=glide(f,[(0,903),(54,934,2.1),(77,1001,4.6),(95,1090)])
            if f<84:
                p=poly([(a,y),(x-151,y),(x-52,y,x-75,y+k,x,y+k),(x+75,y+k,x+52,y,x+151,y),(b,y)])
                path(c,p,ACCENT,10)
            else:
                r=out(f,84,98,1.9)
                p=poly([(a,y),(x-151,y),(x-52,y,x-75,y+k,x,y+k),(x+75,y+k,x+52,y,x+151,y),(b,y)])
                path(c,reveal(p,0,.54*(1-r)),ACCENT,10)
                path(c,reveal(p,.54+.46*r,1),ACCENT,10)
            for point in (a,b):
                circ(c,point,y,17.1,COAL)
                circ(c,point,y,10.8,PAPER)
        # One small route head steps out of the rule, carrying the rhythm into the question.
        if f<66:
            q=sm(f,-12,56)
            x=lerp(737,1285,q)
            with save(c,x,y,1-.94*sm(f,46,64)):
                circ(c,0,0,12.4,ACCENT)
                path(c,[(-1.5,-4),(2.4,0),(-1.5,4)],PAPER,2.55)

def question_dot(f):
    x=glide(f,[(94,QX+43,-2.6),(108,QX+2,-.54),(121,QX),(164,QX),(176,QX+8),
                (193,1002,-12.1),(208,960)])
    y=glide(f,[(94,295,15.2),(108,QY+9),(121,QY),(161,QY),(178,QY-9),
                (190,531,5.25),(209,649)])
    r=glide(f,[(94,9.),(109,7.4),(122,5.92),(172,5.92),(189,13.13,1.4),(209,24.9)])
    return x,y,r
def mark_stem(c,f,door):
    x=QX+door+glide(f,[(94,28),(117,0)])
    y=QY+glide(f,[(94,-26),(115,0)])
    # Keep the actual font's terminal curve separate from its dot.
    with save(c):
        clip(c,x-40,y-87,82,76.4)
        txt(c,AFTER,x-(QX-H1),y-(QY-SY),SIZE,COAL,WEIGHT,out(f,97,111),k=LETTER)
def gaps(f):
    r=sm(f,178,210)
    p=sweep(f,180,212,.092,.03)
    axle=glide(f,[(0,1106),(170,1106),(184,1091,-1.33),(216,1048)])
    return axle-1190*r,axle+1090*p
def prior_distance(f):
    return glide(f,[(177,-374.,4.75),(204,-236,5.64),(236,-52.7,6.02),(259,86.5,5.86),(286,228,4.08),(339,423,3.)])
def before_app(c,f,show_name=True):
    with save(c,960,544,3.):
        bay.mapview(c,(f-188)/60,0,prior_distance(f),0,0,0,True,1,art=1-sm(f,263,280),name=float(show_name),spot=float(show_name or f>=210))
def windows_open(c,f):
    a,b=gaps(f)
    if b<=a:return
    with save(c):
        clip(c,a,0,b-a,1080)
        before_app(c,f,False)
        # A very brief reminder of the enamel and the black rubber door gasket.
        v=sm(f,179,187)*(1-sm(f,193,212))
        for x,s in [(a,1),(b,-1)]:
            with save(c,x,0):
                c.scale(s,1)
                box(c,0,-1,96,1082,grad(0,0,96,0,[('081629',.88),('08172B',0)]),a=v)
                box(c,0,0,18,1080,grad(0,0,18,0,['C6CED0','F2F1EC','A3B4BE','163246']),a=v)
                box(c,19,0,3.5,1080,'0E1824',a=v)
def words(c,f):
    if f<84:return
    left,right=gaps(f)
    u=sm(f,163,210)
    x=glide(f,[(99,H0),(169,H0),(182,H0+5),(210,960-tw(HERE,56.25,590,k=-.014)*.5)])
    y=glide(f,[(95,SY),(169,SY),(180,SY+18,5.4),(204,734.6),(213,730)])
    # Phrasing in unequal groups. The H held at departure sets the baseline.
    if f<115:
        tx=H0
        for g,start,end in [('H',90,98),('ar',91,104),('bor',95,110)]:
            tt=out(f,start,end,2.4)
            off=-28*(1-tt)
            with save(c):
                clip(c,tx-1,436,tw(g,SIZE,WEIGHT,k=LETTER)+3,157)
                txt(c,g,tx+off,y-1.6*(1-tt),SIZE,COAL,WEIGHT,tt,k=LETTER)
            tx+=tw(g,SIZE,WEIGHT,k=LETTER)+LETTER*SIZE
    else:
        z=lerp(SIZE,56.25,u)
        w=round(lerp(WEIGHT,590,u)/2)*2
        tracking=lerp(LETTER,-.014,u)
        if f>180:
            txt(c,HERE,x,y,z,'132133',w,sm(f,183,199)*.91,k=tracking,outline=z*.205)
        txt(c,HERE,x,y,z,blend(COAL,'B3C1D2',sm(f,180,190)),w,k=tracking)
    if f<201:
        residual_left=max(0.,1106-left)
        residual_right=max(0.,right-1106)
        dx=glide(f,[(89,128,-12.9),(108,-10),(121,0)])-residual_left
        with save(c):
            clip(c,-124,429,H0+108-residual_left,168)
            txt(c,BEFORE,Q0+dx,SY,SIZE,COAL,WEIGHT,out(f,89,109),k=LETTER)
        mark_stem(c,f,residual_right)
    if f>=94 and f<210:
        qx,qy,r=question_dot(f)
        k=sm(f,187,209)
        circ(c,qx,qy,r,blend(ACCENT,'526278',k),out(f,94,101))
        circ(c,qx,qy,(r-7.2)*k,'8B98AA',k)
def opening(c,f):
    if f>=END_DOORS:
        before_app(c,f)
        return
    c.clear(col(PAPER))
    if f<=113:service_departure(c,f)
    if f>=START_MAP:windows_open(c,f)
    words(c,f)
def thumbnails(c,f):
    opening(c,f)
def story():
    ff=[0,51,70,78,88,98,104,121,161,188,198,231]
    contact([(f,thumbnails) for f in ff],'departure',448,3)
if __name__=='__main__':
    if 'story' in sys.argv:story()
    else:
        for i in sys.argv[1:] or [0]:
            f=int(i)
            still(lambda c:opening(c,f),f'w{f}')

