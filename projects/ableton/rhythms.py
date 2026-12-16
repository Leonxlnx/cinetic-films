"""Editorial motion extending the active rows beyond the borders of Clip View.
All positions are measured in the 1920 x 1080 gate. No run-time random keys.
"""
from editor import *
from sync import onsets,tail,before,attack
from dataclasses import dataclass

MID_X=GX+8*DX
MID_Y=GY+2*DY

@dataclass(frozen=True)
class Gate:
    x:float
    y:float
    z:float
    def map(self,q):return 960.+(q[0]-self.x)*self.z,540.+(q[1]-self.y)*self.z
    def place(self,c):frame(c,960.,540.,self.z,(self.x,self.y))
def travel(g1,g2,t):
    return Gate(mix(g1.x,g2.x,t),mix(g1.y,g2.y,t),g1.z*(g2.z/g1.z)**t)
def pin(world,pixels,z):
    return Gate(world[0]-(pixels[0]-960)/z,world[1]-(pixels[1]-540)/z,z)
def lock_target(g1,g2,t,anchor):
    p1=g1.map(anchor)
    p2=g2.map(anchor)
    goal=tuple(mix(a,d,t) for a,d in zip(p1,p2))
    return pin(anchor,goal,g1.z*(g2.z/g1.z)**t)
def row_y(i):return V0+DY*i

@lru_cache(maxsize=40)
def glyphs(word,k,ls):
    font,f,m=g.face(k)
    buf=g.hb.Buffer();buf.add_str(word);buf.guess_segment_properties()
    g.hb.shape(font,buf,{'kern':True,'liga':True})
    v=f.getPaths([a.codepoint for a in buf.glyph_infos])
    x=0.;out=[]
    for p,r in zip(v,buf.glyph_positions):
        if p is not None:p=sk.Simplify(p)
        out.append((p,(x+r.x_offset)/m,-r.y_offset/m,r.x_advance/m))
        x+=r.x_advance+ls*m
    return (out,x/m-ls,m)
def kerned(c,word,x,y,size,ink=PAPER,k='Jost620',ls=-.027,opacity=1.,state=None,stroke=0.):
    if opacity<=.001:return
    run,total,m=glyphs(word,k,ls)
    x-=size*total/2.
    for j,(p,tx,ty,w) in enumerate(run):
        if p is None:continue
        dx,dy,zx,zy,angle,col,o=(0.,0.,1.,1.,0.,ink,opacity) if state is None else state(j,len(run),ink,opacity)
        xf(c,x+size*(tx+w*.5)+dx,y+size*(ty+.337)+dy,size*zx/m,angle,size*zy/m)
        c.translate(-m*w*.5,0.)
        c.drawPath(p,paint(col,o,stroke*m/size))
        c.restore()

def lane(b):
    # The folded grid translates as the active row changes.
    return 3.-2.*smooth(b,10.68,11.44,2.1)-smooth(b,12.4,12.98,2.0)
def focal(b):
    if b<10.99:return 3,'Kick'
    if b<12.66:return 1,'Stick'
    return 0,'Hat'
def head(c,b,variant=1):
    i,name=focal(b)
    if i==3:a,d=7.34,10.99
    elif i==1:a,d=10.99,12.66
    else:a,d=12.66,15.72
    on=arrival(b,a,a+.416,2.74);off=soft(b,d-.277,d)
    scale=335 if i!=1 else 305
    # Plosive and metallic attacks generate different recoil envelopes.
    t=tail(b,onsets(i));v=before(b,onsets(i))
    notes=tuple(q[0] for q in ACTIVATE if q[1]==i)
    tc=tail(b,notes)
    body=1.-arrival(t,0.,.466 if i==3 else .304,2.56)
    punch=max(body,.47*(1.-arrival(tc,0.,.27,1.76)))
    tension=soft(.13-v,0.,.13)
    x=960.;y=368.
    def state(j,n,ink,o):
        t1=arrival(b,a+.036*j,a+.482+.037*j,3.98)
        t2=soft(b,d-.36+.037*j,d-.06+.019*j)
        delay=.036*(n-j if i==3 else j)
        snap=exp(-max(0.,t-delay)*9.1)*sin(max(0.,t-delay)*24.)
        distance=1.-t1+t2
        ymove=(1.-t1)*215.-238*t2
        if i==3:
            sy=1.-.117*body+.103*snap+.026*tension
            sx=1.+.041*body
            ymove-=18*snap
            spin=-4.*distance
        elif i==1:
            sy=1.+.11*punch
            sx=1.-.02*punch
            ymove-=17*snap
            spin=7.*distance+(-1 if j<2 else 1)*2.1*punch
        else:
            sy=1.-.04*body+.147*snap
            sx=1.+.031*snap
            spin=3.*snap+3.*distance
        tone=tint(ink,YELLOW,.248*body+.518*snap)
        return 0.,ymove,sx,sy,spin,tone,o*(1.-t2)*t1
    if variant==0:
        title(c,name,x,y,252+11*punch,PAPER,'Jost620',-.028,.5,on*(1.-off))
        return
    c.save();c.clipRect(rect(128,36,1664,588))
    if variant==1:
        # Contours open with the sound and die back into the letterform.
        for j in [3,2,1]:
            if punch<.022:break
            def offset(k,n,col,o):
                dx,dy,zx,zy,spin,tone,opacity=state(k,n,col,o)
                return dx+(j*(1 if i==1 else 0)*10*punch),dy-j*13.*punch,zx,zy,spin,col,opacity
            kerned(c,name,x,y,scale,YELLOW,'Jost620',-.029,min(1.,punch*1.14)*(.86-j*.173),offset,2.35)
        kerned(c,name,x,y,scale,PAPER,'Jost620',-.029,1.,state)
    if variant==2:
        # Large paired rhythm stamps. Stagger is tied to actual sixteenth positions.
        for j in range(3):
            xc=960+(j-1)*549
            k=1. if j==1 else .248+.367*punch
            ink=PAPER if j==1 else YELLOW
            kerned(c,name,xc,367+(j-1)*punch*41.,202 if i!=1 else (215 if j==1 else 176),ink,'Jost620',-.023,k,state,0. if j==1 else 3.9)
    if variant==3:
        # Type set in three horizontal strata, like the three rows below.
        for j in range(3):
            xj=960.+(j-1)*55*punch
            echo=.26+.295*punch
            kerned(c,name,xj,159+j*184,154 if j!=1 else 202,YELLOW if j!=1 else PAPER,'Jost740',-.03,echo if j!=1 else 1.,state,0 if j==1 else 3.8)
    c.restore()
LEFT=Gate(698.,243.,2.856)
STEPS=Gate(625.,203.,1920./526.)
def dim_rows(c,b,gate):
    strength=.51*smooth(b,16.38,16.92,1.87)*(1.-soft(b,18.61,18.99))
    if strength<.001:return
    gate.place(c)
    # Keep both the row name and the exact Steps column fully lit.
    rr(c,332,125,2610,76,0,BG,strength)
    rr(c,332,277,2610,218,0,BG,strength)
    rr(c,332,51,242,74,0,BG,strength)
    rr(c,650,51,2280,74,0,BG,strength)
    rr(c,650,201,2280,76,0,BG,strength*.52)
    c.restore()
def exposed_gate(b):
    if b>=16.38:return travel(LEFT,STEPS,smooth(b,16.38,17.65,1.58)),0.
    pull=soft(b,6.36,7.59)
    push=smooth(b,15.41,16.38,1.81)
    isolated=pull*(1.-push)
    deck=pin((MID_X,row_y(lane(b))),(960.,728.),.818)
    if b<10.:return lock_target(LEFT,deck,isolated,(U0,row_y(3))),isolated
    return travel(LEFT,deck,isolated),isolated
def exposed(c,b,variant=1):
    # On a held control frame the safe rectangle includes every track label
    # and excludes the adjacent Clip panel and lower tabs.
    rr(c,0,0,1920,1080,0,BG)
    gate,isolated=exposed_gate(b)
    focus_y=row_y(lane(b))
    yy=gate.map((MID_X,focus_y))[1]
    if isolated<.996:
        a=mix(0,yy-35.*gate.z,isolated)
        z=mix(1080.,yy+35.*gate.z,isolated)
        c.save();c.clipRect(rect(0,a,1920,z-a))
        gate.place(c);live(c,b);c.restore();c.restore()
    else:
        gate.place(c)
        c.clipRect(rect(GX,focus_y-37.85,DX*16,75.7))
        for i in range(4):
            for j in range(span(display_beat(b),i)):
                x=GX+j*DX+2;y=GY+i*DY+3
                if abs(i-lane(b))<=1.05:cell(c,b,i,j,x,y,hot=attack(b,i,j,.29)*.77)
        c.restore()
    if b>7.32 and b<15.72:head(c,b,variant)
    if b>16.38:dim_rows(c,b,gate)
    finger(c,b,gate.map(interaction(b)),1.+.107*gate.z)

def carry_seven(c,b):
    # The exact Inter numeral from the value field travels to the first
    # position of the caption. Change its font during the pull.
    if b>=22.93:return
    x0,y0=STEPS.map((STEP_X,row_y(1)))
    t=smooth(b,18.78,19.81,1.55)
    stop=soft(b,22.07,22.93)
    x=mix(x0,490.,t)
    y=mix(y0,315.,t)-sin(t*pi)*26.
    swell=smooth(b,18.77,19.46,1.58)*(1.-soft(b,19.46,20.21))
    z=(mix(21.86*STEPS.z,204.,t)+224.*swell)*(1.+attack(b,1)*.035*t)
    tone=tint(INK,YELLOW,soft(b,18.84,19.29))
    j=soft(b,18.67,18.97)
    if j<1.:
        c.save()
        text_ui(c,'7',x,y,20.2*STEPS.z,INK,k='Semibold',alpha=1.-j)
        g,_=crossing_gate(b)
        left,top=g.map((590.,row_y(1)-11))
        c.clipRect(rect(left,top,step_fill(7)*g.z,22*g.z))
        text_ui(c,'7',x,y,20.2*STEPS.z,INVERT,k='Semibold',alpha=1.-j)
        c.restore()
    kerned(c,'7',x,y,z,tone,'Jost620',-.026,j*(1.-stop))
def numberline(c,b,weight=1.):
    carry_seven(c,b)
    y0=315.
    r=soft(b,22.07,22.93)
    for i,word in enumerate(('against','16'),start=1):
        color=PAPER
        x=(490.,927.,1431.)[i]
        sz=(204.,162.,204.)[i]
        opacity=weight*arrival(b,19.63+.099*i,20.33+.108*i,3.)*(1.-r)
        def state(j,n,ink,o):
            p=arrival(b,19.74+.08*i+j*.029,20.48+.071*i+j*.027,3.77)
            size=1.+(attack(b,3)*.035 if i==2 else 0.)
            return 0.,(1.-p)*127.,size,size,0.,ink,o*p
        kerned(c,word,x,y0,sz,color,'Jost620',-.026,opacity,state)
def exterior_gate(b):
    return pin((MID_X,MID_Y),(960.,mix(696.,540.,smooth(b,22.21,24.,1.9))),
               mix(.852,.89,smooth(b,22.21,24.,1.9)))
def crossing_gate(b):
    q=smooth(b,18.76,20.57,1.852)
    return lock_target(STEPS,exterior_gate(b),q,(U0,row_y(1))),q
def crossing(c,b):
    # Pan out from the teal value to the full 16-column gate.
    rr(c,0,0,1920,1080,0,BG)
    gate,q=crossing_gate(b)
    if q<1.:
        layer(c,1.-soft(q,.06,.858))
        gate.place(c)
        live(c,b)
        # Repaint the field below the numeral, then remove the surrounding UI.
        y=row_y(1)-11
        rr(c,590,y,54,22,0,FIELD)
        rr(c,590,y,step_fill(7),22,0,TEAL)
        a=soft(b,18.64,18.98)
        rr(c,339,41,552,437,0,BG,a)
        rr(c,887,41,2120,85,0,BG,a)
        rr(c,887,429,2120,58,0,BG,a)
        c.restore()
        dim_rows(c,b,gate)
        c.restore()
    if q>.08:
        gate.place(c)
        for i in range(4):
            for j in range(span(display_beat(b),i)):
                x=GX+j*DX+2;y=GY+i*DY+3
                cell(c,b,i,j,x,y,flat=soft(b,22.13,23.96),hot=attack(b,i,j,.31)*.76)
        c.restore()
    numberline(c,b)

