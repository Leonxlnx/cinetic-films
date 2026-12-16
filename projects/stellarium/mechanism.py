"""An architectural split-flap machine. Panels rotate through 180 degrees
around steel spindles and carry a registered image on both sides.
"""
from design import *
from state import track
# Silhouettes hand traced in the 1200 px proof of the Highsmith plate.
SKYLINE=[
(0,406),(244,406),(434,405),(439,402),(439,393),(456,392),(458,398),(458,405),
(483,406),(483,383),(497,383),(499,387),(525,338),(531,341),(553,385),(555,386),
(555,406),(576,406),(576,377),(581,373),(591,360),(596,361),(604,371),(610,377),
(610,407),(644,407),(645,400),(648,400),(649,372),(678,371),(678,358),(691,357),
(691.8,247),(698.4,246),(699.1,213.3),(734.3,207.3),(757.8,213.3),
(757.8,221.6),(759.4,223.4),(759.4,237.4),(766.8,239.7),(767.6,317.2),
(777.8,313.3),(779.2,308.7),(793,308.4),(802,322.8),(821.9,325.5),(822.7,356.3),
(844,355.4),(866,358.4),(866,373.7),(895.7,372.8),(895.7,407.8),
(907,407.8),(907.2,355.),(928.,354.),(954.5,354.9),(954.5,408.),(964.8,408.),
(965.5,376.5),(970.,376.3),(970.,368.),(977.,367.8),(977.2,362.1),(992.,358.),
(997.,359.),(997.,365.),(1001.,366.),(1001.,407.),(1008.,407.),(1009.,332.),
(1011.4,325.1),(1022.,324.8),(1026.,322.6),(1036.,322.6),(1040.,325.),
(1056.,324.),(1058.,321.),(1061.,321.5),(1064.,326.),(1064.,404.),
(1105.,403.),(1105.,376.),(1138.,375.),(1138.,365.),(1153.,365.),(1153.,368.),
(1168.,369.),(1169.,410.),(1200.,411.),(1200.,840.),(0.,840.)]
WIDTHS=[-946.,-689.,-551.,-196.,169.,504.,946.]
def skyline():
    p=C/'skyline-1.png'
    if not p.exists():
        a=cv.imread(str(A/'day132.jpg'))
        H,W=a.shape[:2];z=W/1200.
        s,c=paper(W,H)
        c.scale(z,z)
        g.path(c,SKYLINE,i=g.W,closed=True)
        for x,y,w,h in ((783.6,281.,8.5,32.),(810.1,310.,5.5,18.)):
            g.line(c,x,y,x-.5*w,y+h,.32,g.W)
            g.line(c,x,y,x+.5*w,y+h,.32,g.W)
            for i in range(7):
                sp=w*(i+1)/14.
                g.line(c,x-sp,y+(i+1)*h/7.,x+sp,y+(i+1)*h/7.,.37,g.W)
            g.disk(c,x,y+2.,1.5,g.W)
        m=cv.GaussianBlur(pixel_alpha(s),(3,3),.64)
        b=np.concatenate([a,m[:,:,None]],axis=-1)
        cv.imwrite(str(p),b,[cv.IMWRITE_PNG_COMPRESSION,1])
    q=cv.imread(str(p),-1)
    return cv.cvtColor(q,cv.COLOR_BGRA2RGBA)
def pixel_alpha(s):return rgba(s)[:,:,3].copy()
def letters(font='DM638',total=1620.,gap=.052):
    cap=g.shape('H',font,0.)[0].getBounds().height()
    shapes=[g.shape(ch,font,0.)[0]for ch in 'DALLAS']
    gaps=[.004,.047,.079,.059,-.014,0.] if font=='DM638' else [gap]*6
    unit=total/(sum(shape.getBounds().width()/cap for shape in shapes)+sum(gaps[:5]))
    s,c=paper(6*460,520,1.5)
    x=960.-total*.5
    info=[]
    for i,shape in enumerate(shapes):
        area=glyph(c,shape,230.+460.*i,260.,unit/cap)
        info.append([float(x+area[2]*.5-960.),float(area[2]),float(area[3])])
        x+=area[2]+gaps[i]*unit
    a=pixel_alpha(s)
    return np.stack([a,sdf(a)],-1),np.array(info)
def panels():
    s,c=paper(1920,1080,1.75)
    font='DM638'
    unit=g.shape('H',font,0.)[0].getBounds().height()
    for i,ch in enumerate('1:42PM'):
        shape=g.shape(ch,font,0.)[0]
        x=960.+.5*(WIDTHS[i]+WIDTHS[i+1])+[12.,0.,-7.,-21.,15.,0.][i]
        y=540.-3.
        h=338. if i>=4 else 353.
        glyph(c,shape,x,y,h/unit)
    label(c,'APRIL 8',960.,145.,630.,'DM638',.067)
    first=pixel_alpha(s)
    s,c=paper(1920,1080,1.75)
    text='Miss it?'
    bounds=label(c,text,957.,540.,1450.,'Italic',-.034)
    second=pixel_alpha(s)
    n,m,b,_=cv.connectedComponentsWithStats(second)
    regions=sorted([tuple(k/1.75 for k in a[:4])for a in b[1:]if a[4]>200.])
    print('Question shape',regions,'bounds',bounds)
    return np.stack([first,second],-1)
def assets(variant=0):
    p=C/f'board-4-{variant}.npz'
    if not p.exists():
        l,geo=letters('Roman',1450.,.098)if variant==1 else letters()
        print('Dallas',geo)
        np.savez(p,letters=l,layout=geo,panels=panels())
    return np.load(p)
opening_cam=track(
    (0.,99.,-68.,2.214,-15.3,3.3,-7.76),(.216,53.,-46.,1.524,-7.6,2.,-3.04),
    (.672,-18.,-18.,1.061,-1.7,-.66,-.32),(1.142,-3.,-4.,1.027,-.13,-.1,-.03),
    (1.348,22.,-15.,1.104,4.,1.4,1.5),(1.769,-82.,-34.,1.181,13.,-2.,-1.76),
    (2.18,-15.,-43.,.827,8.,5.,-1.62),(2.76,-4.,-42.,.875,-1.7,2.7,.26),
    (3.185,-19.,-45.,.915,-6.8,2.6,.89),(3.531,54.,-114.,1.19,-18.,-8.,3.35),
    (4.013,8.,-13.,.944,-3.,.1,.03),(4.687,2.,-1.,1.004,2.,1.65,-.42),
    (5.012,98.,18.,1.097,4.,-.2,-1.14),(5.279,431.,148.,1.888,6.,-.3,-1.31),
    (5.497,553.72,191.43,4.27,.1,.0,-.02),log=2)
def rotations(t):
    cycle=1 if t<2.8 else 2
    table=[]
    for j in range(3):
        for i in range(6):
            if cycle==1:
                f=1.145+.0635*i+.072*j
                duration=.517+.067*j
            else:
                f=3.149+.047*(5-i)+.037*j
                duration=.405+.059*j
            u=g.step(t,f,f+duration)
            a=u**1.67
            if u>=1.:
                dt=t-f-duration
                a=1.-.044*max(0.,sin(dt*47.))*exp(-dt*12.7)
            table.append(pi*a)
    return cycle,table
break_cam=track(
    (0.,177.,-166.,2.82,-17.1,4.7,-9.6),(.094,153.,-151.,2.537,-15.58,3.8,-8.84),
    (.258,63.,-68.,1.655,-8.67,1.93,-4.76),
    (.577,-14.,-16.,1.086,-2.16,-.44,-.68),(.84,-8.,-14.,1.043,-.79,-.56,-.11),log=2)
def params(t,stock=0):
    x,y,z,yaw,pitch,roll=opening_cam(t)
    if stock>=3 and t<.84:
        x,y,z,yaw,pitch,roll=g.mix(np.array(break_cam(t)),np.array([x,y,z,yaw,pitch,roll]),g.ramp(t,.417,.837))
    cycle,angs=rotations(t)
    return dict(mount=(x,y,z),rotation=tuple(radians(v)for v in (yaw,pitch,roll)),cycle=cycle,
                angles=angs)
if __name__=='__main__':
    for j in [0,1]:assets(j).close()
    print('plate',skyline().shape)
