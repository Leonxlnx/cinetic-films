"""A children's picture book built from interleaved layers of folded paper."""
from taro import run
from kite import *

SKY=0x9BD7E7
CLOUD=0xFFFDF1
CEDAR=0x1D5046
GREEN=0x529959
LIME=0xADCA68
PINE=0x14413E
BUD=0xF9D650

def cloud(c,kind):
    d=[
     'M 7 125 Q 6 79 49 81 Q 74 34 134 57 C 128 8 241 -15 260 65 C 309 25 337 94 360 95 Q 407 97 400 124 C 271 119 141 131 7 125Z',
     'M 10 119 Q 22 60 90 81 C 112 26 181 35 196 82 Q 227 57 253 87 Q 300 67 310 96 Q 384 93 397 121 Q 198 127 10 119Z',
     'M 8 120 Q 35 101 99 104 C 111 51 185 21 242 68 Q 276 33 314 89 Q 370 79 394 117 Q 177 126 8 120Z'][kind]
    daub(c,d,CLOUD,.82)
    # A narrow return fold, light falling across it.
    c.save();c.clipPath(trace(d))
    daub(c,'M -1 112 L 413 120 L 414 130 L -2 142Z',0xF0EEE0,.5)
    c.restore()
    if kind==0:nib(c,'M 183 32 Q 198 14 216 27 M 221 28 L 226 32',2.4,0xF0EEE0)
def swifts(s,t,x,y,z,size=1,angle=0):
    for j in range(3):
        q=6.7*t-.85*j
        with s.group(x-83*j*size,y+size*(15*sin(q*.4)+[0,46,-7][j]),z-22*j,size*(1-.18*j),rz=angle-4*sin(q)):
            for k in [-1,1]:
                with s.group(0,0,0,rx=k*(41+26*sin(q)),rz=k*(9*cos(q)-21),s=(k,1,1)):
                    def wing(c):
                        daub(c,'M 4 25 Q 14 1 43 7 Q 14 10 6 30Z',INK)
                    s.card(s.plate('swift',48,36,wing,scale=3.),-4,-28,0,anchor=(0,0))
def cloudbank(s,t,gust,entry=1):
    for j,(x,y,z,sz,kind) in enumerate([
        (-1168,-326,-320,1.14,2),(-632,-237,-344,1.003,0),(-57,-420,-352,.66,1),
        (348,-498,-284,.96,2),(517,19,-327,.91,1),(1896,24,-290,.59,0),
        (2202,-266,-336,.97,2),(2045,51,-326,.52,2)]):
        p=s.plate('cloud'+str(kind),411,138,lambda c:cloud(c,kind),scale=1.5)
        speed=.235 if j==3 else .15+.1*(j%3)
        with s.group(x-gust*speed,y+36*(1-entry),z,sz,ry=3*sin(t*.4+j),rz=-1.3+1.6*sin(j)):
            s.card(p)
    swifts(s,t,-307+65*sin(t*1.23)-gust*.075,-327+sin(t*.72)*21,-173,1.14,-4)
    swifts(s,t,1296-gust*.13,-125+sin(t+.5)*23,-205,.82,2)

# Continuous printed silhouettes. One long strip per distance plane, with the
# roots of the trees and flowers tied to the same analytic profiles.
BANK=[(-2.,-276.,.24),(94.,-166.,.47),(186.,26.,.83),(285.,183.,1.15)]
def edge(i,x):
    return [113.+44*cos((x-120)*.0039)+14*sin(x*.008),
            128.+61*cos((x+120)*.0033)+9*sin(x*.011),
            106.+27*cos((x-206)*.0033)-13*sin(x*.008),
            113.+31*cos((x+133)*.0032)+11*sin(x*.009)][i]
def hill(c,i,length):
    col=[0xD4DB8A,0xA6CC74,0x6EAB68,0x296956][i]
    p=sk.Path().moveTo(-8.,edge(i,-1948.))
    for k in range(0,length+17,21):p.lineTo(k,edge(i,k-1940.))
    p.lineTo(length+10,740.).lineTo(-10.,740.).close()
    daub(c,p,col,.84)
    rng=np.random.default_rng(i+22)
    c.save();c.clipPath(p)
    if i==0:
        q=sk.Path().moveTo(-4.,257.)
        for k in range(0,length+13,21):
            x=k-1940.
            q.lineTo(k,117.+63*sin((x+830.)*.0022)-33*cos((x+232.)*.003))
        q.lineTo(length+10,740.).lineTo(-10.,740.).close()
        daub(c,q,0xBFCE78,.65)
        for k in range(length//720):
            x=739*k+145.
            for j in range(7):
                path(c,[(x+j*48,92.),(x-94+j*47,245.,x-81+j*58,310.)],3.7,0xE2DF96)
    for k in range(length//[9,15,22,20][i]):
        x=rng.uniform(-4,length+4)
        y=edge(i,x-1940.)+rng.uniform(10.,291.)
        if i<2:line(c,x,y,x+12,y-3,3,col if k%4==0 else 0xFBFAEA,.36)
        else:
            for j in range(2+(k%2)):
                tuft(c,x+j*5,y,rng.uniform(2,5),rng.uniform(6,17),-22+18*j,0x478762 if i==2 else CEDAR)
    c.restore()
def crown(c,i):
    d=['M 117 8 C 221 51 281 243 124 255 C -42 244 21 74 117 8Z',
       'M 113 12 L 224 237 Q 161 263 14 236Z',
       'M 119 13 C 230 13 268 225 119 250 C -31 225 12 30 119 13Z'][i]
    col=[0x257354,0x22624D,0x498849][i]
    daub(c,d,col,1.1)
    c.save();c.clipPath(trace(d))
    daub(c,'M 119 0 L 119 284 L 263 285 L 269 0Z',[0x306748,0x194B44,0x377548][i],.23)
    for k in range(4):
        for sign in [-1,1]:
            x=119;y=206-k*34
            line(c,x,y,x+sign*(50-k*7),y-44,3.,0xB4C659,.51)
    for k in range(4):
        oval(c,64+k*9,84-k*10,3.,8.,0xD7DB85,-18)
    c.restore()
def tree(s,x,y,z,h,kind=0,tilt=0,entry=1):
    p=s.plate('tree'+str(kind),240,263,lambda c:crown(c,kind),scale=1.3)
    with s.group(x,y,z,h/360.,rx=-80*(1-entry),rz=tilt):
        s.card(None,0,-134,0,18,270,color=0x4B4234)
        s.card(None,5,-134,1,6,270,color=0x3E362B)
        grid=grid_uv(2,1)
        q=np.ascontiguousarray(np.dstack(((grid[:,:,0]-.5)*240,grid[:,:,1]*263-360,7.+(1-np.abs(grid[:,:,0]*2-1))*29)))
        s.mesh(q,p)
def folded_leaf(s,t,x,y,z,sz,kind,ang,opening):
    with s.group(x,y,z,sz,rx=(1.-opening)*-63.,ry=13*sin(t),rz=ang+sin(t*3)*3.2):
        def draw(c):
            d=['M 44 156 Q -23 77 40 4 Q 113 87 44 156Z',
               'M 44 156 Q 4 147 12 117 Q -2 102 11 80 Q 4 45 24 43 Q 23 14 41 8 Q 59 20 57 42 Q 76 48 69 75 Q 91 96 69 118 Q 74 146 44 156Z',
               'M 44 156 Q 9 104 48 5 Q 77 95 44 156Z'][kind%3]
            daub(c,d,[PINE,CEDAR,0x65943B,0xADC456,INK][kind],.48)
            nib(c,'M 44 149 L 41 40 M 41 84 L 29 65 M 42 111 L 59 85',1.8,[0x548368,0x708E63,0xB3C45C,0xDAE489,0x586149][kind])
        p=s.plate('leaf'+str(kind),91,163,draw,scale=1.3)
        grid=grid_uv(2,3)
        q=np.ascontiguousarray(np.dstack(((grid[:,:,0]-.5)*91,grid[:,:,1]*163-161,
           3.+(1-np.abs(grid[:,:,0]*2-1))*19+7*(1-grid[:,:,1])**2)))
        s.mesh(q,p)
def blossom(s,t,x,y,z,sz,kind,ang,opening):
    def draw(c):
        col=[PERSIMMON,BONE,SUN][kind]
        nib(c,'M 47 168 Q 58 110 43 50',5.,PINE)
        daub(c,'M 50 119 Q 26 117 15 88 Q 50 85 50 119Z M 49 144 Q 54 113 86 110 Q 72 143 49 144Z',PINE)
        xf(c,42,45)
        for h in range(6):
            c.rotate(60)
            oval(c,0,-22,13,19,col)
        disk(c,0,0,12.,INK if kind!=1 else SUN)
        if kind!=1:
            for h in range(4):
                c.rotate(90)
                disk(c,5.,1,1.5,BONE)
        c.restore()
    p=s.plate('flower-'+str(kind),91,174,draw,scale=2)
    with s.group(x,y,z,sz,rx=36*(1.-opening),ry=-17,rz=ang+6*sin(3*t)):
        s.card(p,0,1,0,anchor=(.5,1.))
# These are the same silhouettes installed in the pop-up spread. The camera
# crosses the gutter without changing a tree height or the cut of a ridge.
GROVE=[
    (-1350,-197,163,2),(-1127,-186,202,0),
    (-920,-196,256,1),(-794,-184,165,0),(-681,-199,117,1),
    (598,-197,124,2),(698,-186,191,0),(836,-191,297,1),
    (1154,-184,175,0),(1733,-194,274,1),(1884,-181,206,2)]
def ridgeline(s,j):
    length=ceil(3900.+BANK[j][2]*6590.)
    return s.plate('hills'+str(j),length,714,lambda c:hill(c,j,length),scale=.87 if s.high else .60)
def ground(s,t,gust,entry=1):
    for j,(base,z,speed) in enumerate(BANK):
        s.card(ridgeline(s,j),-1940.-gust*speed,base+620*(1.-entry),z,anchor=(0,0))
    for j,(x,z,h,k) in enumerate(GROVE):
        at=(x-gust*.41+1550)%3100-1550
        if abs(at)<1380:
            planted=94+edge(1,at+gust*.47)+15
            tree(s,at,planted+(1-entry)*570,z,h,k,tilt=3*sin(t+j)+3*cos(j),entry=entry)
    for j,(x,y,h,k) in enumerate([(-881,407,226,0),(-742,435,143,1),(-612,435,105,1),(538,410,97,1),(699,411,190,0),(812,427,224,1),(951,453,183,0)]):
        at=(x-gust*.98+1200)%2400-1200
        if abs(at)<1112:
            blossom(s,t+j*.45,at,285+edge(3,at+gust*1.15)+18+(1-entry)*510,157.,h/205.,k,18*sin(j*4.),entry)
    for j,(x,y,h,k,deg) in enumerate([(-1045,523,344,1,20),(-973,578,246,3,33),
       (-783,554,171,2,-33),(-712,562,143,1,24),(-544,581,180,4,-21),
       (-342,594,148,1,32),(160,576,139,0,27),(370,560,148,2,18),(498,549,186,0,54),
       (649,523,207,1,-29),(732,550,194,3,13),(873,567,345,0,-14),(962,512,315,4,-33)]):
        at=(x-gust*1.24+1120)%2240-1120
        if abs(at)<1090:folded_leaf(s,t+.3*j,at,y+28+(1-entry)*410,243.+4*j,h/184.,k,deg,entry)

def meadow(s,t,gust=0,entry=1,sky=SKY):
    s.card(None,0,0,-448,w=4100,h=2400,color=sky)
    cloudbank(s,t,gust,entry)
    ground(s,t,gust,entry)

def picture(s,t,span=1920,eye=(0,0,0),tilt=-2.,pan=0,sky=SKY,ap=.76,stage=None):
    s.cam(*eye,span=span,rx=-3.0,ry=tilt,rz=0,aperture=ap,focus=93.,sun=(.25,.4),focal=1.85)
    if stage:stage()
    meadow(s,t,gust=pan,sky=sky)
    a=run(s,t,x=-349,y=159,z=98,size=1.18,angle=-6.,gaze=-3)
    b=flight(s,t,387,-185,84,.82,29,6,-14)
    cord(s,t,a,b,.076,4.2)

if __name__=='__main__':
    s=Press(960)
    for i,(sky,tilt,span) in enumerate([(SKY,-2,1920),(0xB6E0E2,-7,1860),(0xFFF2C1,-3,1880)]):
        guard.budget(HERE)
        s.start()
        picture(s,0,sky=sky,tilt=tilt,span=span)
        s.expose()
        cv.imwrite(str(HERE/'prev'/f'picture{i}.png'),s.read()[:,:,::-1])
    s.release()

