"""Original side elevation of the Harbor electric. Local wheel contact is at y=144."""
from blocking import *
from signature import crest
import random as ran
RAIL=144
PITCH=1024
CAR_WIDTH=1009
ROUTE='FA5936'
TINT='10283B'
MID='2F4D64'
ALLOY='92A7B3'
FROST='FFFFFF'
WARM='FFF5E3'
DUSK='E2E9EC'
DARK='102533'
INKBLUE='162334'
PAPER='FAF9F5'

def tube(c,x,y,u,v,s,tone,opacity=1):
    line(c,x,y,u,v,tone,s,opacity)

def bearing(c,x,y):
    with save(c,x,y):
        circ(c,2,2,28,'101E29')
        for r,v in [(26,'263B49'),(23,'CCCCBF'),(21,'536775'),(18,'1C2D3C'),(12,'2A4454'),(7,'11202B'),(4,'889CA7')]:
            circ(c,0,0,r,v)
        ring(c,0,0,20,28,124,'F0E7D7',1.4,.51)
        line(c,-33,-8,28,-9,'1D303D',6)
        for s in (-1,1):
            box(c,s*24-2,-15,4,18,'11212A',1)
        line(c,-21,5,21,5,'2F4757',5)
        box(c,-8,-8,16,14,'1C303D',3.4)
        circ(c,0,-.8,5,'6F7F85')
        circ(c,-1,-1.7,1.9,'9CABB0')

def chassis(c):
    box(c,-449,72,891,46,'172F41',12)
    box(c,-249,89,500,44,'1A2C38',7)
    for n in range(-2,3):
        x=n*99-47
        box(c,x,96,94,34,'3B5260',3)
        box(c,x+3,100,88,27,'65757C' if n==-1 else '465D6B',1)
        if n%2==0:
            for j in range(10):
                line(c,x+9+j*8.15,105,x+9+j*8.15,123,'182B37',3)
        else:
            box(c,x+47,101,41,23,'142B3A',2)
            line(c,x+4,105,x+32,105,'D9DAD3',2,.7)
    for a in [-352,337]:
        with save(c,a,0):
            for x in [-47,47]:bearing(c,x,118)
            box(c,-19,94,38,38,'172838',4)
            box(c,-8,102,16,28,'485E6B',3)
            for i in range(5):
                box(c,-14,103+i*5,28,3,'84959B',2)
            line(c,-26,123,27,123,'273B46',5.2)
            for x in [-28,28]:
                circ(c,x,122,4.7,'71858D');circ(c,x,122,2,'334A58')
    box(c,-436,91,861,15,'111E29',6)
    box(c,-462,82,912,16,'5E7681',5)
    line(c,-438,101,428,101,'FAF9E8',.8,.47)
    for x in (-415,-390,-312,-287,291,314,381,405):
        circ(c,x,97,1.35,'99AFB6')
def ac(c,head):
    # Low-profile ventilation and a sealed wire tray.
    for x in (-236,137 if head else 236):
        box(c,x-102,-152,204,21,grad(x,-152,x,-131,['BCC7C9','A5B6BF','647F91']),7)
        box(c,x-85,-158,170,11,'D3D7D5',6)
        for i in range(23):
            u=x-82+7.4*i
            line(c,u,-139,u+2,-149,'435D6B',2.2,.89)
        line(c,x-93,-151,x+93,-151,'FBF7EC',2,.79)
    for x in (-397,-117,21,249):
        box(c,x,-144,16,10,'7D909B',2)
        box(c,x+2,-147,7,3,'4F6576',1)
    if not head:
        # Compact diamond current collector on the middle car.
        line(c,173,-187,307,-187,'334E5A',3)
        line(c,185,-191,294,-191,'263B4A',3.9)
        path(c,[(256,-144),(336,-172),(264,-186)],'385664',3.2)
        path(c,[(225,-144),(312,-171),(226,-187)],'28434E',3.6)
        line(c,309,-172,339,-172,'576B75',4.4)
        circ(c,312,-171,4,'293F50')
        line(c,230,-164,292,-164,'8A9FA7',2)
        box(c,190,-157,129,12,'4C677A',5)
        for dx in [0,23,87,110]:box(c,190+dx,-165,13,9,'8AA8AF',2)

@cache
def hull(head=True):
    if head:
        return poly([(-486,-126),(-479,-135,-462,-136),(256,-136),
                     (318,-136,353,-119,386,-77),(485,40),
                     (512,73,500,95,475,99),(442,102),(396,102),
                     (390,90,383,83,376,83),(-454,83),
                     (-481,83,-493,73,-493,49),(-493,-108),
                     (-493,-116,-486,-126)],True)
    p=sk.Path();p.addRoundRect(R(-493,-136,986,220),26,26)
    return p
@cache
def frame_glass(head=True):
    if head:
        return poly([(-494,-104),(300,-104),(337,-104,360,-95,382,-69),(465,28),(-494,28)],True)
    p=sk.Path();p.addRect(R(-494,-104,988,132))
    return p
def body(c,head):
    shape0=hull(head)
    path(c,shape0,'8195A4',1.65,.62)
    tone=grad(0,-137,0,102,['D4DEE3','FAFCF9','FEFCF3','F7F4EE','D9E1E3','BACBD2'],
              [0,.068,.14,.67,.91,1])
    path(c,shape0,tone)
    with save(c):
        c.clipPath(shape0,doAntiAlias=True)
        for i,y in enumerate((-129,-122,72,79)):
            line(c,-503,y,503,y,'FFFFFF' if i in (0,2) else '8BA0A8',1.15,.62)
        path(c,frame_glass(head),grad(0,-104,0,28,['102733','1A394F','102331']))
        path(c,[(-496,23),(497,23),(503,63),(-500,63)],grad(0,20,0,64,['FF7C44','FF5930','E93826']))
        line(c,-496,26,496,26,'FFB580',2.5,.51)
        line(c,-496,61,496,61,'D33B1A',1.1,.55)
        line(c,-496,-112,352 if head else 496,-112,'FA5936',4.9)
        line(c,-496,-109,353 if head else 496,-109,'FAA680',.96)
        if head:
            # Wraparound windshield, enamel front and raked polished sill.
            path(c,[(269,-106),(334,-131),(395,-103),(490,37),(456,31),(403,20),
                     (353,11,330,-19,302,-65)],'132A3D')
            path(c,[(329,-123),(364,-114),(404,-79),(494,36),
                    (453,25),(423,11,406,-5,395,-23)],grad(354,-118,481,22,['345F75','86A9B2','22475A']))
            path(c,[(376,-89),(400,-73),(469,7),(438,-4)],'F9F4D7',0,.86)
            path(c,[(308,-107),(331,-114),(408,-12),(382,-22),(353,-43)],'5E899D',0,.72)
            path(c,[(235,23),(335,23),(390,22,436,44,483,55),
                    (500,62,503,79,488,85),(471,86),(385,82),(373,63),(235,63)],grad(275,28,499,78,['F65B2F','FF6B3F','EF4425']))
            path(c,[(216,63),(297,63),(372,43,415,86,491,94),(505,113),(269,114)],tone)
            path(c,[(386,44),(424,45,457,54,480,63),(489,66,489,76,480,77),
                  (448,77),(427,58,401,54,386,53)],'273E4E')
            line(c,419,54,477,68,'FBF2D9',5.9)
            line(c,452,61,477,68,'FFFFFA',6.8)
            path(c,[(284,-103),(283,-49),(300,-12,339,19,370,23)],'ACCBD3',1.52,.47)
            line(c,421,65,461,79,'E88A59',1.15,.53)
            for j in range(9):
                x=264+5.25*j
                line(c,x,74,x+2,68,'879BA2',1.36,.74)
            # Tiny service hatch.
            box(c,202,67,47,10,'B2C2C8',2,.91,.98)
            for x in [206,245]:circ(c,x,72,1,'90A5B3')
def bellows(c):
    box(c,-29,-102,58,164,'1A2D3D',8)
    for i in range(-3,4):
        box(c,i*7.8-2.9,-110,5.8,183,'314A5B',2.2)
        line(c,i*7.8-1.6,-95,i*7.8-1.6,58,'567080',1)
    box(c,-25,67,50,12,'1E3241',4)
    line(c,0,79,0,95,'304450',14)

@cache
def cabin_windows(head):
    if head:
        return [(-467,68),(-227,98),(-117,98),(-7,98),(249,49)]
    return [(-467,68),(-230,105),(-114,105),(2,105),(118,105),(399,68)]

@cache
def aperture(head):
    q=sk.Path()
    for x,w in cabin_windows(head):q.addRoundRect(R(x,-88,w,94),10.7,10.7)
    return q
def window_trim(c,head):
    for x,w in cabin_windows(head):
        box(c,x-4,-92,w+8,102,'0F2232',14)
        box(c,x-3.1,-91.1,w+6.2,100.2,'426479',13,.97,1.22)
        box(c,x-1,-89,w+2,96,grad(0,-89,0,7,['40637B','173B4F','0D263B']),11)
        line(c,x+11,-86,x+w-12,-86,'9FBBCB',1.5,.54)
def doors(c,x):
    with save(c,x):
        box(c,-69,-117,138,196,'334B5B',8)
        box(c,-66,-114,132,191,'8C9CA5',5)
        for i in [-1,1]:
            x0=i*32.5-31.2
            box(c,x0,-113,62.4,188.4,grad(0,-116,0,74,['E5EEEC','F9F8EE','D1DBDD','ADBFC9']),5.44)
            box(c,x0+6,-91,50.4,102,'122F44',10.7)
            box(c,x0+8,-89,46.4,98,'869BA7',8,.76,1.4)
            box(c,x0+9.4,-87,43.6,94,grad(0,-89,0,7,['668599','1F445B','143347']),7)
            path(c,[(x0+9.8,-84),(x0+11,-87,x0+21.4,-87),(x0+48,-87),(x0+53,-82),
               (x0+53,-49),(x0+9.8,-5)],'BCD9E4',0,.21)
            line(c,x0+17,-84,x0+45,-84,'DDEDEE',2,.54)
            box(c,x0+22,23,19,7.4,'819099',1.6)
            line(c,x0+25,25,x0+38,25,'DFE4E1',1.12)
            line(c,x0+23,-103,x0+41,-103,'ED5B38',2.9)
            box(c,x0+26,48,12.2,10.2,'92A8B4',2)
            for j in range(3):line(c,x0+29,51+j*2,x0+35,51+j*2,'B4C3C7',.76)
        line(c,0,-111,0,76,'1A3546',2.44)
        box(c,-66,73.6,132,7.36,'263C4A',1.45)
        for j in range(18):line(c,j*6.92-61,76,j*6.92-61,80,'546E7D',2)
        line(c,-64,73.3,64,73.3,'E59D4B',1.84)
        box(c,-26,-123,52,5,'506471',2.11)
        line(c,-21,-120.5,21,-120.5,'FBD17F',2.11)

def applied_marks(c,tip,title,show=True):
    with save(c):
        x=-68*tip
        if show:
            crest(c,x,43,32,ink='FFFEF0',sun='FFFEF0',sea='FFFEF0')
        line(c,x+27,43,x+97,43,'FFE5D3',1.18,.79)
        line(c,x-27,43,x-97,43,'FFE5D3',1.18,.79)
    with save(c,x,0):
        box(c,-85,-102,170,34,'113040',6)
        box(c,-81,-100,162,30,'0D2432',4)
        # Destination glass includes the dot matrix. It stays embedded in the moving body.
        box(c,-71,-97,24,24,'F3653C',5)
        txt(c,'2',-59,-85,16.8,'FFFEF4',610,align=.5)
        txt(c,title,13,-86,18,'FFCE83',515,align=.5,k=.054)
        for i in range(63):
            line(c,-74+i*2.35,-97,-74+i*2.35,-74,'0B2735',.44,.38)
def undercoat(c,tip):
    head=bool(tip)
    with save(c):
        if tip<0:c.scale(-1,1)
        chassis(c)
        ac(c,head)
        body(c,head)
        window_trim(c,head)
def overcoat(c,tip,title,show):
    head=bool(tip)
    with save(c):
        if tip<0:c.scale(-1,1)
        doors(c,-318)
        doors(c,160 if head else 318)
        if head:
            for j in range(4):line(c,232,-72+j*4,239,-72+j*4,'7293A3',1.15)
    applied_marks(c,tip,title,show)
@lru_cache(maxsize=24)
def decal(tip,title=None,show=True):
    rec=sk.PictureRecorder()
    c=rec.beginRecording(sk.Rect.MakeXYWH(-539,-208,1078,380))
    if title is None:undercoat(c,tip)
    else:overcoat(c,tip,title,show)
    return rec.finishRecordingAsPicture()
@lru_cache(maxsize=24)
def transfer(tip,title=None,show=True,density=1.5):
    w=round(1078*density);h=round(380*density)
    s=sk.Surface(w,h)
    c=s.getCanvas();c.clear(0);c.scale(w/1078,h/380);c.translate(539,208)
    c.drawPicture(decal(tip,title,show))
    return s.makeImageSnapshot()
def draw_transfer(c,tip,k,title=None,show=True):
    if abs(k)>1.65:
        c.drawPicture(decal(tip,title,show))
        return
    density=1.5 if k>.76 else (.75 if k>.31 else .37)
    im=transfer(tip,title,show,density)
    c.drawImageRect(im,R(-539,-208,1078,380),sk.SamplingOptions(sk.FilterMode.kLinear))
@cache
def reflected_quay(dawn):
    rng=ran.Random(515)
    s=sk.Surface(3200,240);c=s.getCanvas();c.scale(2,2)
    box(c,0,0,1600,120,grad(0,0,0,120,(['39749C','A0CDD0','F7B98F','F88B64'] if dawn else ['25506C','699BB5','94BAC4','E8B28D']),[0,.31,.64,1]))
    for j in range(2):
        x=-17
        while x<1600:
            w=rng.uniform(12,65)
            y=rng.uniform(34,66) if j==0 else rng.uniform(51,85)
            shade=rng.choice(['35536D','456B7C','264C64'] if j==0 else ['1D4054','183D58','274C60'])
            box(c,x,y,w,124-y,shade,a=.76)
            if rng.random()<.54:box(c,x+w*.20,y-5,w*.47,5.6,shade,a=.77)
            if rng.random()<.48:
                for i in range(3,round(w-5),8):
                    for z in range(5,round(88-y),8):
                        box(c,x+i,y+z,2.4,3.8,'FFD79E' if rng.random()<.27 else 'ABCED0',a=rng.uniform(.25,.68))
            x+=w+rng.uniform(0,5)
    box(c,0,91,1600,29,grad(0,91,0,120,['12334C','12384F']))
    for i in range(375):
        x=rng.uniform(0,1599);y=rng.uniform(91,105)
        line(c,x,y,x+rng.uniform(.5,11),y,'93BAAF',.59,.48)
    return s.makeImageSnapshot()
def reflection(c,tip,t,position,dawn=True):
    # Some of the last shot is already present in the first windows.
    with save(c):
        if tip<0:c.scale(-1,1)
        c.clipPath(aperture(bool(tip)),doAntiAlias=True)
        if tip<0:c.scale(-1,1)
        with layer(c,.61,R(-530,-115,1060,156)):
            bg=reflected_quay(dawn)
            x=-((position*.69+t*275+301)%1600)
            for j in (-1,0,1):
                u=x+1600*j
                if u>513 or u+1600<-513:continue
                c.drawImageRect(bg,R(u,-96,1600,120),sk.SamplingOptions(sk.FilterMode.kLinear))
        box(c,-492,-91,984,112,grad(0,-86,0,13,[('123853',.14),('193954',.17),('102B45',.68)]))
        for i in range(-2,3):
            a=-(position*.91+380*t)%461+i*461
            if a<-665 or a>701:continue
            path(c,[(a,-91),(a+126,-91),(a+52,9),(a-72,9)],'D4EBEF',0,.136)
            path(c,[(a+148,-91),(a+169,-91),(a+97,9),(a+77,9)],'DEF2EE',0,.066)
        line(c,-488,-17,484,-17,'ADDDE0',1.22,.19)
def car(c,tip,title,t,p0,scale_,show=True,dawn=True):
    draw_transfer(c,tip,scale_)
    reflection(c,tip,t,p0,dawn)
    draw_transfer(c,tip,scale_,title,show)
def train(c,nose,y,k,time,destination='Pier 8',dawn=True,marks=True):
    """The x-coordinate of the nose is the leading bright point of the front unit."""
    if k<=0:return
    q=k
    with save(c,nose-501*k,y,k):
        for i in (0,1):
            with save(c,-(i+.5)*PITCH):bellows(c)
        for i,tip in enumerate([1,0,-1]):
            u,v=screen(c,-i*PITCH,0)
            u1,v1=screen(c,-i*PITCH+540,0);rx=abs(u1-u)
            if u+rx+20<0 or u-rx-20>max(1920,c.getDeviceClipBounds().right()):continue
            with save(c,-i*PITCH):
                car(c,tip,destination,time,nose/k-501-i*PITCH,k,show=marks or tip!=-1,dawn=dawn)

def rail(c,y,k=1,shade=True):
    if shade:box(c,-720,y+2,3580,k*11,'17283C',a=.21,b=5*k)
    box(c,-720,y,3580,k*7,grad(0,y,0,y+7*k,['91A3AC','324E5F','51697A']))
    line(c,-661,y+k*7,2790,y+k*7,'253B46',1.48*k)
def sample(c):
    c.clear(col(PAPER))
    rail(c,612+RAIL*1.22,1.22)
    train(c,1630,612,1.22,.17)
if __name__=='__main__':still(sample,'express')

