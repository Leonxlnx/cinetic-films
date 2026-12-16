"""Cache separate, reusable sky, skyline and foreground plates for the animated scenery."""
from art import *
def layer(k):
    s=1.5
    width=round(1920*s)
    h=round((710 if k else 563)*s)
    def plate():
        c,a=new_canvas(width,h)
        c.scale(s,s);c.translate(B,0)
        return c,a
    c,y=plate()
    sky(c,ARENA if k else POOL,675 if k else 531)
    box(c,X,(675 if k else 531)-1,W,42,0x0b1633 if k else 0x091b40)
    mist(c,k)
    paper(y,2.14)
    d,l=plate()
    (arena if k else pool)(d,False)
    noise=np.random.default_rng(942).normal(0,2.1,(h,width)).astype('float32')
    l[:,:,:3]=np.minimum(l[:,:,3:],np.clip(l[:,:,:3].astype('float32')+noise[:,:,None]*(l[:,:,3:]>126),0,255)).astype('uint8')
    c1,fl=new_canvas(width,round((1080-640)*s))
    c1.scale(s,s);c1.translate(B,-640)
    if not k:pool_foreground(c1)
    # A clean, partially defocused version for reflections.
    ds,platea=plate()
    ds.resetMatrix()
    for data in (y,l):
        ds.drawImage(sk.Image.fromarray(data,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType),0,0)
    arr=cv.GaussianBlur(platea,(7,7),1.1)
    c2,sky2=plate()
    sky(c2,ARENA if k else POOL,675 if k else 531,solar=False)
    box(c2,X,(675 if k else 531)-1,W,42,0x0b1633 if k else 0x091b40)
    paper(sky2,2.14)
    return y,l,fl,arr,sky2
def prepare():
    guard.budget(H)
    (H/'cache').mkdir(exist_ok=True)
    for k in (0,1):
        a,b,d,r,z=layer(k)
        np.savez(H/'cache'/f'coast{k}.npz',sky=a,city=b,rail=d,reflection=r,solstice=z)
        print(k,a.shape,b.shape,d.shape,r.shape,flush=True)
if __name__=='__main__':prepare()
