"""The drummer's eight-beat capture unfolds in place. The incoming note is 
already in the arrangement by the time the neighboring tracks are playing.
"""
from pulse import *
from opening import curve
ROWS=(349,548,691,834)
NAMES=('Kick','Snare','Hat')
EMB=(BLUE,RED,BLUSH)
FNS=(kick,snare,hats)
FIRST_X=463
SPAN=1240
MEASURE=SPAN/2
SEG=MEASURE/8
LAST_X=FIRST_X+SPAN
def xm(beat):return FIRST_X+beat*SPAN/8
def content(t):
    return min(1.,pwr(t,967,1020,1.67))
def masterhead(c,t,opacity):
    q=pwr(t,963,1002,1.82)
    menu(c,t,1+q,opacity,INK,IVORY,RED)
    if t<995:
        c.save();mask(c,560,202,800,102)
        copy(c,'Street kit',960,261-68*q,48,IVORY,490,1-q)
        c.restore()
def drumseat(c,t):
    # The displacement vector rotates 90 degrees between the three accents.
    for j,(fn,name) in enumerate(zip(FNS,NAMES)):
        x=484+476*j
        y=ROWS[1+j]
        u0=966+j*7.5
        v0=1006+j*10
        k=pwr(t,u0,v0,1.70)
        j0=pwr(t,u0-2,v0-3,1.82)
        pose=curve((x,492,.91),(x,478+100*j,.55),(239+83*j,y,.27),(238,y,.225),k)
        loc(c,*pose)
        fn(c,t,next_hit(t,name),screen=True)
        c.restore()
        if t<1014:
            chips(c,name,x,739+27*j0,34,IVORY,490,1.-soft(j0,0,.54))
        if k>.90:
            alpha=soft(t,v0-2,v0+13)
            chips(c,name,306-27*(1-alpha),y,29,IVORY,490,alpha,0)
def bellseat(c,t):
    k=pwr(t,989,1022)
    if k<=0.:return
    loc(c,238,342,k)
    stamp(c,0,0,.88,RED,INK)
    c.restore()
    chips(c,'Bike bell',306-18*(1-k),346,29,IVORY,490,k,0)
def grid(c,t):
    k=content(t)
    old=1.-k
    x=between(318,FIRST_X,k)
    w=between(1284,SPAN,k)
    y0=between(855,926,k)
    y1=between(855,248,pwr(t,990,1045,1.8))
    # Keep the horizontal line and each existing guide mark as the units stretch.
    line(c,x,y0,x+w,y0,1.8,IVORY,.25)
    for j in range(9):
        xx=x+j*w/8
        fadein=soft(t,980+j*2,1018+j*1.6)
        a=.45*old if old>.15 else 0
        if a:line(c,xx,y0-10,xx,y0+10,1.7,IVORY,a)
        line(c,xx,y0,xx,y0+11,1.55,IVORY,.64*k)
        if fadein:
            line(c,xx,y0-6,xx,y1,1.1 if j!=4 else 1.8,IVORY,(.12 if j%4 else .25)*fadein)
            if j<8:line(c,xx+w/16,y0,xx+w/16,y0+6,1.6,IVORY,.4*fadein)
    if t>985:
        a=soft(t,985,1031)
        for j in range(3):
            y=ROWS[j+1]
            for i in range(16):
                xx=x+i*w/16
                disc(c,xx,y,3.8,IVORY,.28*a)
    a=1.-soft(t,985,1003)
    if a:chips(c,'2 bars',960,929+55*k,25,IVORY,490,a)
    if t>=1000:
        tail=soft(t,1004,1034)
        chips(c,'2 bars',238,962,26,IVORY,490,tail)
        for j in range(2):
            chips(c,str(j+1),x+j*w/2,962,26,IVORY,490,tail)
def playhead(c,t):
    if t>=1241:return
    q=content(t)
    x=between(318,FIRST_X,q)
    w=between(1284,SPAN,q)
    y=between(855,926,q)
    pos=phase8(t)
    xx=x+w*pos
    k=pwr(t,1011,1045)
    line(c,xx,between(y,240,k),xx,y,1.8,IVORY,.9*k)
    disc(c,xx,y,6+3*q,IVORY)
    if k:disc(c,xx,between(y,240,k),6.2*k,IVORY)
def drum_note(c,j,q,t,beat):
    # Convert the colored cue point to an instrument-specific printed verb.
    x0=318+1284*beat/8
    yy=855-28*(j==2)
    x=between(x0,xm(beat),q)
    y=between(yy,ROWS[j+1],q)
    last=when(7,beat)
    dt=t-last
    fresh=exp(-max(0.,dt)/6.7)if dt>=0 else 0.
    color=EMB[j]
    loc(c,x,y,1.+fresh*.24)
    if j==0:
        radi=between(14,32,q)
        disc(c,0,0,radi,color)
        disc(c,0,0,radi*.56,INK,q,.09*radi)
    elif j==1:
        r=between(11,28.5,q)
        disc(c,0,0,r,color)
        loc(c,0,0,q,17)
        line(c,-25,-7,25,-7,4.8,INK)
        line(c,-25,7,25,7,4.8,INK)
        c.restore()
    else:
        r=between(6.5,31.,q)
        if q<.1:disc(c,0,0,r,color)
        else:
            tall=between(6.5,16,q)
            gap=between(0,5,q)*(1.-fresh)
            dome(c,0,-gap,2*r,tall,BLUSH)
            dome(c,0,gap,2*r,tall,BLUSH,angle=180)
    if q>.65 and fresh>0.:
        disc(c,0,0,33+21*(1.-fresh),color,fresh*q,3.)
    c.restore()
def unfold(c,t):
    for j,name in enumerate(NAMES):
        for beat,who in (DRUMS if j<2 else [(.5,'Hat'),(1.5,'Hat'),(2.5,'Hat')]):
            if who!=name:continue
            for b in (beat,beat+4):
                if j==2 and t<when(7,b):
                    # The repeated appearance of the next hat is tied to completion of bar one.
                    du=soft(t,1040,1064)
                    if b<4 or not du:continue
                    opacity(c,du)
                    drum_note(c,j,1.,t,b)
                    c.restore()
                    continue
                u=971+8*j+b*1.95
                k=pwr(t,u,u+35,1.84)
                drum_note(c,j,k,t,b)
def mapslot(k,j):
    b,d,ch=INTERVALS[k]
    w=SPAN*(d/8)-9
    x=xm(b)+w*.5
    p=VOICINGS[ch][j]
    lift=(p-VOICINGS[0][j])*3.6
    y=437-j*61-lift
    return x,y,w,41
def melody(c,t):
    # Reuse the note positions and quarter-note fractions shown on the first Arrange surface.
    for k in range(8):
        b,d,ch=INTERVALS[k]
        onset=when(7,b)
        hit=t-onset
        pulse=flash(t,[onset],5.)*pressure(k)
        for j in range(3):
            x,y,w,h=mapslot(k,j)
            delay=991+k*2.9+(2-j)*2.1
            q=lift(t,delay,delay+36,2.4)
            if q<.004:continue
            if (k,j)==(5,1) and t>=1207:continue
            col=PIGMENTS[j]
            amp=1.-.19*pulse
            if q<.85:dome(c,x,y+34*(1.-q),w,h*amp*q,col,soft(q,.1,.81))
            else:arch(c,x,y+34*(1.-q),w,h*amp*q,col,INK,dot=0,ring=1.36*u(hit,0,17))
            disc(c,x,y+9+4*pulse,4.6,col,q)
        x,w=mapslot(k,2)[0::2]
        alpha=soft(t,991+k*3,1027+k*3)
        tone(c,['Bb','Dm','C'][ch],x,229,29,IVORY,490,(.60+.40*flash(t,[onset],18.))*alpha)
def session(c,t):
    c.clear(ink(INK))
    masterhead(c,t,1.)
    grid(c,t)
    bellseat(c,t)
    melody(c,t)
    unfold(c,t)
    drumseat(c,t)
    playhead(c,t)
def score_pass(c,t):
    if t<963:passage(c,t)
    else:session(c,t)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:score_pass(c,f),f'session-{f}.png')
