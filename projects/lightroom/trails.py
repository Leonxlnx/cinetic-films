"""Long-exposure print trails. Start and finish on measured letter pixels."""
from wetpress import text_on_gate,signed
from device import *
from lake import ANCHOR
from scipy.ndimage import gaussian_filter1d
import skia as sk
def two_lines(style=0):
    width,height=2560,1440
    screen=sk.Surface(width,height)
    c=screen.getCanvas();c.clear(0);c.translate(width/2,height/2);c.scale(80.,80.)
    if style==0:
        a=text_on_gate(c,'Same peak.','italic',-.042,(.159-.5)*18.,2.546,1.,(.319-.5)*32.)
        b=text_on_gate(c,'New light.','bold',-.034,(.726-.5)*18.,2.13,1.,(.531-.5)*32.)
    elif style==1:
        a=text_on_gate(c,'Same peak.','bold',-.034,(.153-.5)*18.,2.18,1.,(.307-.5)*32.)
        b=text_on_gate(c,'New light.','italic',-.042,(.724-.5)*18.,2.614,1.,(.525-.5)*32.)
    elif style==3:
        a=text_on_gate(c,'Same peak.','it',-.046,(.163-.5)*18.,2.584,.938,(.332-.5)*32.)
        b=text_on_gate(c,'New light.','bold',-.034,(.713-.5)*18.,2.185,1.,(.539-.5)*32.)
    else:
        a=text_on_gate(c,'Same peak.','italic',-.036,(.151-.5)*18.,2.4,1.,(.340-.5)*32.)
        b=text_on_gate(c,'New light.','italic',-.036,(.732-.5)*18.,2.4,1.,(.541-.5)*32.)
    print('Pair',style,'width',round(a,2),round(b,2),flush=True)
    mask=signed(screen)
    np.save(TEX/f'after-{style}.npy',mask)
    return mask
def seeds(a,r,count,side):
    h,w=a.shape
    d=a>1.
    if side==0:d[:h//2]=False
    if side==1:d[h//2:]=False
    y,x=np.nonzero(d)
    ids=r.choice(len(y),count,replace=False)
    pos=(np.c_[x[ids],y[ids]]+r.random((count,2)))/np.array([w,h])
    return pos[np.argsort(pos[:,0]+.021*r.normal(size=count))]
def imprint(style,total=11726):
    labels=two_lines(style)
    numeral=np.load(TEX/'water-words-0.npy')
    picture=np.load(TEX/'lake.npy',mmap_mode='r')
    h,w=picture.shape[:2]
    ridge=np.argmax(picture[:,:,3]<128,axis=0)/h
    ridge=gaussian_filter1d(ridge,1.)
    r=np.random.default_rng(79564)
    both=[]
    for j in [0,1]:
        count=total//2
        initial=seeds(numeral,r,count,-1)
        end=seeds(labels,r,count,j)
        q=(np.arange(count)+.5)/count
        # The same contour appears in the upright sky and on the water.
        x=.107+.783*q
        y=np.interp(x,np.arange(w)/w,ridge)
        jitter=r.random((count,2))
        ordinal=r.normal(size=count)
        density=.0034+.0041*(1.-np.exp(-np.abs(x-.596)*18.))
        y+=ordinal*density
        tint=np.clip((x-.25)*1.99,.0,1.)
        initial_tone=picture[np.minimum(h-1,np.int32(h*np.clip(y-.02,0.,1.))),np.int32(x*w),:3]/255.
        both.append(np.c_[initial,x,y,end,jitter,np.full(count,j),initial_tone])
        budget(ROOT)
    data=np.vstack(both)
    np.save(TEX/f'trails-{style}.npy',np.ascontiguousarray(data,'f4'))
if __name__=='__main__':
    for i in [0,1,2]:imprint(i)
