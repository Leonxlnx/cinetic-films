"""Artwork for the desktop handoff. Native UI macOS proportions as described in SOURCES.md."""
from studio import *
from graphics import profile_draw,ROSTER
ISO=0xF2F2F2
SUB=0x979797
FROST=0xFFFFFF
GRAY=0x333333
PANE=0x242424
TITLE=0xEBEBEC
REPLY=0x303030
USER=0xECECE8
DATA='22'
MEDIA='24'
LAUNCH='launch'
ROLES=[('Launch Bot','Demo Day · Fri, 10 AM ET',LAUNCH),
       ('Data Bot','Waitlist updated.',DATA),
       ('Media Bot','Brand assets synced.',MEDIA)]
DEMO='Invite the waitlist to Demo Day.'
@memo(1)
def tools():
    from bs4 import BeautifulSoup
    d=BeautifulSoup((B/'identity/overview.html').read_text('utf8'),'html.parser')
    svg=d.find('div',class_='baby-grok-bot-shell').select('svg')
    return {name:([svgpath(t['d']) for t in svg[i].select('path')],float(svg[i].get('stroke-width',0))) for i,name in ((0,'search'),(1,'plus'),(4,'pin'),(12,'arrowRight'),(13,'computer'),(14,'add'),(15,'mic'),(16,'send'))}
def glyph(c,key,x,y,size=14,i=ISO,alpha=1):
    paths,stroke=tools()[key]
    with save(c):
        k=size/300.
        c.translate(x,y);c.scale(k,k);c.translate(-150,-150)
        for p in paths:
            c.drawPath(p,ink(i,alpha))
            if stroke:c.drawPath(p,ink(i,alpha,stroke))
def label(c,s,x,y,n=14,w=430,i=ISO,align=0,k=-.0107,o=1):
    # Align to the lowercase x-height. A descender never changes a row's position.
    u=place(s,x,0,n,w,k,INTER,align)
    v=place('Ae',0,y,n,w,k,INTER)
    t=u.baseline
    with save(c):
        c.translate(0,v.baseline-t)
        c.drawPath(u.path,ink(i,o))
    return u
def sample(fn,w,h,ss=6):
    d=sk.Surface(w*ss,h*ss)
    c=d.getCanvas();c.clear(0);c.scale(ss,ss);fn(c)
    return pix(d.makeImageSnapshot())

def header(c):
    for j,key in enumerate((0xFF5F57,0xFEBC2E,0x28C840)):
        x=22+20*j
        c.drawCircle(x,22,6,ink(key))
        c.drawCircle(x,22,5.75,ink(0,.2,.5))
    for j,name in enumerate(('search','plus')):
        x=208+44*j
        c.drawCircle(x,28,18,ink(0,.065,blur=1.2))
        c.drawCircle(x,28,18,ink(0x262626,.89))
        c.drawCircle(x,28,17.75,ink(0xFFFFFF,.119,.5))
        glyph(c,name,x,28)
    paint(c,16,56,254,32,10,FROST,.07)
    paint(c,16.25,56.25,253.5,31.5,9.75,FROST,.12,.5)
    glyph(c,'search',34,72,15,0x646464)
    label(c,'Search',50,72,13,426,0x777777,k=-.0062)

def persona(c,y,name,fragment,avatar,skip=False,amt=1):
    if not skip:profile_draw(c,avatar,42,y,33.05,opacity=amt)
    label(c,name,68,y-9,14,532,TITLE,k=-.0025,o=amt)
    label(c,fragment,68,y+10,13,430,SUB,k=-.004,o=amt)

def screen_print(c):
    header(c)
    # First profile is moving separately into the selected row.
    for j,r in enumerate(ROLES):
        persona(c,123+j*58,*r,skip=j==0)
    # Right pane landmarks, separated spatially to preserve crisp mips.
    profile_draw(c,LAUNCH,20,293,16.53)
    label(c,'Launch Bot',35,293,13,478,ISO,k=-.0061)
    glyph(c,'computer',275,293,14,0xAAAAAA)
    label(c,'Demo Day',144,335,35,541,FROST,.5,-.029)
    label(c,'Friday, 10 AM ET',144,370,13,474,0xD5F9FF,.5,-.014)
    label(c,'Who should I invite?',14,402,14,416,ISO)
    # Short command is at a genuine live cursor position.
    label(c,'Message Launch Bot',7,433,14,418,0x777779)
    u=label(c,DEMO,7,463,14,430,ISO)
    return u

def small_icons(c):
    for j,(key,tint) in enumerate([('add',0xB7B7B7),('mic',0x141414),('send',0x141414),('computer',0xDDDDDD)]):
        glyph(c,key,j*32+16,16,14,tint)
def cue_curve():
    a=place(DEMO,7,0,14,430,-.0107,INTER,0)
    # Word contacts, animated group entry in between. The boundary is in the
    # empty ink between clusters, respecting ligatures, native metrics and spaces.
    rng=np.random.default_rng(411)
    starts=[];t=0
    for j,g in enumerate(a.clusters):
        start={0:0,7:9.6,11:15.6,20:26.,23:30.4,28:37.}.get(g.start)
        if start is not None:t=start
        if starts:t=max(starts[-1]+.5,t)
        starts.append(t)
        t+=rng.uniform(.72,1.42)
    result=[]
    print('glyph times',[(g.text,round(341+x)) for g,x in zip(a.clusters,starts)])
    x=[g.ink[0] for g in a.clusters]
    y=[g.ink[2] for g in a.clusters]
    for f in np.arange(330,410,.25):
        t=f-341
        i=np.searchsorted(starts,t,side='right')-1
        if i<0:k=6.;a0=6.
        else:
            end=y[i]+.5 if i==len(y)-1 else (y[i]+x[i+1])*.5
            old=6.5 if i==0 else .5*(x[i]+y[i-1])
            k=end
            a0=k+1.6
        result.append((k,a0))
    return np.array(result).astype('f')
def generate():
    data=sample(screen_print,288,480,6)
    texture('desktop',data)
    texture('icons',sample(small_icons,128,32,12))
    t=cue_curve()
    with (A/'typebeat.flt').open('wb') as h:
        h.write(struct.pack('<III',len(t),1,4))
        h.write(np.c_[t,t].astype('<f4').tobytes())
    print('mask',len(t),'windows',t[0],t[-1])
if __name__=='__main__':generate()
