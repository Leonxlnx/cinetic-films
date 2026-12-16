"""Photographed surfaces. Distances are in film-plane pixels unless a local scale is supplied."""
from optics import *
from score import F,B,SR
from functools import lru_cache

TILE_A=(105,112,108,124,104,101,110,115,117,127,130,103,114,109,119,107)
STORY=(107,108,109,113,112,115,117,104,105,130)
FIELDS=(130,124,120,119,117,116,115,114,113,112,110,109,108,107,105,104,103,101)
CROPS={107:(.52,.41),108:(.56,.54),109:(.50,.50),112:(.94,.18),105:(.51,.22),130:(.12,.50),124:(.68,.46),110:(.23,.54),117:(.54,.52),119:(.18,.19),104:(.65,.45),115:(.10,.5),127:(.13,.37),125:(.73,.42),114:(.45,.42),113:(.48,.61),101:(.26,.45)}
def photo(p,k,x,y,w,h,r=0,a=1,z=1,ax=None,ay=None,dx=0,dy=0):
    fx,fy=CROPS.get(k,(.5,.5))
    p.picture(k,x,y,w,h,r,a,ax if ax!=None else fx,ay if ay!=None else fy,z,dx,dy)
def logo(p,x,y,h):
    m=logoasset()
    p.c.drawImageRect(m,R(x-.734*h,y-.734*h,1.468*h,1.468*h),CUBIC)
def account(p,x,y,d):
    p.dot(x,y,d/2,0xfce8c3)
    p.label('M',x,y,d*.52,0x6f490a,500)
def masthead(p,y=113,a=1):
    logo(p,123,y,106*a)
    p.glyph('add',1439,y,75,SUB,a=a)
    p.glyph('notifications',1614,y,75,SUB,a=a)
    account(p,1791,y,106*a)
def memories(p,x,y,w,h,rows):
    for i,(k,title) in enumerate(rows):
        l=x+i*(w+27)
        with p.scope(l,y):
            p.clip(0,0,w,h,w*.148)
            photo(p,k,0,0,w,h)
            p.grad(0,h*.53,w,.48*h,[(0x07121a,0),(0x081119,.09),(0x061325,.58)], [0,.38,1])
            p.label(title,w*.095,h-85,56,WHITE,520,0)
def nav(p,f,y=872,pick=0,push=0):
    # Floating Android four-target navigation. Search remains a separate circular action.
    x=960-690
    h=209
    u=1146
    cw=3.0
    p.shadow(x,y-h/2,u,h,h/2,.20,17,9)
    p.box(x,y-h/2,u,h,h/2,0xf8fafd)
    p.box(x+26,y-77,377,154,77,SKY)
    p.glyph('image',x+102,y,75,ONSKY,1)
    p.label('Photos',x+245,y,55,ONSKY,500)
    p.label('Collections',x+615,y,55,SUB,440)
    p.label('Create',x+971,y,55,SUB,440)
    xx=x+u+145
    r=h/2-6*push
    p.shadow(xx-r,y-r,2*r,2*r,r,.18,17,9)
    p.dot(xx,y,r,mix(0xf8fafd,SKY,push))
    p.glyph('search',xx,y,84-4*push,INK)
    return xx,y
def searchbox(p,text,y,h=164,x=109,w=1702,cursor=False,fill=PALE,alpha=1):
    p.box(x,y-h/2,w,h,h/2,fill,alpha)
    p.glyph('arrow_back',x+96,y,72,SUB,a=alpha)
    if text:
        width=p.label(text,x+185,y,64,INK,420,0,alpha)
        if cursor:p.box(x+193+width,y-40,4,80,2,BLUE,alpha)
        p.glyph('close',x+w-99,y,69,SUB,a=alpha)
    else:
        p.label('Search',x+190,y,64,SUB,400,0,alpha)
        p.glyph('mic',x+w-96,y,70,SUB,a=alpha)
def check(p,x,y,r,t=1,solid=BLUE):
    if t<.001:return
    q=1+.09*sin(pi*t)
    p.dot(x,y,r*q,WHITE,t)
    p.dot(x,y,(r-5)*q,solid,t)
    x1,y1=x-.4*r,y
    x2,y2=x-.12*r,y+.27*r
    x3,y3=x+.41*r,y-.3*r
    a=linear(t,0,.4)
    p.line(x1,y1,lerp(x1,x2,a),lerp(y1,y2,a),.118*r,WHITE,t)
    b=linear(t,.4,1)
    if b:p.line(x2,y2,lerp(x2,x3,b),lerp(y2,y3,b),.118*r,WHITE,t)
def thumb_grid(p,keys,x,y,w,g=8,cols=4,degrees=None,chips=None,step=0,sizes=None,active=False):
    for i,k in enumerate(keys):
        l=x+i%cols*(w+g); top=y+(i//cols)*(w+g)
        a=degrees[i] if degrees else 1
        v=chips[i] if chips else 0
        if a<.002:continue
        ww=w*(.95+.05*a)
        yy=top+step*(1-a)
        if chips is not None:p.box(l,yy,ww,ww,0,WASH,v)
        border=round(w*.065)*v
        rr=round(w*.076)*v
        photo(p,k,l+border,yy+border,ww-2*border,ww-2*border,rr,a,z=1+(.04*(1-a)))
        if chips is not None:
            if active and not v:
                p.dot(l+w*.115,yy+w*.115,w*.071,0x132463,.3)
                p.dot(l+w*.115,yy+w*.115,w*.071,WHITE,.98,4)
            check(p,l+w*.115,yy+w*.115,w*.083,v)
def datebar(p,y,txt='Tue, Oct 5, 2021',icon=True,alpha=1):
    p.label(txt,92,y,50,INK,465,0,alpha)
    if icon:p.glyph('check_circle',1823,y,62,SUB,a=alpha)
def starbar(p,f,y=100,star=0,alpha=1,location=True):
    p.grad(0,0,1920,290,[(0x040808,.50*alpha),(0x061128,0)])
    p.glyph('arrow_back',105,y,76,WHITE,a=alpha)
    if location:
        p.label('Oct 5, 2021',220,y-30,47,WHITE,500,0,alpha)
        p.label('6:09 AM',220,y+34,39,WHITE,412,0,alpha)
    p.glyph('star',1628,y,78*(1+.09*sin(pi*star)),WHITE,int(star>=.39),a=alpha)
    p.glyph('more_vert',1812,y,75,WHITE,a=alpha)
def actionbar(p,y=945,alpha=1):
    p.grad(0,786,1920,294,[(0x101212,0),(0x020303,.58*alpha)])
    for i,(g,s) in enumerate(zip(['share','tune','add','delete'],['Share','Edit','Add to','Delete'])):
        cx=252+472*i
        p.glyph(g,cx,y-33,69,WHITE,a=alpha)
        p.label(s,cx,y+44,44,WHITE,430,.5,alpha)
def button(p,x,y,text,icon=None,w=244,h=110,push=0,primary=True,a=1,size=43):
    k=.96 if push==1 else 1-.042*push
    fg=WHITE if primary else INK
    color=mix(BLUE,0x0842a0,push) if primary else mix(PALE,WASH,push)
    with p.scope(x,y,k):
        p.box(*C(0,0,w,h),h/2,color,a)
        if icon:
            advance1=advance(text,size,500)+size*1.64
            p.glyph(icon,-advance1/2+size*.60,0,size*1.22,fg,a=a)
        p.label(text,0 if not icon else size*.82,0,size,fg,500,.5,a)
def create(p,y=252,x=219,w=1482,push=0,choice=0):
    p.shadow(x,y,w,1060,99,.09,32,8)
    p.box(x,y,w,1060,99)
    p.label('Create',x+86,y+110,62,INK,500,0)
    for i,(name,glyph) in enumerate(zip(['Album','Video maker','Collage','Cinematic photo'],['photo_album','movie','auto_awesome_mosaic','motion_photos_on'])):
        yy=y+260+i*164
        if i==choice and push:p.box(x+35,yy-77,w-70,154,74,WASH,push*.78)
        p.glyph(glyph,x+125,yy,74,INK,weight=420)
        p.label(name,x+264,yy,55,INK,405,0)
def playbar(p,y,elapsed='0:02',total='0:12',playing=True):
    p.glyph('pause' if playing else 'play_arrow',453,y,64,INK,1)
    p.label(elapsed+' ',960,y,41,INK,490,1)
    p.label('/ '+total,960,y,41,SUB,435,0)
    p.glyph('volume_off',1467,y,60,INK,1)
def toolsrow(p,x=960,y=869,w=1320,push=0):
    with p.scope(x,y,w/1320):
        for i,(glyph,title) in enumerate(zip(['aspect_ratio','palette','music_note','tune','text_fields'],['Resize','Templates','Music','Adjust','Text'])):
            cx=(i-2)*265
            z=push if i==2 else 0
            with p.scope(cx,0,1-z*.043):
                p.box(*C(0,0,252,205),48,mix(0xeff3fa,0xd3e3fd,z))
                p.glyph(glyph,0,-29,72,0x3c4043,1 if i==2 else 0)
                p.label(title,0,56,36,0x5f6368,490)
@lru_cache(maxsize=4)
def trace(nbars=420):
    path=ROOT/'proof'/'score-first.wav'
    import soundfile as sf
    with sf.SoundFile(path) as a:
        a.seek(round(29.04*SR))
        data=a.read(round(16*B*SR),dtype='float32')
    data=data[:len(data)//nbars*nbars].reshape(nbars,-1)
    mag=np.sqrt(np.mean(data*data,axis=1))
    return np.clip(mag/np.percentile(mag,99),.02,1)
def soundstrip(p,x,y,w,h,dots=1,offset=0):
    with p.scope():
        p.clip(x,y-h*.09,w,h*1.1)
        p.box(x,y,w,h,h*.18,0xc4eed0)
        barw=h*.051
        m=trace()
        for i in range(-1,int(w/barw)+2):
            j=i+offset
            mh=h*(.12+.60*m[round(j)%len(m)])
            xx=x+(i+.47-offset%1)*barw
            p.line(xx,y+(h-mh)/2,xx,y+(h+mh)/2,h*.021,0x146c2e)
        if dots:
            r=h*.062
            for i in range(1,11):
                xx=x+i*w/11
                p.dot(xx,y+.008*h,r*1.17,WHITE,dots)
                p.dot(xx,y+.008*h,r,0x0f5223,dots)
def timeline(p,keys,x,y,w,h,selected=None,pos=.54,timing=None,fit=False,audio=True,dots=1,offset=0):
    n=len(keys)
    splits=timing or tuple(i/n for i in range(n+1))
    if audio:soundstrip(p,x,y+h*1.06,w,h*.66,dots,offset)
    for i,k in enumerate(keys):
        l=x+w*splits[i]+3
        cw=w*(splits[i+1]-splits[i])-6
        if cw<=1:continue
        with p.scope():
            p.clip(l,y,cw,h,h*.12)
            if fit:photo(p,k,l,y,cw,h)
            else:
                tw=h*1.20
                for j in range(math.ceil(cw/tw)):
                    photo(p,k,l+j*tw,y,tw+.4,h)
    if selected!=None:
        l=x+splits[selected]*w
        ww=w*(splits[selected+1]-splits[selected])
        edge=h*.27
        p.box(l-edge,y,ww+edge*2,h,h*.14,BLUE)
        photo(p,keys[selected],l+2,y+h*.06,ww-4,h*.88,h*.1)
        for xx in (l-edge*.5,l+ww+edge*.5):
            p.line(xx,y+h*.32,xx,y+h*.68,h*.065,WHITE)
    px=x+w*pos
    ph=h*(1.93 if audio else 1.24)
    p.shadow(px-h*.02,y-h*.12,h*.04,ph,h*.02,.25,9,7)
    p.line(px,y-h*.12,px,y-h*.12+ph,h*.041,INK)
def beatpanel(p,x=960,y=530,press=0):
    p.box(*C(x,y,1056,605),101,0xe7edf5)
    p.label('Beat matching',x-453,y-173,77,INK,405,0)
    p.label('Match your video edits to the music’s beat?',x-453,y-20,44,SUB,407,0)
    p.label('Keep current trims',x-217,y+162,47,BLUE,500)
    p.box(*C(x+263,y+162,329,115),57,BLUE,.11*press)
    p.label('Match beats',x+263,y+162,47,BLUE,500)

