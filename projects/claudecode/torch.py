"""Exposure of the insertion point relative to the sound it leaves behind."""
from proofs import *
from reader import ordinates
import opening
from opening import Contact

EXPOSE=(Contact(0.,.0,.0,.0),Contact(0.,.0,.91,.74),
        Contact(9.,.57,.82,.74),Contact(15.,.75,.65,.58))
FACES=(305,308,311,314)
def contrast(crop):
    # Compare the bright core to the immediate shoulder and 2–5 nearby bars.
    w,h=crop.size
    k=w/272.
    profile=ordinates(crop)[round(.26*h):round(.74*h)].mean(axis=0)
    x=np.abs((np.arange(w)-.5*w+.5)/k)
    peak=profile[x<5.5].max()
    neighbors=profile[(x>9.)&(x<20.)].mean()
    stronger=profile[(x>=23.)&(x<74.)].max()
    return [round(float(y),1) for y in (peak,peak-neighbors,peak-stronger)]
def study(tag):
    c=Canvas(W)
    a=Spectrum(c)
    saved=opening.CONTACT
    native=[]
    phone=[]
    data=[]
    try:
        for param in EXPOSE:
            opening.CONTACT=param
            subset=[]
            for f in FACES:
                guard.budget(ROOT,10)
                c.start(f)
                opening.request(c,a,f)
                img=c.image()
                # 272px at native scale. Study a 20% derivative with true
                # phase relative to the whole frame, never a centred crop.
                x=opening.catch(f)
                l=round(x)-136
                crop=img.crop((l,416,l+272,660))
                area=limited(img.crop((0,234,1920,864))).resize((384,126),Image.Resampling.LANCZOS)
                sm=area.crop((round(x/5)-27,36,round(x/5)+27,85))
                native.append(crop)
                phone.append(area.crop((116,0,384,126)))
                subset.append([f,contrast(crop),contrast(sm)])
            data.append(dict(contact=param,prominence=subset))
            print(param,subset)
        make_grid(native,4).save('proof/'+tag+'-native.png',compress_level=2)
        make_grid(phone,4).save('proof/'+tag+'-phone.png',compress_level=2)
        exportjson('test/'+tag+'.json',data)
    finally:
        opening.CONTACT=saved
        c.gpu()
        c.release()

if __name__=='__main__':study(sys.argv[1])
