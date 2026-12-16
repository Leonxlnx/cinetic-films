"""Small product controls reconstructed from the first-party references in credits.md."""
from inkline import *

def chevron(c,x,y,size=12,ang=0,color=SUB,a=1):
    with save(c,x,y,size/12,ang):
        path(c,[(-2,-3.7),(1.6,0),(-2,3.7)],color,1.3,a)
def plus(c,x,y,r=5,color=GREY,a=1,s=1.35):
    line(c,x-r,y,x+r,y,color,s,a);line(c,x,y-r,x,y+r,color,s,a)
def dots(c,x,y,color=GREY,a=1):
    for i in [-5.25,0,5.25]:circ(c,x+i,y,1.42,color,a)
def tick(c,x,y,size=12,color=WHITE,a=1,w=1.75,p=1):
    with save(c,x,y,size/12):
        pts=[(-4.3,.25),(-1.27,3.17),(4.38,-3.17)]
        if p<.36:shape2=[pts[0],inter(pts[0],pts[1],p0(p,0,.36))]
        else:shape2=[pts[0],pts[1],inter(pts[1],pts[2],p0(p,.36,1))]
        if p>0:path(c,shape2,color,w,a)
def star(c,x,y,r=6.9,color=SUB,a=1):
    def p(i):
        s=r if i%2==0 else .525*r
        return s*sin(i*pi/5)+x,y-s*cos(i*pi/5)
    pts=[p(i) for i in range(10)]
    path(c,poly(pts,True),color,1.27,a)
def priority(c,x,y,value=3,color=GREY,a=1):
    if value>3:
        box(c,x-6.5,y-6.5,13,13,color,2,a)
        box(c,x-.9,y-4,1.8,5.4,BG,.7,a);circ(c,x,y+3.45,1.05,BG,a)
    elif value>0:
        for i in range(3):
            h=5+3.45*i
            box(c,x-6+i*4.68,y+5.9-h,2.88,h,color,1.02,a if i<value else .26*a)
    else:
        for i in (-4.65,.0,4.65):
            box(c,x+i-1.6,y-.82,3.2,1.63,color,.55,a)
def triage_symbol(c,x,y,size=16,color=VIOLET,a=1,solid=False):
    with save(c,x,y,size/16):
        if solid:circ(c,0,0,7,color,a)
        else:circ(c,0,0,6.3,color,a,1.55)
        clr='14161C' if solid else color
        path(c,[(-4.15,0),(-1.35,-2.62),(-1.35,-.67),(1.35,-.67),(1.35,-2.62),(4.15,0),(1.35,2.62),(1.35,.67),(-1.35,.67),(-1.35,2.62)],clr,0,a)
def status(c,x,y,state='Backlog',size=15,a=1,p=1):
    if state=='Triage':return triage_symbol(c,x,y,size,'FF8743',a,True)
    with save(c,x,y,size/16):
        if state=='Done':
            circ(c,0,0,6.94,'6877E6',a)
            tick(c,0,.09,10.8,'121521',a,1.95,p)
        elif state=='Backlog':
            for i in range(10):
                alpha=i*pi/5
                circ(c,sin(alpha)*6.15,cos(alpha)*6.15,.935,'9A9DA7',a)
        elif state in ('In Progress','In Review','Todo'):
            fill={'Todo':'BBC1C8','In Progress':'F6C834','In Review':'49C19B'}[state]
            circ(c,0,0,6.1,fill,a,1.65)
            angle={'Todo':0,'In Progress':90,'In Review':229}[state]
            if angle and p:c.drawArc(R(-4.2,-4.2,8.4,8.4),-90,angle*p,True,paint(fill,a))
        elif state=='Canceled':
            circ(c,0,0,6.97,'7F828B',a)
            with save(c,angle=45):plus(c,0,0,3.5,'1A1B1F',a,1.6)
def cycle(c,x,y,size=16,color=GREY,a=1,p=1):
    with save(c,x,y,size/16,180*(1-p)):
        ring(c,0,0,5.68,25,137,color,1.5,a)
        ring(c,0,0,5.68,205,137,color,1.5,a)
        path(c,[(2.15,-2.26),(5.5,-1.7),(6.1,-5.0)],color,1.45,a)
        path(c,[(-2.15,2.26),(-5.5,1.7),(-6.1,5.0)],color,1.45,a)
def branch(c,x,y,color=GREY,size=16,a=1,kind='branch'):
    with save(c,x,y,size/16):
        if kind=='branch':
            line(c,-4,-4.8,-4,4.8,color,1.55,a)
            path(c,[(-4,3.1),(-4,-2,4.3,1.5,4.3,-4.8)],color,1.6,a)
            ends=[(-4,-5.2),(-4,5.2),(4.3,-4.8)]
        if kind=='merged':
            line(c,-4,-4.8,-4,4.8,color,1.5,a)
            path(c,[(-4,-4.6),(-4,.8,1,1.95,4,1.95)],color,1.55,a)
            ends=[(-4,-5.1),(-4,5.2),(4.2,1.95)]
        if kind=='pull':
            line(c,-4,-4,-4,3.7,color,1.55,a)
            path(c,[(4.4,3.9),(4.4,-1.6),(4.4,-4.6,1.4,-4.6),(.6,-4.6)],color,1.6,a)
            path(c,[(1.35,-7.3),(-1.55,-4.6),(1.35,-1.8)],color,0,a)
            ends=[(-4,-4.9),(-4,5.15),(4.4,5.1)]
        for u,v in ends:
            circ(c,u,v,1.8,'17191F',a);circ(c,u,v,1.8,color,a,1.25)
def control(c,kind,x,y,size=16,color=GREY,a=1):
    with save(c,x,y,size/16):
        if kind=='slider':
            for yy,dx in [(-4.3,3),(0,-3.1),(4.3,1)]:
                line(c,-6.6,yy,dx-2.1,yy,color,1.42,a);line(c,dx+2.1,yy,6.6,yy,color,1.42,a)
                box(c,dx-1.03,yy-1.9,2.06,3.8,color,.62,a)
        elif kind=='filter':
            for i,w in enumerate((6.4,4.1,1.55)):line(c,-w,-4.5+i*4.2,w,-4.5+i*4.2,color,1.48,a)
        elif kind=='sidebar':
            box(c,-6.4,-5.3,12.8,10.6,color,2.32,a,1.52)
            line(c,-2.4,-5.05,-2.4,5.05,color,1.46,a)
        elif kind=='cube':
            path(c,poly([(-6,-3.3),(0,-6.55),(6,-3.3),(6,3.4),(0,6.8),(-6,3.4)],True),color,1.41,a)
            path(c,[(-5.8,-3.14),(0,0),(5.8,-3.14)],color,1.2,a)
            line(c,0,0,0,6.41,color,1.22,a)
        elif kind=='intelligence':
            path(c,[(-5.65,-5.65),(-.1,0),(-5.65,5.65)],color,1.72,a)
            for i in range(8):
                if i in (3,5):continue
                an=i*pi/4
                line(c,3.65*cos(an),3.65*sin(an),7*cos(an),7*sin(an),color,1.58,a)
        elif kind=='train':
            box(c,-5.6,-6.65,11.2,11.9,color,3.,a)
            box(c,-4.1,-4.65,8.2,4.1,'1B1D2F',1.25,a)
            line(c,-3.5,4.35,-5.2,6.6,color,1.4,a);line(c,3.5,4.35,5.2,6.6,color,1.4,a)
            for i in (-2.77,2.77):circ(c,i,2.47,.9,'191D30',a)
        elif kind=='map':
            path(c,poly([(-6.25,-4.4),(-2.05,-6.45),(2.05,-4.45),(6.3,-6.45),(6.3,4.4),(2.05,6.45),(-2.05,4.45),(-6.25,6.45)],True),color,1.49,a)
            line(c,-2.05,-6.1,-2.05,4.3,color,1.2,a);line(c,2.05,-4.2,2.05,6.2,color,1.2,a)
        elif kind=='tag':
            path(c,poly([(-6,-5.8),(.15,-5.8),(6.5,.65),(.75,6.45),(-6,-.3)],True),color,1.44,a)
            circ(c,-2.65,-2.5,1.07,color,a)
        elif kind=='dislike':
            path(c,poly([(-4,1),(-5.7,.45),(-6,-1.1),(-4.74,-4.55),(-4.35,-6.2,-2.4,-6.2),(2.86,-6.2),(3.25,.25),(1.26,1.64),(-.32,6.3),(-2,7,-2.3,5.6),(-2,1)],True),color,1.39,a)
            box(c,3.39,-6.05,2.7,6.16,color,.75,a,1.24)
        elif kind=='preview':
            circ(c,0,.3,2.72,color,a,1.4);line(c,2,2.4,4.55,5,color,1.4,a)
            for angle in [0,90,-90]:
                with save(c,angle=angle):
                    path(c,[(-6.7,-2.25),(-6.7,-5.32),(-6.7,-6.58,-5.32,-6.58),(-2.24,-6.58)],color,1.5,a)
        elif kind=='external':
            path(c,[(-1,-5.7),(-4.3,-5.7),(-6,-5.7,-6,-3.95),(-6,4.3),(-6,6,-4.3,6),(4.2,6),(6,6,6,4.3),(6,1.25)],color,1.52,a)
            path(c,[(1.55,-6),(6,-6),(6,-1.55)],color,1.42,a)
            line(c,5.4,-5.4,-.92,.92,color,1.4,a)
        elif kind=='calendar':
            box(c,-6.2,-5.54,12.4,11.62,color,2.48,a,1.46)
            box(c,-6.2,-5.5,12.4,3.26,color,1.14,a)
        elif kind=='files':
            line(c,-6.5,-4.1,6.4,-4.1,color,1.6,a)
            path(c,[(-4.38,-4.1),(-4.38,-1.52),(-4.38,.05,-2.82,.05),(5,.05)],color,1.5,a)
            path(c,[(-1.5,0),(-1.5,2.66),(-1.5,4.32,.08,4.32),(4.5,4.32)],color,1.5,a)
        elif kind=='link':
            with save(c,angle=45):
                path(c,[(-3.2,-.8),(-3.2,-4.8),(-3.2,-8.71,3.2,-8.71,3.2,-4.8),(3.2,-.8)],color,1.37,a)
                path(c,[(-3.2,.8),(-3.2,4.8),(-3.2,8.71,3.2,8.71,3.2,4.8),(3.2,.8)],color,1.37,a)
                line(c,0,-3.7,0,3.7,color,1.4,a)
        elif kind=='user':
            circ(c,0,0,6.4,color,a,1.45)
            circ(c,0,-1.6,2.23,color,a)
            path(c,[(-4.06,4.55),(-3.79,.93,3.79,.93,4.06,4.55),(0,6.1)],color,0,a)
        elif kind=='release':
            box(c,-6.65,-6.65,13.3,13.3,color,4,a)
            path(c,[(-3.85,2.35),(0,-4.1),(3.85,2.35)],'141519',0,a)
        elif kind=='search':
            circ(c,-1.15,-1.15,4.65,color,a,1.54)
            line(c,2.32,2.3,6,6,color,1.54,a)
        else:raise KeyError(kind)

PALETTE={'Mia':'407C8E','Kai':'D1715D','Ian':'855EB3','Zoe':'48857F','Leo':'6B7F9E','Eli':'4170BF','Pia':'C67B56','Tom':'4F6ECD'}
INITIALS={'Mia':'ML','Kai':'KO','Ian':'ID','Zoe':'ZA','Leo':'LS','Eli':'EK','Pia':'PS','Tom':'TY'}
def person(c,x,y,name='Mia',r=8,a=1,online=0):
    color=PALETTE[name]
    circ(c,x,y,r,color,a)
    txt(c,INITIALS[name],x,y-.22,r*.88,'FFFFFF',510,a,.5,k=-.05)
    if online:
        circ(c,x+r*.75,y+r*.71,r*.335,BG,online)
        circ(c,x+r*.75,y+r*.71,r*.233,'49AE79',online)
def team(c,x,y,a=1):
    box(c,x-8,y-8,16,16,'2D3044',3,a)
    control(c,'map',x,y,13,'8B91FA',a)
def chip(c,x,y,title='Bug',color='F46464',a=1):
    width=tw(title,11.4,455)+29
    box(c,x,y-9.65,width,19.3,'36363B',10,a,.86)
    circ(c,x+10.3,y,4.2,color,a)
    txt(c,title,x+19.2,y-.08,11.4,'B0B1BA',455,a)
    return width
def elevated(c,x,y,w,h,r=8,color='202125',glint=.65,lift=1,a=1):
    if a<=0:return
    box(c,x,y+8*lift,w,h,'010211',r,.48*a,b=11*lift)
    box(c,x,y+3*lift,w,h,'000000',r,.68*a,b=3.5*lift)
    box(c,x-.5,y-.56,w+1,h+1,'000000',r+.6,.53*a,s=1.4)
    box(c,x,y,w,h,grad(x,y,x+.22*w,y+h,[blend(color,'484A53',.095),color]),r,a)
    box(c,x,y,w,h,grad(x,y,x+.15*w,y+h,[blend('525764','8A8F99',glint*.3),'41434D','3E404C']),r,.85*a,s=.85)
def caret_button(c,x,y,selected=False):
    box(c,x,y-11,44,22,'2B2C32' if selected else '202124',6)
    box(c,x,y-11,44,22,'34353A',6,1,.84)
    control(c,'slider',x+15,y,15,'A9ABB1')
    chevron(c,x+32,y,9,90)
def separator(c,x,y,width,color=BORDER,a=1):
    line(c,x,y,x+width,y,color,.76,a)

