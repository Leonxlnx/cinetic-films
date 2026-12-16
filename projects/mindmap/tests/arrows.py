"""Place both live clicks on their controls while protecting the glyphs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from director import *
from math import *
TARGETS=(((-.8,1.27),(945.,-111.)),
         ((3.85,7.25),(967.,-101.)),
         ((6.8,7.15),(978.,-100.)))
ARROW=612.696
CENTERS=((ARROW,0.),(929.424,-119.))
CONTACT=(27.476,32.672)
def aim(t,index,settings):
    def gauss(a,b):return exp(-((t-a)/b)**2)
    if index==0:
        u=ease(t,25.27,27.283)
        x,y=settings[0]
        x=mix(205.,ARROW+x,u)+44.*gauss(26.42,.37)
        y=mix(247.,y,u)-36.*gauss(26.42,.37)
        zoom=triad.generation(t)[1] if t>27.44 else mix(2.09,6.97,ease(t,25.57,27.21))
    else:
        u=ease(t,30.21,32.49)
        x,y=settings[1]
        x=mix(644.,x,u)+39.*gauss(31.52,.42)
        y=mix(218.,y,u)+7.*gauss(31.52,.42)
        zoom=mix(2.63,2.75,ease(t,30.87,32.53))
        zoom=mix(zoom,8.48,ease(t,32.72,33.78))
    pressure=gauss(27.476,.152)+gauss(32.672,.183)
    sc=(1.-pressure*.16)*(.245+.48/zoom)
    return (x-CENTERS[index][0],y-CENTERS[index][1],sc,zoom)
def base(c,i,t,part):
    if i==0:
        turn=mix(1.,-1.,ease(t,27.5,27.76))
        radius=15.6*(1.-.17*exp(-((t-CONTACT[i])/.218)**2))
        if part==0:g.disk(c,0.,0.,radius,0xAED9EF)
        if part==1:g.path(c,[(-4.3*turn,-5.7),(5.*turn,0.),(-4.3*turn,5.7)],2.74,0x1B1C1D)
    else:
        s=1.-.044*exp(-((t-32.672)/.317)**2)
        c.scale(s,s)
        if part==0:g.rr(c,-65.424,-37.,130.848,74.,10.,0xADFFD3)
        if part==1:ui.L(c,'Yellow',0.,0.,32.,ui.D,410,.5)
def render(i,t,plan):
    x,y,s,z=aim(t,i,plan)
    data=[]
    for part in range(3):
        p,c=ui.page(550,340,1,None)
        c.translate(275,170)
        c.scale(z,z)
        if part<2:base(c,i,t,part)
        else:g.pointer(c,x,y,s,-17)
        data.append(ui.result(p))
    alpha=data[1][:,:,3].astype('f')
    cover=np.sum(alpha*(data[2][:,:,3]/255.))/max(1.,float(alpha.sum()))
    canvas=np.full((340,550,3),255.,dtype='f')
    for layer in data:
        canvas=layer[:,:,:3]+canvas*(1.-layer[:,:,3:]/255.)
    im=np.uint8(np.clip(canvas,0.,255.))[:,:,::-1]
    return im,round(float(100.*cover),2)
if __name__=='__main__':
    proof=[];phone=[]
    for index,t in enumerate(CONTACT):
        for db in (-.487,-.188,0.,.132):
            paired=[render(index,t+db,p) for p in TARGETS]
            print(index,db,[v for im,v in paired],flush=True)
            row=np.hstack([im for im,v in paired])
            if db==0.:proof.append(row)
            phone.append(cv.resize(row,(330,68),interpolation=cv.INTER_AREA))
    cv.imwrite(str(F/'arrows.png'),np.vstack(proof))
    cv.imwrite(str(F/'arrow-phone.png'),np.vstack(phone))
