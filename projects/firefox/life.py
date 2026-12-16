"""Original micro-sites and the educational material that moves through the browser."""
from browser import *
from specimen import plate

SEA='#00326A'
INKSEA='#0E2430'
AURORA='#A2FFDF'
CREAM='#FEF9F1'
GREY='#5A6464'
RUST='#C73F15'
SUN='#FA7B20'
GRID='#CAC4B9'

def river(c,x,y,size=28,col=INKSEA,angle=0,op=1):
    with local(c,x,y,size/24,angle):
        seg(c,-8,0,8.2,0,col,1.52,op)
        draw(c,poly([(1.6,-6.5),(8.2,0),(1.6,6.5)]),col,1.52,op)
def sun(c,x,y,size,col=SUN,op=1):
    with local(c,x,y,size/34):
        circ(c,0,0,16.75,col,op)
        for k,r in enumerate([8,12,16,19,21]):
            dy=6+k*2
            seg(c,-18,dy,18,dy,CREAM,.8+.22*k,op)

def depth_chart(c,w,h,depth=3700,time=0,hot=0,readout=None):
    # Interactive scroll from the lit surface toward the midnight zone.
    u=smooth(depth,0,3700)
    photo(c,'ocean.jpg',0,0,w,h,anchor=(.5,.012+.14*u),zoom=1.003+.026*u)
    rect(c,0,0,w,91,grad((0,0),(0,91),[rgba('#041D34',.67),rgba('#041D34',0)]))
    x0=35
    emblem(c,'depth',x0+13,33,28)
    web(c,'Soundings',x0+36,33,19.5,WHITE,520)
    caption(c,'The water column',w-35,33,13.4,WHITE,1)
    cy=h*.495
    scale=.089
    gx=w*.142
    # Actual tick spacing in metres with the selected depth enlarged.
    for j in range(0,8001,100):
        y=cy+(j-depth)*scale
        if y<72 or y>h-24:continue
        opacity_tick=smooth(y,76,151)*smooth(y,h-16,h-100)
        width=31 if j%500==0 else 13
        near=wave(j,depth,112)
        seg(c,gx-width,y,gx,y,'#DEF2F8',.8,.53*opacity_tick*(1-near))
        if j%500==0:label(c,f'{j:,}',gx-width-10,y,12,'#DFEEF0','inter',400,1,op=opacity_tick*(.8-.72*near))
    seg(c,gx-50,cy,gx+14,cy,AURORA,1.5)
    circ(c,gx+14,cy,3.8,AURORA)
    value=depth if readout is None else readout
    cat='Sunlight' if value<200 else 'Twilight' if value<1000 else 'Midnight'
    x=gx+47
    caption(c,'Ocean zones',x,cy-80,14.4,'#B6DCE5')
    web(c,cat+' zone',x,cy-25,42.5,WHITE,470,tracking=-.027)
    web(c,f'{int(value/10+.5)*10:,} m',x,cy+35,29.3,AURORA,450)
    if depth>1000:
        caption(c,'1,000 to 4,000 metres',x,cy+87,15,WHITE,op=.86*smooth(depth,1000,1900))
    caption(c,'Explore by depth',35,h-36,13,'#BEE3EB')
    for j in range(3):
        chevron(c,162,h-41+j*5,size=3.0,col='#BEE3EB',op=.25+j*.26)
    # The artwork's sparse natural sediment. Motion belongs to this page.
    rng=random.Random(822)
    for i in range(87):
        x=rng.random()*w;y=(rng.random()*h-time*rng.uniform(.012,.205)-depth*.013)%h
        size=rng.uniform(.16,.76)
        circ(c,x,y,size,WHITE,rng.uniform(.095,.58)*smooth(y,20,90)*smooth(y,h,h-70))
def drifters(c,w,h,t=0):
    # A second, clearly different site. One plate inset like a field microscope.
    paper='#FFF4E5'
    rect(c,0,0,w,h,paper)
    emblem(c,'plankton',49,37,29)
    web(c,'Drifters',76,37,22,'#662D30',500)
    caption(c,'Plankton library',w-34,37,13.5,'#662D30',1)
    seg(c,34,73,w-34,73,'#D6BAA8',.8)
    d=min(h*.68,w*.404)
    cx=w*.306;cy=h*.56
    with region(c,cx-d/2,cy-d/2,d,d,d/2):
        photo(c,'siphon.jpg',0,0,d,d,anchor=(.58,.5),zoom=1.34+.09*t)
    circ(c,cx,cy,d/2+8,'#9D5344',.5,.83)
    for i in range(26):
        a=(i-.38)*2*pi/26
        r=d*.5+7
        seg(c,cx+r*cos(a),cy+r*sin(a),cx+(r+7)*cos(a),cy+(r+7)*sin(a),'#953D37',.91,.54)
    x=w*.565
    web(c,'A floating colony',x,h*.29,37,'#702827',460)
    caption(c,'Fire belt siphonophore',x,h*.29+48,16,'#8E4439')
def gallery(c,w,h,progress=0):
    photo(c,'dusky.jpg',0,0,w,h,anchor=(1,.69),zoom=1.287+progress*.077)
    emblem(c,'blue',50,40,30)
    web(c,'Open sea',76,40,21,WHITE,540)
    caption(c,'Gallery',w-35,40,13,WHITE,1)
    web(c,'Dusky red jelly',w*.565,h*.29,37,WHITE,470)
    caption(c,'Poralia',w*.565,h*.29+48,16,'#D9EEFF')
    caption(c,'North Atlantic    /    Deep Connections 2019',w*.07,h-45,13,'#D9EEFF')
def masthead(c,w,eng=1,fixed=False):
    inset=25 if w<760 else 39
    emblem(c,'english',inset+13,36,29)
    web(c,'Estran',inset+36,36,22.2,INKSEA,500)
    if w>=760:
        for i,(fr,en,x) in enumerate([('Plancton','Plankton',316),('Méduses','Jellyfish',193),('À propos','About',61)]):
            caption(c,en if eng>.5 else fr,w-x,36,13.7,RUST if i==1 else INKSEA,.5)
    else:
        caption(c,'Field guide' if eng>.5 else 'Guide',w-inset,36,13.4,INKSEA,1)
    seg(c,inset,69,w-inset,69,GRID,.78)

def annotated(c,center,scale=.48,reveal=1,eng=True,compact=False):
    # Leader lines touch measured features of the original specimen drawing.
    x,y=center
    plate(c,x,y,scale,matte=CREAM)
    if reveal<=0:return
    tags=[(62,-5,170,-48,1,'Yellow spots','Taches jaunes'),
          (-65,13,-172,-18,-1,'Red canals','Canaux rouges'),
          (140,354,246,415,1,'Tentacles','Tentacules')]
    for j,(sx,sy,ex,ey,d,en,fr) in enumerate(tags):
        v=arrive(reveal,.14*j,.74+.13*j)
        if v<=0:continue
        origin=x+sx*scale,y+sy*scale
        dest=x+ex*scale,y+ey*scale
        p=mix(origin,dest,v)
        circ(c,*origin,2.4,WHITE,v)
        circ(c,*origin,1.62,INKSEA,v)
        line(c,origin,p,INKSEA,.74,v)
        flourish=smooth(v,.57,.97)
        end_x=p[0]+d*11*flourish
        seg(c,p[0],p[1],end_x,p[1],INKSEA,.74,flourish)
        label(c,en if eng else fr,end_x+7*d,p[1]-.5,14.4 if compact else 15,INKSEA,'inter',475,align=0 if d>0 else 1,tracking=-.009,op=smooth(v,.71,1))

def index_page(c,w,h,english=0,progress=.5,reveal=1,headline=True):
    rect(c,0,0,w,h,CREAM)
    masthead(c,w,english)
    eng=english>=.5
    scale=min(.69,h/912,w/1510)
    center=(w*.292,h*.31+1.9*sin(progress))
    annotated(c,center,scale,reveal,eng)
    cx=w*.59
    if headline:
        web(c,'Midnight jellies' if eng else 'Méduses de minuit',cx,h*.325,37.5,INKSEA,470)
    caption(c,'Illustrated guide' if eng else 'Guide illustré',cx,h*.325-47,14,RUST)
    caption(c,'Look for two lengths of tentacles.' if eng else 'Cherchez deux longueurs de tentacules.',cx,h*.325+52,15.2,GREY)
    caption(c,'Compare the red canals and yellow spots.' if eng else 'Comparez les canaux rouges et les taches jaunes.',cx,h*.325+77,15.2,GREY)
    line='Reveal name' if eng else 'Révéler le nom'
    size=web(c,line,cx,h*.325+132,17.4,RUST,485)
    river(c,cx+size+22,h*.325+132,20,RUST)
    return cx,h*.325
def plate_card(c,w,h,answer=1,reveal=1,hot=0,pressed=0,focus=.5):
    rect(c,0,0,w,h,CREAM)
    narrow=w<460
    # Adaptive layout of one article. Its title can be disclosed without leaving the tab.
    x=w/2
    web(c,'Midnight jellies',x,h*.076,15.4,RUST,475,.5,-.008)
    size=min((h-134)/746,w/1070)
    y=h*.24+focus
    annotated(c,(x+4,y),size,reveal,True,compact=True)
    cy=h-50
    if answer<.47:
        with local(c,x,cy,1-.041*pressed):
            with opacity(c,1-smooth(answer,0,.47),(-112,-36,224,72)):
                center_rect(c,0,0,168,41,tint(INKSEA,'#1D564D',hot),21)
                mid(c,'Reveal name',-11,0,15,WHITE,family='inter',weight=490,tracking=-.012)
                river(c,59,0,18,WHITE)
    if answer>.31:
        v=arrive(answer,.31,1,1.9)
        y0=cy+7*(1-v)
        web(c,'Crossota',x,y0-9,36.4,INKSEA,480,.5,-.022,v)
        caption(c,'Marianas    /    3,700 m',x,y0+24,14,GREY,.5,smooth(answer,.46,1))

def field(c,w,h,answer=1,reveal=1,hot=0,pressed=0,focus=.5):
    rect(c,0,0,w,h,CREAM)
    masthead(c,w,1)
    with region(c,0,70,w,h-70):
        plate_card(c,w,h-70,answer,reveal,hot,pressed,focus)
def journal(c,w,h,paste=1,caret=1):
    bg='#F7FAF6'
    dark='#0A3730'
    rect(c,0,0,w,h,bg)
    emblem(c,'notes',48,37,28)
    web(c,'Logbook',73,37,20,dark,500)
    caption(c,'Notebook',w-115,37,14,dark,1)
    caption(c,'Search',w-34,37,14,dark,1)
    seg(c,32,70,w-32,70,'#C7DAD3',.9)
    width=min(812,w-94)
    x0=w/2-width/2
    y0=h*.215
    caption(c,'Dive log',x0,y0,14,PINE)
    web(c,'The Marianas',x0,y0+49,34,dark,480)
    caption(c,'Enigma Seamount',x0,y0+102,17,dark)
    caption(c,'3,700 m below the surface',x0,y0+133,17,dark)
    if paste<=.1:seg(c,x0,y0+175,x0,y0+199,dark,1.5,caret)
    if paste>0:
        dw=width*.515
        dh=min(dw*.979,h-130)
        x=w/2+13
        y=100+14*(1-paste)
        with opacity(c,paste,(x-1,y-1,dw+2,dh+2)):
            with region(c,x,y,dw,dh):
                c.scale(dw/563,dh/551)
                plate_card(c,563,551,1,1)
        rect(c,x,y,dw,dh,'#B6D1CA',3,paste*.88,.8)

