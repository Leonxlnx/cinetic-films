"""Two ways to carry a real grazing reflection from one folded surface to the other."""
from overture import *
import overture,press
from unittest.mock import patch
from geometry import project

def score(j,q,y,x=.18,d=1420.,side=-1):
    rotate=.64*ramp(q,31.,86.)*(1.-ramp(q,86.,122.))
    wind=.7*step(q,0.,139.)
    raw=point(j,x,y,sign=side,curl=rotate,wind=wind,plane=d)
    # Take the relief back to the paper plane before adding the varying
    # height of the six impulses from groove_bend.glsl.
    origin=np.array([960.,540.])
    xy=origin+(raw[:2]-origin)/(1.-raw[2]/d)
    wave=2.*pi*(j+.5)/6.
    lag=q-(69.+3.81*j)-side*1.56
    fold=pulse(lag,.0,8.35)-.268*pulse(lag,12.,8.4)
    shock=pulse(q,2.,2.5)*pulse(j,2.,1.1)*y
    z=raw[2]+fold*y*119.-shock*3.8
    xy+=np.array([fold*y*(15.-8.*cos(wave-.73)),side*(-16.*fold*fold+4.*sin(wave)*fold)*y])
    return np.r_[origin+(xy-origin)*(1.-z/d),z]

def axis(q,style):
    normal=angle(q,4)
    if q<=15. or q>=78. or style==4:return normal
    d,z=normal['extent']
    seat=1.003-.20*ramp(q,-7.,21.)-.82*ramp(q,22.,69.)
    bond=ramp(q,15.,37.)*(1.-ramp(q,54.,78.))
    strength=.68 if style==7 else .91
    drive=sin(pi*step(q,21.,70.))
    spot=score(2,q,max(.0,seat),d=d)
    spot[:2]+=np.array([8.,13.])*drive
    origin=np.array(normal['aim'])
    normal['aim']=tuple(origin+(spot-origin)*bond*strength)
    normal['extent']=(d,z*(1.+.18*drive*bond))
    normal['turn']=mat(0.,0.,18.*drive*bond)@normal['turn']
    return normal
def foil(name):
    txt=source(name)
    if name=='press.frag':
        txt=txt.replace('void main()',source('score_light.glsl')+'\nvoid main()')
        link='ink=leading(ink,silk,y,mark.z,os,norm.z);'
        assert link in txt
        txt=txt.replace(link,link+'\n            if(study==8)ink=exchange(ink,mark.z,y,os,norm.z);')
    return txt
class Test(Stage):
    def __init__(self,lens):
        with patch.object(press,'source',foil):super().__init__(lens)
def show(st,q,style):
    with patch.object(overture,'angle',axis):overture.intro(st,q,style)
def panels(keys=(21,27,34,39,47,53,60,67,76),gate=384):
    st=Test(Device(gate,1.5))
    h=gate*9//16
    board=Image.new('RGB',(3*(gate+5),len(keys)*(h+18)),(12,16,20))
    pen=ImageDraw.Draw(board)
    for row,k in enumerate(keys):
        for col,j in enumerate((4,7,8)):
            budget(ROOT)
            pic=st.lens.output(lambda t,tm:show(st,t*60.,j),k/60.,3)
            x=col*(gate+5);y=row*(h+18)
            board.paste(Image.fromarray(pic),(x,y));pen.text((x+1,y+h+1),f'{k}    {j}',(167,186,211))
    board.save(ROOT/'research/scoreline-a.jpg',quality=98,subsampling=0)
def moving():
    from double import episode
    lens=Device(640,1.5)
    st=Test(lens)
    episode('contact-opening',st,lambda st,q,v:show(st,q,8 if v else 4),0,126,8,4)
if __name__=='__main__':panels()
