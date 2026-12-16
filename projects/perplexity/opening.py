"""Before It Pops / scene 1.

Negative space opens the first word, which then survives a match cut. The
original sphere leaves a phrase as an attachment, with its size, lettering
and crop resolved in a measured Search composer.
"""
from frame import *
import rim
MENISCUS=.62
NEGATIVE=1.16
X0,Y0=960.,540.
TITLE=76.
T_WT=456
T_LS=-.026
ASK='Why does this bubble go dark?'
ASK_S=16.3
ASK_WT=433
QPARTS=('Why','does','this bubble','go dark?')
WIDGET=520.
WH=192.
Z=2.755
WX=960-.5*WIDGET*Z
WY=370.
WP=WX+17.*Z,WY+15.*Z,78.*Z
PX,PY=WP[0]+WP[2]*.5,WP[1]+WP[2]*.5
ATT_R=WP[2]*.428
TX,TY=WX+20.*Z,WY+114.*Z
EX=TX+width(ASK,ASK_S,ASK_WT)*Z
PHRASE_BASE=536.
L='Why does'
R='go dark?'
LRAD=119.
L_SPACE,R_SPACE=38.,36.
L0=width(L,TITLE,T_WT,T_LS)
R0=width(R,TITLE,T_WT,T_LS)
A=960-(L0+L_SPACE+LRAD*2+R_SPACE+R0)*.5
B=A+L0+L_SPACE+LRAD
C=B+LRAD+R_SPACE
WHY_W=width('Why',TITLE,T_WT,T_LS)
DOES_X=A+letter_x(L,'does',TITLE,T_WT,T_LS)
Q_X=tuple(TX+Z*letter_x(ASK,token,ASK_S,ASK_WT,0.) for token in QPARTS)
BUBBLE=dict(seed=3,pose=.038,light=.021,shift=58.,control=(0.,1.,0.,0.))
STORY_START=43
CAPTURE=170
CONFIRM=254

def why_location(f):
    x=mix(960,A+WHY_W*.5,curve(f,28,66,(.36,.0,.22,1.)))
    y=PHRASE_BASE
    return x,y
def first(s):
    f=s.f
    if 'negative' not in s.parent.setup:
        # Eight-bit area coverage at 3x the reference size. Mapped directly
        # through film thickness at each fragment in the shell shader.
        rgba,lay,c=plate(864,432,None)
        stop_clear(c)
        c.scale(3.,3.)
        txt(c,'Why',144,72,TITLE,SNOW,T_WT,'c',1,T_LS)
        s.stage.register('negative',rgba[:,:,3])
        s.parent.setup['negative']=True
    x,y=why_location(f)
    # Large shutter of film admits the first word. The upper front is
    # already moving on frame zero. No exposure fade out of black.
    p=curve(f,-7,44,(.17,.54,.67,1.))
    cap=curve(f,-2,32,(.33,.02,.28,1.))
    cx=1221.-66.*p-(960.-x)*.72
    cy=1189.-68.*p
    radius=1328.-139.*p
    duration=norm(f,-3,44)
    aim=(-.196+.016*duration,-.411-.082*duration)
    if NEGATIVE>0.:
        # Tilt the opaque gobo on its support. The physical domain of
        # vanishing reflectance now wipes across, revealing letters in turn.
        landing=smooth(f,-2.,24.)
        aim=(aim[0]-.042*(1.-landing),aim[1]+NEGATIVE*.112*(1.-landing))
        why=(x,y,1.,smooth(f,25.,32.))
    else:
        why=(x,y,smooth(f,8,19),smooth(f,25,32))
    s.take('orb',center=(cx,cy),radius=radius,time=1.13+f*.02403,
           dark=.13+.63*cap,aim=aim,extra=why,style=2,
           **{**BUBBLE,'light':-.054+.075*p,'pose':-.018+.056*p})
def shell_props(f):
    freeze=min(f,CAPTURE)
    breath=norm(freeze,43,123)
    intent=curve(freeze,127,170,(.41,.016,.147,1.))
    i=out(freeze,43,69,2.4)
    t=norm(freeze,43,CAPTURE)
    x=ellipse((B+46.*(1-i),524.+14*i-4.*sin(breath*pi)),(807.,257.),(PX,PY),intent)
    r=LRAD+67.*(1-i)+2.4*sin(breath*pi)
    r=mix(r,ATT_R,intent)
    dark=.76-.18*smooth(freeze,43,89)+.172*smooth(freeze,79,131)
    return {**BUBBLE,'dark':dark,'center':x,'radius':r,
            'time':2.17+.00713*(freeze-43),'light':.021+.084*sin(t*pi),
            'pose':.038+.058*t,'aim':(-.18+.012*t,-.493+.025*t),
            'squeeze':.013*sin(t*4.77)*sin(t*pi)+.019*sin(intent*pi)}
def photo(s):
    cfg=shell_props(CAPTURE)
    cfg.update(center=(256.,256.),radius=512.*.428)
    return s.photo('prompt-sphere',**cfg)
def title_positions(f):
    x,y=why_location(f)
    pos0=x-WHY_W*.5,y
    q1=curve(f,44,74,(.18,.49,.21,1.))
    q2=curve(f,47,78,(.2,.41,.13,1.))
    # Words leave from behind the original subject, along the same baseline.
    pos1=mix(B-45.,DOES_X,q1),PHRASE_BASE
    pos2=(B,PHRASE_BASE)
    pos3=mix(B-R0+56.,C,q2),PHRASE_BASE
    return [pos0,pos1,pos2,pos3]
def phrase(c,f,shade,live_center):
    orig=title_positions(f)
    # Once the aperture starts closing, carry each word into the actual
    # question line. The inter-word spacing reaches measured UI values.
    v=curve(f,134,173,(.53,.022,.18,1.))
    off=curve(f,136,172,(.42,.012,.22,1.))
    newline=mix(PHRASE_BASE,TY,v)
    for k,t in enumerate(QPARTS):
        if k==2 and f<145:continue
        fromX,_=orig[k]
        align=mix(fromX,Q_X[k],off)
        size=mix(TITLE,ASK_S*Z,v)
        wght=int(round(mix(T_WT,ASK_WT,v)))
        spacing=mix(T_LS,0.,v)
        left=mix(A,TX,off)
        if f>=134 and k:
            measured=left+letter_x(ASK,t,size,wght,spacing)
            if k in (1,2):align=measured
            elif k==3:
                # The last words wait on their mark as the noun opens a
                # gap. A smooth minimum removes a 67 px switch on the
                # first fractional sample of the inserted phrase.
                under=max(0.,54.-abs(C-measured))
                align=min(C,measured)-under*under/216.
        alpha=1.
        y=newline
        if k==2:
            q=curve(f,145,167,(.2,.64,.27,1.))
            # The words occupy the place the bubble has just vacated.
            y=newline+size*1.16*(1.-q)
            alpha=smooth(f,145,153)
        # Occlusion behind the sphere is the first reveal, then behind
        # the same baseline the noun moves in as the image leaves.
        first=f<76
        x1=live_center if first and k==3 else -50.
        x2=live_center if first and k==1 else 1980.
        with crop(c,x1,newline-size*.83,x2-x1,size*1.467):
            txt(c,t,align,y,size,shade,wght,'l',alpha,spacing)
def aperture_pts(f):
    # A finite throat cut from the same flow as the missing cap. It draws
    # down to the actual radiused square of the photo preview. No page zoom.
    p=curve(f,129,169,(.39,.0,.176,1.))
    q=curve(f,143,169,(.27,.0,.29,1.))
    wx,wy,ww=WP
    sx,sy=shell_props(f)['center']
    a=mix(1422.,ww*.5,p)
    b=mix(1212.,ww*.5,p)
    x=mix(940.,PX,curve(f,133,169,(.39,.03,.24,1.)))
    y=mix(526.,PY,p)-62.*sin(p*pi)
    # Guaranteed room around the held sphere, even at maximal acceleration.
    r=shell_props(f)['radius']
    a=max(a,abs(sx-x)+r+10.)
    b=max(b,abs(sy-y)+r+10.)
    rCorner=mix(min(a,b),Z*8.,q)
    pts=[]
    n=192
    for i in range(n):
        theta=2*pi*i/n
        dx,dy=cos(theta),sin(theta)
        ax,ay=max(1e-8,abs(dx)),max(1e-8,abs(dy))
        # Intersection with the rounded corners, given a radial bearing.
        if ay*a/ax<=b-rCorner:r0=a/ax
        elif ax*b/ay<=a-rCorner:r0=b/ay
        else:
            px,py=a-rCorner,b-rCorner
            dot=px*ax+py*ay
            r0=dot+sqrt(max(0.,dot*dot-px*px-py*py+rCorner*rCorner))
        wave=.046*sin(3.*theta+.72+1.9*p)+.026*sin(7.*theta-.3-1.6*p)
        wave+=.008*sin(12.*theta+1.36+p*3.1)+.003*sin(21.*theta+2.-p*3.2)
        r0*=1.+wave*(1.-q)+.044*sin(theta*2.-p*.77-.13)*(1.-q)
        pts.append((x+dx*r0,y+dy*r0))
    return pts
def compose_home(c,f):
    hit=triangle(f,246,254,262)
    awake=out(f,133,173)
    hot=smooth(f,236,246)*smooth(f,258,254)
    active=awake
    # Brand paths are centered by visible bounds. Only the composer has a
    # focus glow, measured from the real web search field.
    wordmark=curve(f,153,172,(.18,.43,.22,1.))
    if wordmark>0:mark(c,960,223.+19.*(1.-wordmark),474.,'wordmark',INK,smooth(f,153,165))
    with local(c,WX,WY,Z):
        ui.composer(c,'',w=WIDGET,h=WH,attach=True,drawphoto=False,caret=0,
              active=active,hot=hot,hit=hit,working=smooth(f,254,261),placeholder='')
    caret=watch(f,172,174,195,198)+watch(f,224,227,247,249)
    if caret>0:rect(c,EX+1.3,TY-9.15*Z,.84*Z,18.3*Z,INK,.51,caret)
def home_field(c,s,f):
    # The focus glow changes only in value. Keep its exact native sample
    # underneath the moving words, which expose at a shorter shutter.
    k=int(round(f))
    cache=s.assets.get('focus_base')
    if cache is None or cache[0]!=k:
        sheet=sk.Surface(s.w,s.h)
        cc=sheet.getCanvas()
        cc.clear(color(PAPER))
        cc.scale(s.z,s.z)
        compose_home(cc,k)
        cache=(k,sheet.makeImageSnapshot())
        s.assets['focus_base']=cache
    c.save()
    c.resetMatrix()
    c.drawImage(cache[1],0.,0.)
    c.restore()
def still_photo(c,s):
    place(c,photo(s),*WP,WP[2],8.*Z)
def unlit(s,c):
    if 'opening_dark' not in s.assets:
        sheet=sk.Surface(s.w,s.h)
        p=sheet.getCanvas()
        p.scale(s.z,s.z)
        blue_black(p)
        s.assets['opening_dark']=sheet.makeImageSnapshot()
    c.save()
    c.resetMatrix()
    c.drawImage(s.assets['opening_dark'],0.,0.)
    c.restore()
def assemble(s):
    f=s.f
    cfg=shell_props(f)
    x=cfg['center'][0]
    if f<129:
        c=s.start(COAL)
        unlit(s,c)
        phrase(c,f,SNOW,x)
        s.lay('orb',**cfg,backdrop=0.)
    elif f<170:
        c=s.start(PAPER)
        home_field(c,s,f)
        phrase(c,f,INK,x)
        perimeter=aperture_pts(f)
        mask=closed_spline(perimeter)
        with stencil(c,mask):
            unlit(s,c)
            phrase(c,f,SNOW,x)
            s.lay('orb',**cfg,backdrop=0.)
        # The edge is wet for a few frames, and dries with the last trace
        # of crown just as the photographic radius is reached.
        a=watch(f,128,140,147,165)
        if MENISCUS:
            rim.stripe(c,perimeter,f,MENISCUS)
        elif a>0:
            drawpath(c,mask,'#477278',.47*a,4.2)
            drawpath(c,mask,'#bcdee3',.57*a,1.4)
    else:
        c=s.start(PAPER)
        compose_home(c,f)
        still_photo(c,s)
        if f<173:phrase(c,f,INK,x)
        else:txt(c,ASK,TX,TY,ASK_S*Z,INK,ASK_WT)
def draw(s):
    if s.f<STORY_START:first(s)
    else:assemble(s)

def inspect():
    print('title',A,B,C,DOES_X,WHY_W,'field',WP,Q_X,EX)
    for f in (0,15,28,42,43,44,49,53,60,74,114,130,135,140,145,150,155,160,169,170,174):
        kw=shell_props(max(43,f))
        loc=why_location(f)
        far=kw['center'][0]-kw['radius']
        title=title_positions(f)
        print(f,[round(x[0],1) for x in title],'ball',round(kw['center'][0]),round(kw['radius']),'clear',round(far-loc[0]-WHY_W*.5))
if __name__=="__main__":
    if len(sys.argv)>1:
        proof('open-a',[(t,draw) for t in (0,24,49,100,147,210)],width=672,cols=2,native=[1,3,5])
    else:inspect()
