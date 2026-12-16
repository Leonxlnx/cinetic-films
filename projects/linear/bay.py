"""Bay Line. Original, fictional vector geography, track geometry and animated service.
Place names, route and reported bug are original demo content, not a real transit claim.
"""
from inkline import *
import random
from itertools import pairwise
from functools import lru_cache

LAND='24313F'
CHANNEL='112E46'
ACTIVE='FF734F'
TEXT='F1F6FE'
HARBOR=(0,35)
WEST=(-183,-48)
EAST=(183,-48)
STOPS=['West End','Harbor','Pier 8']
@cache
def coast():
    return poly([(-590,-370),(590,-370),(590,215),(345,118),(302,98),(254,74),(236,59),(226,45),
        (212,40),(204,35),(188,23),(178,20),(166,13),(160,4),(150,-1),(147,-4),(144,-4),
        (122,10),(119,14),(113,33),(106,40),(90,45),(83,58),(71,61),(58,67),(28,72),(18,72),
        (15,70),(-18,70),(-25,68),(-47,68),(-55,67),(-90,52),(-99,51),(-109,39),
        (-115,22),(-121,18),(-139,9),(-149,9),(-165,13),(-173,18),(-179,29),
        (-199,37),(-210,48),(-231,47),(-237,45),(-247,57),(-275,47),(-288,31),(-301,22),
        (-310,21),(-319,28),(-322,50),(-308,62),(-280,88),(-260,107),(-242,123),(-244,133),(-311,183),(-590,189)],True)

@cache
def south():
    return poly([(-600,240),(-345,199),(-281,170),(-239,148),(-221,148),(-198,164),(-172,161),
        (-159,152),(-143,156),(-126,150),(-117,153),(-111,159),(-103,168),(-91,176),(-74,179),(-51,193),
        (30,195),(62,193),(72,187),(79,171),(92,159),(114,150),(127,142),(138,128),(144,124),
        (157,128),(179,148),(190,150),(204,142),(216,133),(234,132),(248,142),(282,150),(315,144),
        (365,160),(565,231),(600,390),(-600,390)],True)

def blocks(c,rd,x,y,angle,nx,ny,gx,gy):
    """District-specific city blocks. Thick cross streets and short narrow alleys.
    Build into the map background once so the asphalt texture tracks the camera."""
    with save(c,x,y,angle=angle):
        for j in range(ny):
            for i in range(nx):
                lw=rd.uniform(.9,1.45)+(1.1 if i%5==1 else 0);lh=rd.uniform(.9,1.5)+(.9 if j%4==0 else 0)
                ox=gx*i+lw/2;oy=gy*j+lh/2
                gw=gx-lw;gh=gy-lh
                park=rd.random()<.028
                if park:
                    box(c,ox,oy,gw,gh,rd.choice(['234440','24423E','253D40']),.9)
                    path(c,[(ox+1,oy+1),(ox+gw*.6,oy+gh*.65),(ox+gw-1,oy+gh-1)],'42605E',.33,.55)
                    continue
                box(c,ox,oy,gw,gh,rd.choice(['273443','293746','293847','2B3847','263543']),.86)
                if i%5==1:line(c,ox-lw+.3,oy-lh/2,ox-lw+.3,oy+gh+lh/2,'66768C',.46,.35)
                if j%4==0:line(c,ox-lw/2,oy-lh+.2,ox+gw+lw/2,oy-lh+.2,'63758C',.5,.4)
                parcelcount=rd.choice([2,3,3,4])
                if gw<12:parcelcount=rd.choice([1,2])
                height=rd.uniform(.28,.65)
                for k in range(parcelcount):
                    bw=(gw-1.6)/parcelcount
                    if rd.random()<.10:continue
                    tw=bw-rd.uniform(.6,1.2)
                    oy1=oy+rd.uniform(.55,1.1)
                    x1=ox+k*bw+.68
                    color=rd.choice(['32404E','30404F','303F51','2D3C4C','314355'])
                    if rd.random()<.45 or gh<8:
                        box(c,x1,oy1,tw,gh-2,color,.4,.79)
                    else:
                        box(c,x1,oy1,tw,gh*height-1.4,color,.33,.79)
                        box(c,x1,oy+gh*height+.35,tw,gh*(1-height)-1.4,color,.33,.75)
def roadway(c,pts,w,bridge=False):
    p=poly(pts)
    path(c,p,'162231',w+1.1,.9)
    path(c,p,'47596B' if bridge else '3B4D60',w)
    if w>=2.6:path(c,p,'2A3A49',.58,.85)
def quay(c,x,y,width,length,rot):
    with save(c,x,y,angle=rot):
        box(c,-width/2-.7,-2,width+1.4,length+3,'0C2235',1)
        box(c,-width/2,-2,width,length+2,'374657',.6)
        line(c,-width/2+.1,length-.15,width/2-.1,length-.15,'7A8DA5',.44,.8)
        box(c,-width/2+1.2,1.3,width-2.4,length-3,'293949',.5)
        for yy in range(3,int(length)-1,4):
            line(c,-width/2+1.6,yy,width/2-1.7,yy,'566679',.44,.6)

def base(c):
    rd=random.Random(27)
    box(c,-600,-375,1200,750,grad(-260,35,330,180,['10253A','143850','0E2A40']))
    for coastline in (coast(),south()):
        for i in range(1,9):
            path(c,coastline,'103048',i*6,.025)
            path(c,coastline,'558DAA',.35+i*5,.018)
        path(c,coastline,'307193',6,.22)
        path(c,coastline,'6A8DA2',1.14,.62)
        path(c,coastline,LAND)
    for i in range(650):
        x=rd.uniform(-420,420);y=rd.uniform(0,219)
        line(c,x,y,x+rd.uniform(.75,6),y-.20,'6CB5D3',.31,rd.uniform(.055,.175))
    for x,y,w,h,ang in [(-14,68,7,23,0),(-30,65,9,16,0),(-43,65,8,17,0),(12,68,11,26,0),(32,65,9,19,-7),
      (46,65,7,14,-7),(-62,58,8,13,22),(-77,52,10,16,22),(-93,45,8,12,22),(73,54,10,24,-19),
      (-149,7,10,29,-5),(-173,16,8,24,-20),(-185,25,7,14,-26),(-199,34,8,20,-28),
      (154,-4,9,18,30),(164,10,7,20,30),(177,17,7,24,30),(191,25,8,20,30),(205,33,8,23,30),(217,38,7,18,30),
      (227,47,10,29,30),(232,58,6,26,30),(249,70,6,20,30),(-224,151,9,19,174),(-210,157,8,20,163),(161,136,9,18,214),(174,144,6,20,212)]:
        quay(c,x,y,w,h,ang)
    for coastpath in (coast(),south()):
        with save(c):
            c.clipPath(coastpath,doAntiAlias=True)
            box(c,-600,-380,1200,770,'414F60')
            path(c,coastpath,'314656',5)
            if coastpath is coast():
                blocks(c,rd,-510,-328,0,43,32,23,14)
                # West and east shore wards turn with the shoreline.
                district=poly([(-590,-243),(-260,-243),(-118,-96),(-118,102),(-590,210)],True)
                with save(c):
                    c.clipPath(district,doAntiAlias=True);blocks(c,rd,-545,-155,-22,27,42,19.5,13)
                district=poly([(112,-244),(557,-243),(555,201),(284,166),(112,24)],True)
                with save(c):
                    c.clipPath(district,doAntiAlias=True);blocks(c,rd,124,-306,31,34,40,22,12)
                for park in [[(-49,31),(-4,31),(-4,54),(-48,54)],[(113,-140),(143,-122),(151,-105),(131,-77),(113,-86)],
                             [(-287,-19),(-248,-35),(-237,-9),(-276,7)],[(28,-144),(81,-144),(81,-112),(28,-112)]]:
                    path(c,park,'254942')
                    path(c,park,'42625B',.9)
                    pts=park
                    line(c,*pts[0],*pts[2],'43665E',.7)
                roadway(c,[(-485,-128),(-325,-115),(-282,-111,-248,-86),(-191,-45),(-170,-30,-133,-30),(-73,-30),(-60,-30,-45,-42),(17,-100),(33,-113,57,-113),(86,-113),(120,-113,161,-149),(226,-201),(327,-241)],3.3)
                roadway(c,[(-500,90),(-350,17),(-283,-11),(-245,-23,-240,-31),(-191,-138),(-178,-162,-144,-162),(125,-162),(147,-162,176,-134),(263,-53),(278,-39,300,-30),(490,47)],2.5)
                roadway(c,[(52,120),(52,-60),(52,-73,48,-81),(-7,-211)],1.9)
                roadway(c,[(-7,-201),(-7,110)],1.85)
                roadway(c,[(-144,-145),(-115,-112),(-115,31),(-105,52,-80,52),(14,52),(86,48),(117,34,117,6),(117,-197)],2.7)
                roadway(c,[(175,-131),(281,-69),(360,-34,372,-74),(375,-162)],2.15)
                roadway(c,[(-328,10),(-307,-9),(-273,3,-260,14),(-220,29),(-207,30,-195,19),(-185,6),(-179,2,-161,0),(-144,0),(-117,3,-100,22),(-82,41),(-62,59,-24,59),(51,59),(98,52,101,17),(120,-5),(142,-25,179,0),(311,80)],2.2)
            else:
                blocks(c,rd,-560,178,-15,56,35,22,12.5)
                roadway(c,[(-227,229),(-125,183),(-99,173,-85,192),(-44,215),(90,199),(153,167),(195,165),(375,185)],3)
            path(c,coastpath,'596C7E',2.1,.65)
            path(c,coastpath,'2F4154',.9,.7)
    roadway(c,[(307,9),(286,42),(185,176),(163,201,133,204)],4.2,True)
    roadway(c,[(-235,-15),(-238,30),(-212,115),(-204,180),(-205,207)],3.1,True)
    path(c,[(-418,88),(-350,31),(-268,-62),(-184,-128),(-157,-149,-134,-149),(-30,-149),(96,-149),(130,-149,150,-137),(280,-59),(418,40)],'627F98',1.55,.88)
    path(c,[(-297,119),(-278,105),(-254,89,-227,94),(-18,153),(18,165,66,136),(89,121),(163,75,246,106),(323,135)],'97BED3',.68,.64,d=(3.,2.8))
    path(c,[(11,97),(9,153,-15,164),(-79,221)],'98BAD4',.66,.58,d=(2.7,2.4))
    # Fine detail softens away from the rail corridor.
    box(c,-600,-370,1200,740,radial(-19,15,438,[('101626',.16),('101323',.34),('090D1B',.74)]))
@lru_cache(maxsize=1)
def geography():
    # Up to three physical pixels per CSS unit. Interactive transit overlays stay vector.
    w,h,z=970,540,4.0
    s=sk.Surface(int(w*z),int(h*z));c=s.getCanvas();c.scale(z,z);c.translate(w/2,h/2)
    base(c)
    return s.makeImageSnapshot()
def waterline(c,t):
    # A ferry and wake give the harbor its own clock.
    x=122-1.6*t;y=111+sin(x*.018)*-12
    with save(c,x,y,angle=-9):
        for sign in (-1,1):
            path(c,[(2,0),(8,sign*1.1,23,5*sign)],grad(2,0,23,0,[('AEECF7',.38),('AEECF7',0)]),.89)
        path(c,[(-5,0),(-3,-1.7),(4,-1.7),(4,1.7),(-3,1.7)],'A5BBCA')
        box(c,-2.5,-1,5,2,'608095',.5)
    x=-173+2.35*t;y=92+(x+187)*.31
    with save(c,x,y,angle=18):
        for sign in (-1,1):
            line(c,-29,sign*6,1,0,grad(1,0,-29,0,[('AEECF7',.47),('AEECF7',0)]),.75)
        path(c,[(6,0),(3,-1.8),(-4,-1.8),(-4,1.8),(3,1.8)],'849DAF')
        box(c,-2.7,-1,5,2,'43657E',.5)
def track(p):
    # The direct express and the local alignment share identical ends.
    y=-48+83*p
    return poly([(-441,53),(-337,53),(-311,53,-296,38),(-221,-37),(-210,-48,-192,-48),(-169,-48),
        (-151,-48,-141,-48+10*p),(-78,y-10*p),(-68,y,-47,y),(47,y),(68,y,78,y-10*p),(141,-48+10*p),(151,-48,169,-48),(196,-48),(212,-48,223,-59),(297,-133),(316,-152,344,-152),(447,-152)])
def measures(p):
    q=track(p);ms=sk.PathMeasure(q,False,4.)
    return q,ms,float(ms.getLength())/2
@cache
def pts(p):
    # Center distance computed on geometry, independently of eastern/western tails.
    q,ms,_=measures(p)
    lo,hi=0.,float(ms.getLength())
    for i in range(21):
        mid=(lo+hi)*.5
        if ms.getPosTan(mid)[0].x()<0:lo=mid
        else:hi=mid
    return (lo+hi)*.5
def wagon(c,tip=0,compact=0,project=False):
    sky=grad(0,-7,0,7,['233B50','19334E','0D2539'])
    with save(c):
        c.scale(1,1.-.39*compact)
        if tip<0:c.scale(-1,1)
        if tip:
            p=poly([(-8.6,-6.4),(4.68,-6.4),(8.4,-6.4,11.38,-3.55,11.38,0),
                    (11.38,3.55,8.4,6.4,4.68,6.4),(-8.6,6.4),(-10.52,6.4,-10.52,4.41),(-10.52,-4.41),(-10.52,-6.4,-8.6,-6.4)],True)
        else:
            p=sk.Path();p.addRoundRect(R(-10.49,-6.4,20.98,12.8),2.1,2.1)
        if not project:
            with save(c,0,1.62):path(c,p,'112237',1.62,.68,1.4)
        path(c,p,'482D2B',1.26,.98)
        path(c,p,grad(0,-6.4,0,6.4,['E9F1F4','FFFEF8','FEF9F3','B5CDD7'],[0,.21,.69,1]))
        for s in [-1,1]:
            a=5.07*s
            line(c,-9.22,a,4.05 if tip else 9.16,a,'FF572F',1.12)
            line(c,-8.41,3.98*s,3.74 if tip else 9.1,3.98*s,'B5C9CF',.36)
            line(c,-7.11,4.89*s,-5.24,4.89*s,'F2F9FB',1.18)
        if tip:
            path(c,[(5.14,-4.08),(9.72,-3.46,9.72,0),(9.72,3.46,5.14,4.08),(6.1,0)],sky)
            line(c,7.9,-1.96,8.85,-.71,'EEF9FD',.46,.74)
            for s in [-1,1]:
                line(c,8.38,3.76*s,9.28,3.02*s,'FFFFED' if tip>0 else 'EF3F22',1.08)
                if tip>0 and not project:glow(c,10.6,2.68*s,5.6,'FFF7BB',.56)
        for x in ((-5.3,.46) if tip else (-5.53,5.53)):
            box(c,x-2.22,-2.71,4.44,5.42,'99ADBA',.9)
            box(c,x-1.98,-2.51,3.96,4.48,'C8D6DB',.77)
            for j in [-1,0,1]:line(c,x+j,-1.75,x+j,1.28,'7F93A0',.41)
        if not tip:box(c,-1.81,-2.22,3.62,4.21,'B3C5CE',.73)
def metro(c,ms,distance,scale=1,compact=0):
    for i in (-1,0,1):
        a=ms.getPosTan(distance+(i-.5)*23.65*scale)[0]
        b=ms.getPosTan(distance+(i+.5)*23.65*scale)[0]
        with save(c,(a.x()+b.x())*.5,(a.y()+b.y())*.5,scale,math.degrees(math.atan2(b.y()-a.y(),b.x()-a.x()))):
            if i!=1:box(c,8.02,-4.13+1.9*compact,7.93,8.26-3.8*compact,'263449',.61)
            wagon(c,i,compact)
def station(c,x,y,lit=1,r=8,emphasis=0):
    if emphasis>0:
        glow(c,x,y,60,ACTIVE,.25*emphasis)
        circ(c,x,y,26,ACTIVE,.18*emphasis)
        circ(c,x,y,18,ACTIVE,.23*emphasis)
    circ(c,x,y+1,r+.8,'0A111C',.66)
    circ(c,x,y,r,blend('526278','101821',lit))
    circ(c,x,y,r-2.4,blend('8B98AA',TEXT,lit))
def label(c,name,x,y,size,color=TEXT,a=1,w=550,align=.5):
    txt(c,name,x,y,size,'132133',w,a*.91,align,k=-.014,outline=size*.205)
    txt(c,name,x,y,size,color,w,a,align,k=-.014)
def routebadge(c,x,y,number,clr,a=1):
    box(c,x-10,y-10,20,20,'08111F',7,a*.77,b=3)
    box(c,x-10,y-10,20,20,clr,6.6,a)
    txt(c,str(number),x,y-.45,12.9,'0F1924',660,a,.5)
@lru_cache(maxsize=8)
def basemap(repaired,art,name,spot,rail):
    # Identical track layers before and after the edit. The ship wakes, trains,
    # overlay and moving alignment are always drawn on top, at the exact time.
    s=sk.Surface(2910,1620);b=s.getCanvas();b.scale(3,3);b.translate(485,270)
    mapview(b,0,repaired,ui=0,show_train=False,art=art,name=name,spot=spot,rail=rail,base=True)
    return s.makeImageSnapshot()
def northern_line(c):
    p=[(-358,-213),(-266,-121),(-249,-104,-232,-104),(-124,-104),(-105,-104,-96,-113),(-4,-205),(6,-215,24,-215),(349,-215)]
    path(c,p,'111A29',7.0,.79);path(c,p,'8595BC',3.7,.76)
def mapview(c,t,repaired=1,distance=0,arrival=0,halo=0,ui=1,show_train=True,route_show=1,compact=0,art=1,name=1,spot=1,rail=True,base=False):
    """The central time is the position of Harbor. Distance is in local path units."""
    if not base and ui==0 and route_show==1 and repaired in (0,1) and art in (0,1) and name in (0,1) and spot in (0,1) and arrival==0 and halo in (0,1):
        backdrop=basemap(repaired,art,name,spot,rail)
        c.drawImageRect(backdrop,R(-485,-270,970,540),sk.SamplingOptions(sk.FilterMode.kLinear))
        waterline(c,t)
        if show_train:
            _,ms,_=measures(repaired)
            metro(c,ms,pts(repaired)+distance,1.,compact)
        return
    bg=geography()
    c.drawImageRect(bg,R(-485,-270,970,540),sk.SamplingOptions(sk.FilterMode.kLinear))
    if not base:waterline(c,t)
    for text,x,y,s in [('UPTOWN',-217,-153,10),('MARKET',-16,-86,8.85),('NORTH PARK',196,-135,9),('SOUTH BANK',-132,214,10)]:
        txt(c,text,x,y,s,'B4C4D8',520,.38,.5,k=.12)
    northern_line(c)
    track3=[(-392,-93),(-262,-93),(-245,-93,-234,-76),(-219,-56),(-210,-46,-191,-46),(-183,-46),(-153,-46,-153,-15),(-153,9),(-153,22,-170,39),(-369,238)]
    track4=[(34,-246),(34,-150),(34,-128,54,-109),(101,-62),(115,-48,132,-48),(203,-48),(218,-48,235,-31),(258,-8),(275,9,275,32),(275,169)]
    for q,clr in [(track3,'59D9C0'),(track4,'8EA8FF')]:
        path(c,q,'111A29',7.0,.79);path(c,q,clr,3.7,.76)
    for x,y,r in [(-302,-157,5),(-80,-129,5),(-229,-104,5),(-183,-48,7),(-153,5,5),(-219,88,5),(34,-153,5),(65,-98,5),(275,29,5),(275,109,5)]:
        station(c,x,y,1,r)
    routebadge(c,-291,-93,4,'5ABCA9')
    routebadge(c,275,72,5,'92A8EC')
    for s,x,y in [('Rose Hill',-49,-132),('Basin',-174,4),('Elm St',57,-79),('Marina',245,32),('Forum',-211,-122)]:
        label(c,s,x,y,10,'BDCEDF',.83*(art if s in ('Forum','Rose Hill') else 1.),490)
    label(c,'Graywater Bay',-11,130,11.5,'ABCAD9',.48,465)
    q,ms,_=measures(repaired)
    center=pts(repaired)
    if route_show<1:
        reveal=sk.Path()
        ms.getSegment(0,lerp(center-338,center+362,route_show),reveal,True)
        q=reveal
    if rail:
        path(c,q,'0B1018',13,.9)
        path(c,q,'651E18',10)
        path(c,q,'FF7046',8.4)
        path(c,q,'FFA380',3.1,.34)
    for x,y in (WEST,EAST,(-311,52),(284,-120)):
        station(c,x,y,1,9)
    routebadge(c,-256,-2,2,ACTIVE)
    routebadge(c,250,-86,2,ACTIVE)
    if halo>0:
        for i in (0,.30):
            u=sat((halo-i)*1.6)
            circ(c,0,35,14+out(u,0,1,1.7)*58,ACTIVE,(1-u)**1.5*sm(u,0,.09),2.5*(1-u)+.2)
    if spot:station(c,0,35,repaired,8.3+1.7*repaired,arrival)
    label(c,STOPS[0],-183,-72,17.2)
    label(c,STOPS[2],184,-72,17.2)
    if name:label(c,STOPS[1],0,62,18.75,blend('B3C1D2',TEXT,repaired),name,w=590)
    if show_train:
        metro(c,ms,center+distance,1.,compact)
    if ui>0:
        with save(c,0,-187):
            box(c,-110,-19,220,38,'0B1321',16,.83*ui,b=4)
            box(c,-110,-19,220,38,'16202E',16,.97*ui)
            box(c,-110,-19,220,38,'A4B5CB',16,.23*ui,.7)
            routebadge(c,-90,0,2,ACTIVE,ui)
            txt(c,'West End',-68,-.3,13.2,TEXT,510,ui)
            line(c,7,0,25,0,GREY,1.3,ui)
            path(c,[(20,-5),(25,0),(20,5)],GREY,1.4,ui)
            txt(c,'Pier 8',46,-.3,13.2,TEXT,510,ui)

if __name__=='__main__':
    guard.budget(P,10)
    fixed='--before' not in sys.argv
    def shot(c):
        with save(c):
            lens(c,0,0,2.88,960,545)
            mapview(c,2,int(fixed),0,1 if fixed else 0,.26 if fixed else 0,0)
        finish(c,.16,.012)
    still(shot,'map' if fixed else 'before')

