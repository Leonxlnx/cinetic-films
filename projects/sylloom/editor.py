"""Short views of the fictional Sylloom editor. Word, instrument and time slots
share a constant coordinate system. Sources in the score are the actual hits.
"""
from signature import *
from meter import source

ORCHID='6633c0'
LAVENDER='dccbff'
SUN='ffd16a'
HONEY='995208'
LIGHTBG='faf8f6'
LOW='493d53'
EDGE='776a81'
GRAY='706675'
SELECT='ffdaa0'
HEAD=150
TOP=606
TLEFT=443
TRIGHT=1785
DX=(TRIGHT-TLEFT)/4

def tabicon(c,x,y,mode,col,size=1):
    with local(c,x,y,size):
        if mode==0:
            # Two live cables
            for z in (-1,1):
                p=curve((-15,9*z),(-7,9*z,-4,9*z,0,0),(5,-9*z,8,-9*z,15,-9*z))
                line(c,p,col,3)
            for x1,y1 in [(-15,-9),(15,-9),(-15,9),(15,9)]:dot(c,x1,y1,3,col)
        if mode==1:
            segment(c,-14,-13,-14,13,col,3)
            segment(c,14,-13,14,13,col,3)
            segment(c,-9,0,9,0,col,3)
            for d in (-1,1):line(c,curve((d*5,-5),(d*10,0),(d*5,5)),col,2.4)
        if mode==2:
            line(c,curve((-13,-6),(-13,-12),(13,-12),(13,-6)),col,3.3)
            segment(c,0,-12,0,12,col,3.3)
            segment(c,-6,12,6,12,col,3.3)
        if mode==3:
            line(c,curve((-12,-5),(-12,10),(-12,15,-7,15),(10,15),(14,15,14,11),(14,-5)),col,3)
            line(c,curve((-7,-7),(1,-15),(9,-7)),col,3)
            segment(c,1,-14,1,6,col,3)

def label_base(c,text,x,y,size,fill,weight=474,tracking=-.021,left=True):
    run=shape(text,size,weight,tracking)
    paint(c,tx(run.full,x-(run.b.left() if left else run.cx),y),fill)

def header(c,mode=0,tracker=None,accent=ORCHID):
    signature(c,209,78,42,1)
    segment(c,349,55,349,101,GRID,2.2)
    label_base(c,'Designed',394,90,34,INK,515,-.018)
    dot(c,558,80,2.9,'988c9b')
    label_base(c,'KV',577,90,34,GRAY,462,-.018)
    # Typesetting and sync are one document. The short unframed indicators
    # are not popups and stay on the same baseline while the canvas plays.
    nav=[('Link',894),('Timing',1083),('Type',1281)]
    for i,(tag,x)in enumerate(nav):
        fill=accent if i==mode else GRAY
        tabicon(c,x-28,79,i,fill,1.10)
        label_base(c,tag,x+7,91,37,fill,551 if i==mode else 461,-.018)
    label_base(c,'Export',1684,91,34,INK,518,-.02,False)
    tabicon(c,1770,78,3,INK,1.01)
    segment(c,110,HEAD,1810,HEAD,'e1dbe2',2)
    loc=mode if tracker is None else tracker
    center=np.interp(loc,[0,1,2],[909,1117,1302])
    width=np.interp(loc,[0,1,2],[145,181,160])
    rect(c,center-width/2,HEAD-3,center+width/2,HEAD+3,accent,3)

def voice_sign(c,title,x,y,size,col,level=0,a=1):
    with local(c,x,y,size/40):
        if title=='Kick':
            # A single broad crest against the two short crests of Clap.
            q=curve((-20,8),(-12,8,-15,-12,0,-12),(15,-12,12,8,20,8))
            line(c,q,col,5+1.6*level,a)
        if title=='Clap':
            q=curve((-18,8),(-11,8,-13,-13,-8,-13),(-4,-13,-5,4,0,4),(5,4,4,-13,8,-13),(13,-13,11,8,18,8))
            line(c,q,col,4.6+level,a)
        if title=='Split':
            for j in [-1,1]: 
                q=curve((j*7,-12),(j*16,-12),(j*16,12),(j*7,12))
                line(c,q,col,3,a)
            segment(c,0,-16,0,16,col,2.8,a)
        if title=='Loop':
            line(c,curve((10,-11),(-7,-11),(-14,-11,-14,-4),(-14,4)),col,3,a)
            line(c,curve((-10,11),(7,11),(14,11,14,4),(14,-4)),col,3,a)
            for i in [-1,1]:line(c,curve((i*5,-i*16),(i*11,-i*11),(i*5,-i*6)),col,3,a)

def timeline_x(q):
    return TLEFT+q*DX

@lru_cache(maxsize=12)
def packet(tag):
    # Signed maxima for each 1 ms audio section. Use a single path so
    # the editor packet and the lifted strike have the same silhouette.
    if tag=='Kick':
        n=330
        grain=54
    else:
        n=194
        grain=48
    y=source(tag.lower()).mean(1)
    steps=n*48//grain
    v=y[:steps*grain].reshape(steps,grain)
    hi=np.maximum(0,v.max(1));lo=np.minimum(0,v.min(1))
    maxamp=max(hi.max(),-lo.min())
    def profile(z):
        a=np.abs(z/maxamp)
        return a**.69*(1-uvec(np.linspace(0,1,len(a)),.68,1))
    high=profile(hi);low=profile(lo)
    p=sk.Path()
    p.moveTo(0,0)
    for i,v in enumerate(high):p.lineTo(i*n*DX/(480*steps),-46*float(v))
    for i in range(len(low)-1,-1,-1):p.lineTo(i*n*DX/(480*steps),46*float(low[i]))
    p.close()
    return p

def uvec(v,a,b):
    v=np.clip((v-a)/(b-a),0,1)
    return v*v*(3-2*v)

def voice(c,tag,x,y,col,scale=1,opacity=1,vertical=1):
    with local(c,x,y,scale,scale*vertical):paint(c,packet(tag),col,opacity)

def score(c,q,accent=0,fade=1,advance=1,one=0,two=0,show=True):
    # q belongs to a four-beat loop. Each lane contains precisely the
    # selected accents on the track, not a purported isolation of the mix.
    rect(c,-12,TOP,1932,1092,INK)
    x=timeline_x(q%4)
    if fade<=.001:return
    rise=1-fade
    with local(c,0,26*rise):
        say(c,'125 bpm',128,685,33,MIST,473,-.01,fade,'left')
        segment(c,275,667,275,703,EDGE,2.1,fade)
        say(c,'4/4',304,685,33,MIST,467,-.01,fade,'left')
        for i in range(17):
            l=timeline_x(i*.25)
            if i%4==0:
                segment(c,l,711,l,1013,EDGE,1.65,.58*fade)
                if i<16:
                    active=0<=q%4-i/4<1
                    say(c,str(i//4+1),l+3,673,33,SNOW if active else 'c2b5c8',520,-.02,fade)
            else:
                segment(c,l,704-(8 if i%2 else 17),l,704,EDGE,1.8,fade)
                if i%2==0:
                    segment(c,l,727,l,1013,EDGE,1.0,fade*.26)
        for k,(y,tag,col,d) in enumerate([(796,'Kick',LILAC,one),(942,'Clap',YOLK,two)]):
            level=beat((q-k)%2,0,1,.65)
            x0=172
            voice_sign(c,tag,x0,y,48*(1+.11*level),col,level,fade)
            say(c,tag,x0+54,y,47,SNOW,495,-.018,fade,'left')
            if d>.001:
                dot(c,381,y,5.5,col,fade*d)
            segment(c,TLEFT,y,TRIGHT,y,LOW,2,fade)
            for i in [k,k+2]:
                xpos=timeline_x(i)
                weight=beat(q%4,i,.11,.44)
                phase=clamp(advance*2.7-i*.51)
                if phase<=0:continue
                with crop(c,xpos-2,y-80,xpos+phase*270,y+80):
                    voice(c,tag,xpos,y,col,1,(.58+.42*d)*fade,1+.26*weight)
            if k==0:segment(c,122,869,1798,869,'372b42',1.8,fade)
        if show:
            # The compact head reaches the x-coordinate of each onset.
            path=curve((x-8,705),(x+8,705),(x,717),None)
            paint(c,path,SNOW,fade)
            segment(c,x,710,x,1015,SNOW,2.5,fade)
            dot(c,x,1015,4.2,SNOW,fade)

@lru_cache(maxsize=18)
def words(text='Play it again',size=168,y=349):
    L=shape(text,size,479,-.036)
    x0,y0=L.origin(960,y)
    labels=[]
    start=0
    for part in text.split(' '):
        p=tx(L.slice(start,start+len(part)),x0,y0)
        labels.append(p)
        start+=len(part)+1
    return tuple(labels)

def named_target(c,path,tag,progress=1,height=505,hit=0,alpha=1,selected=False):
    # Assigned sources share the two halves of the identity.
    b=path.computeTightBounds()
    x=b.centerX()
    if tag=='Kick':
        fill=PURPLE;bg=LAVENDER
    elif tag=='Clap':
        fill=HONEY;bg=SUN
    else:
        fill=INK;bg='e8e1e9'
    w=178
    opening=progress
    if progress>.001:
        a=alpha
        l=x-w*.5*opening
        r=x+w*.5*opening
        y=height
        # The arriving pressure wave becomes the symbol. Only open
        # the name once there is room for the entire word.
        h=35*u(opening,0,.36)
        rect(c,l,y-h,r,y+h,blend(bg,LILAC,.1*hit),34,a)
        if opening>.08:
            form=u(opening,.08,.42)
            slide=u(opening,.37,.91)
            voice_sign(c,tag,x-46*slide,y,40*form,fill,hit,a*form)
        if opening>.65:
            text=u(opening,.65,1)
            with local(c,x+24*opening,y,.78+.22*text):
                say(c,tag,0,0,38,INK,536,-.02,a*text)
        if selected:
            line(c,square(l-7,y-39,r+7,y+39,39),fill,2.5,a)

def hovering(c,p,tag,s=1,y=0,accent=None):
    b=p.computeTightBounds()
    col=accent or (PURPLE if tag=='Kick' else HONEY)
    l,t,r,z=b.left()-17,b.top()-20+y,b.right()+17,b.bottom()+17+y
    for x,dx in [(l,1),(r,-1)]:
        for v,dy in [(t,1),(z,-1)]:
            a=curve((x+15*dx*s,v),(x,v,x,v+15*dy*s))
            line(c,a,col,4,s)
    dot(c,(l+r)/2,z,5,col,s)

def editor_static(c,phase=0):
    c.clear(color(LIGHTBG))
    header(c)
    p=words()
    for i,path in enumerate(p):
        col=[PURPLE,HONEY,INK][i]
        paint(c,path,col if phase==i else INK)
        if i<2:named_target(c,path,('Kick','Clap')[i])
        if i==phase:hovering(c,path,('Kick','Clap')[i])
    score(c,2.5 if phase==0 else 1.07,one=1,two=1)

if __name__=='__main__':still(lambda c:editor_static(c,1),'editor-still.png')
