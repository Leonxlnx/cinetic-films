"""Key art. Print with the same outlines, camera, ink transport and unaltered logo."""
from movie import *
from receipt import save,receipts
from PIL import Image,ImageDraw
import master
from pathlib import Path

FORMS={
    'product':('Writing Tools','Semibold',-.028),
    'wide':('Writing \u2009Tools','Semibold',-.021),
    'strong':('Writing \u2009Tools','Strong',-.016),
    'writing':('Writing','Semibold',-.024),
    'tools':('Tools','Semibold',-.024),
    'friday':(HEADS[0],'Semibold',HEAD_LS),
    'point':('point.','Semibold',-.024),
}

class Artwork(Film):
    def __init__(self,width):
        super().__init__(width,2)
        lead_forms.update(FORMS)
        self.signature_load()
        a=np.full((2,2),255,'uint8')
        self.texture('paper',a,1)
        x=np.linspace(-960.,960.,481)[None,:]
        y=np.linspace(0.,1080.,271)[:,None]
        white=1.-np.clip((np.hypot(x*.187,y-742.)-136.)/117.,0.,1.)
        self.texture('reserve',np.uint8(255.*white**2*(3.-2.*white)),1)
    def draw_strip(self,*args,**kwargs):
        # A transparent part of a word's face cannot occlude another line.
        self.ms.depth_mask=False
        try:return super().draw_strip(*args,**kwargs)
        finally:self.ms.depth_mask=True
    def lock(self,label='Apple Intelligence',height=99.,at=(960.,808.),color=True,symbol=True):
        x,y=at
        k,ls='Semibold',-.022
        tag='caption-'+label
        w,h,advance=self.label(tag,label,k,ls,em=312,h=1.38)
        emblem=.995*height
        lead=(emblem*self.aspect+.176*height)*int(symbol)
        start=x-(lead+advance*height)*.5
        if symbol:
            self.art('apple',(start+emblem*self.aspect*.5,y-.163*height),(emblem*self.aspect,emblem))
        self.art(tag,(x+lead*.5,y),(height*w,height*h),col=INK,mode=7,sweep=(1.,.0),
                 glow=.989 if color else .0,ink_cap=.91,shade=(.0,.22))
    def wall(self,t,view,height=194.,lead=1.36,shift=5.5,paper=.36,phase=1.8):
        self.gl.enable(gl.DEPTH_TEST|gl.BLEND)
        self.gl.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        cam=dict(clock=t,look=2,pivot=shift,em=height,lead=lead,phase=phase,force=1.,
                 head=0.,printed=0.,contour=.186,selected=0.,mark=0.,**view)
        for j in (0,1,3,4):
            self.typefield(j,'all',j-2,cam)
        self.gl.disable(gl.DEPTH_TEST)
        if paper:self.art('paper',(960.,540.),(1990.,1140.),mode=8,opacity=paper)
    def head(self,key,measure,at=(0.,0.),tilt=(3.,-4.,-5.),relief=(-.16,.124,-.39),flex=.43,lens=2860.):
        view=align((0.,0.),at,g.mat(*tilt),lens)
        em=measure/self.lead_load(key)[1]
        self.solid(key,em,view,push=relief,flex=flex)
    def frame(self,take):
        k=round(take)
        self.prepare(.89,POS)
        if k in (0,1,2):
            view=align((0.,0.),(0.,-27.),g.mat(4.,-5.,-6.),2380.)
            self.wall(.807,view,lead=1.29,paper=.39 if k==0 else .19,phase=2.327)
            if k==0:
                self.head('friday',1361.,(29.,-27.),(5.,-7.,-6.),(-.146,.074,-.314),.72)
                self.lock('Writing Tools',102.,(960.,819.),False)
            elif k==1:
                self.head('product',1570.,(54.,-38.),(5.,-6.,-5.),(-.209,.189,-.486),.68)
                self.lock(height=94.,at=(960.,772.))
            else:
                self.head('product',1545.,(3.,-23.),(-9.,4.,-5.),(.214,.142,-.391),.45)
                self.lock(height=96.,at=(960.,773.),color=False)
        elif k in (3,4):
            self.t=.383
            if k==3:
                self.head('writing',1223.,(-123.,-172.),(3.,-9.,-5.),(-.138,.061,-.224),.34)
                self.head('tools',949.,(216.,148.),(-4.,8.,-5.),(.157,.085,-.216),.43)
            else:
                self.head('writing',1262.,(-9.,-154.),(3.,-4.,.0),(-.138,.061,-.224),.61)
                self.head('tools',953.,(-1.,165.),(-3.,8.,.0),(.143,.065,-.246),.43)
            self.lock(height=88.,at=(960.,962.))
        elif k==5:
            self.t=1.253
            self.head('product',1561.,(16.,-8.),(8.,-3.,-7.),(-.24,.146,-.44),.76)
            self.lock(height=106.,at=(960.,835.))
        elif k==6:
            self.t=1.56
            self.inverse=True
            self.prepare(self.t,NEG)
            self.head('product',1490.,(2.,-38.),(-8.,4.,-3.),(.195,.146,-.396),.54)
            self.inverse=False
            self.lock(height=103.,at=(960.,765.),symbol=False)
        elif k in (7,8,9):
            self.t=.971
            view=align((0.,0.),(0.,-27.),g.mat(4.,-5.,-6.),2380.)
            self.wall(.807,view,lead=1.48,paper=.34,phase=2.327)
            if k==7:
                self.head('friday',1269.,(23.,-83.),(5.,-7.,-4.),(-.146,.074,-.314),.57)
                self.lock('Writing Tools',102.,(960.,803.),False)
            elif k==8:
                self.head('product',1570.,(34.,-81.),(6.,-5.,-3.),(-.181,.138,-.371),.56)
                self.lock(height=105.,at=(960.,804.),color=False)
            else:
                self.head('product',1620.,(38.,-69.),(-5.,3.,-4.),(.168,.102,-.377),.39)
                self.lock(height=106.,at=(960.,811.),color=True)
        elif k in (10,11,12):
            self.t={10:.383,11:.833,12:1.324}[k]
            if k==10:
                self.head('writing',1170.,(-143.,-206.),(3.,-8.,-5.),(-.124,.043,-.19),.39)
                self.head('tools',900.,(197.,133.),(-4.,7.,-5.),(.138,.073,-.197),.44)
                self.lock(height=93.,at=(960.,948.))
            elif k==11:
                self.head('writing',1131.,(-7.,-201.),(6.,-4.,.0),(-.138,.061,-.224),.61)
                self.head('tools',871.,(-8.,119.),(-4.,7.,.0),(.143,.065,-.246),.43)
                self.lock(height=94.,at=(960.,932.),color=False)
            else:
                self.head('writing',1084.,(-129.,-199.),(4.,-11.,-2.),(-.133,.06,-.22),.34)
                self.head('tools',858.,(179.,118.),(-2.,8.,-2.),(.157,.085,-.216),.43)
                self.lock(height=91.,at=(960.,921.))
        elif k in (13,14,15,16,19):
            self.t={13:.971,14:.48,15:1.04,16:.621,19:.48}[k]
            view=align((0.,0.),(0.,-27.),g.mat(4.,-5.,-6.),2380.)
            self.wall(.807,view,lead=1.48,paper=.24,phase=2.327)
            self.art('reserve',(960.,540.),(1920.,1080.),mode=8)
            if k==13:
                self.head('wide',1570.,(44.,-79.),(6.,-5.,-3.),(-.181,.138,-.371),.56)
            if k in (14,19):
                self.head('wide',1598.,(22.,-74.),(4.,2.,-4.),(-.143,.161,-.36),.53)
            if k==15:
                self.head('strong',1617.,(7.,-82.),(4.,4.,-3.),(.156,.095,-.364),.54)
            if k==16:
                self.head('wide',1612.,(11.,-87.),(4.,4.,-2.),(.144,.169,-.347),.57)
            self.lock(height=105.,at=(960.,801.),color=k%2==0)
        elif k in (17,18):
            self.t=.387
            left=-79. if k==17 else 15.
            bottom=40. if k==17 else -74.
            self.head('writing',1170.,(left,-206.),(3.,-8.,-5.),(-.124,.043,-.19),.39)
            self.head('tools',900.,(bottom,145.),(-4.,7.,-5.),(.138,.073,-.197),.44)
            self.lock(height=93.,at=(960.,948.),color=k==17)
        else:
            raise ValueError(k)
        return self.finish()

def compare(o):
    scene=Artwork(o.width)
    assert o.width%16==0
    if o.master:
        assert o.width==1920 and len(o.take)==1
        art=o.take[0]
        img=Image.fromarray(scene.still(art))
        dest=V/(o.key+'.jpg')
        img.save(dest,quality=97,subsampling=0,optimize=True)
        proof=dict(take=art,sha256=digest(dest),art=master.picture()|receipts([Path(__file__)]))
        save(V/(o.key+'-receipt.json'),proof)
        print(dest,proof['sha256'])
        return
    width,height=scene.sz
    grid=Image.new('RGB',(width*o.cols,(height+21)*ceil(len(o.take)/o.cols)),(24,22,29))
    pen=ImageDraw.Draw(grid)
    for r,k in enumerate(o.take):
        frame=Image.fromarray(scene.still(k))
        x,y=r%o.cols*width,r//o.cols*(height+21)
        grid.paste(frame,(x,y))
        pen.text((x+4,y+height+3),'Proof '+str(k),fill=(255,255,255))
    dest=V/(o.key+'.png')
    grid.save(dest)
    print(dest)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='cover-compare')
    p.add_argument('--take',type=int,nargs='+',default=[0,1,2,3,4,5])
    p.add_argument('--width',type=int,default=576)
    p.add_argument('--master',action='store_true')
    p.add_argument('--cols',type=int,default=2)
    compare(p.parse_args())

