"""One horizontal fraction cut through a set of moving shutter leaves."""
from press import *
PLATE=32.
RATIO=88
SWIVEL=-2.375
HEIGHT=3.251
def signed(canvas):
    a=canvas.makeImageSnapshot().toarray()[:,:,3]
    binary=np.ascontiguousarray(a>127,dtype='u1')
    d=cv.distanceTransform(binary,cv.DIST_L2,5)-cv.distanceTransform(1-binary,cv.DIST_L2,5)
    d=np.sign(d)*(np.abs(d)-.5)
    edge=(a>0)&(a<255)
    d[edge]=(a[edge].astype('f4')-127.5)/255.
    return np.ascontiguousarray(d,dtype='f2')
def text_on_gate(c,s,k,ls,y,height,ratio=1.,x=0.):
    q,_,_=shape(s,k,ls)
    b=q.computeTightBounds()
    c.save()
    c.translate(x,y)
    f=height/b.height()
    c.scale(f*ratio,f)
    c.translate(-b.centerX(),-b.centerY())
    c.drawPath(q,sk.Paint(Color=0xffffffff,AntiAlias=True))
    c.restore()
    return b.width()*height/b.height()*ratio
def cut():
    n=round(PLATE*RATIO);m=n*9//16
    for v in [0,1,2]:
        screen=sk.Surface(n,m);c=screen.getCanvas()
        c.clear(0);c.translate(n*.5,m*.5);c.scale(RATIO,RATIO)
        if v==0:
            text_on_gate(c,'1','bold',-.03,-5.33,4.04,1.08,-.09)
            text_on_gate(c,'2000','bold',-.018,.93,5.25,1.129)
            text_on_gate(c,'of a second.','italic',-.042,5.87,2.4)
        elif v==1:
            text_on_gate(c,'1','italic',-.02,-5.05,3.96,1.03,-.21)
            text_on_gate(c,'2000','italic',-.033,.95,5.38,1.21,-.37)
            text_on_gate(c,'of a second.','italic',-.024,5.87,2.42)
        else:
            text_on_gate(c,'1','semi',-.02,-5.12,3.93,1.06,-.06)
            text_on_gate(c,'2000','semi',-.03,.93,5.25,1.07)
            text_on_gate(c,'of a second.','italic',-.028,5.87,2.48)
        np.save(TEX/f'fraction-{v}.npy',signed(screen))
        budget(ROOT)
if __name__=='__main__':cut()
