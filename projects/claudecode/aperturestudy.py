"""Choose a text aperture from physical size, coverage, acuity and subpixel stability.

Isolated lettering swatches only. The comparison file consists entirely of
reconstructed lettering. The published image supplies reference numbers.
"""
from permitstudy import *
from PIL import ImageFilter
import scipy.ndimage as ndi

VARIANTS=(
    (.0,.0,.0),
    (.37,1.,.0),
    (.69,1.,.0),
    (1.,2.,.0),
    (1.34,2.,.0),
    (1.57,3.,.0),
    (1.22,2.,.075),
    (.56,1.,.043)
)
SAMPLE=('heading','command','ask','yes','session','no','footer')
def profile(pic,key):
    # Work in the alpha of the ink. The two terminal fonts do not have the
    # same outlines. Compare their transfer of edges instead of subtracting
    # unrelated glyphs from one another.
    crop=pic.crop(SECTION[key])
    gray=np.asarray(crop.convert('L'),dtype='f')
    dark=np.median(gray[:4])
    white=np.percentile(gray,99.9)
    alpha=np.clip((gray-dark)/max(1.,white-dark),0.,1.)
    total=np.sum(alpha)+1.e-6
    interior=np.sum(alpha>.93)/total
    edge=np.clip(4.*alpha*(1.-alpha),0.,1.).sum()/total
    step=ndi.sobel(alpha,axis=0)**2+ndi.sobel(alpha,axis=1)**2
    fine=np.mean(ndi.laplace(alpha)**2)
    return np.array([white,interior,edge,step.sum()/total,fine/np.mean(alpha),total],dtype='f8')
def swatch(c,v,x=0.,scale=1.):
    c.start(1373)
    c.letter['uExposure']=v
    c.world(CLI_BG,shade=.0,grain=.0)
    if abs(scale-1.)<1.e-5:
        c.use(stage(204.+x,276.,1.,ox=.0,oy=.0))
        bash_surface(c,1373.,0.,0.)
        c.use()
        return c.image().crop((204,276,1716,804))
    else:
        c.use(stage(460.+x,552.,scale,ox=182.,oy=283.))
        bash_surface(c,1373.,.0,.0)
        c.use()
        return c.image()

def illustrate(pic,hero):
    fragment1=pic.crop((42,220,650,341))
    fragment2=hero.crop((203,466,887,587))
    out=Image.new('RGB',(1300,121),(108,106,103))
    out.paste(fragment1,(0,0))
    out.paste(fragment2,(616,0))
    return out

def study(tag):
    c=Canvas(W)
    reference=Image.open('web/usage-11.png').convert('RGBA').convert('RGB')
    nominal=np.stack([profile(reference,k) for k in SAMPLE])
    report=[]
    visuals=[]
    for i,v in enumerate(VARIANTS):
        guard.budget(ROOT,10)
        m=swatch(c,v)
        # One alternate static registration of the same swatch. Used only
        # to compare the integrated coverage of the input letters.
        r=swatch(c,v,.5)
        big=swatch(c,v,.0,1.835)
        baseline=np.stack([profile(m,k) for k in SAMPLE])
        shifted=np.stack([profile(r,k) for k in SAMPLE])
        ratios=np.mean(baseline/nominal,axis=0)
        delta=np.abs(shifted/baseline-1.)
        key=np.clip([.1,.42,.19,.3,.22,.21],0.,1.)
        score=round(float(np.sum(np.abs(ratios-1.)*key)),4)
        print(i,tuple(v),'relative transfer',ratios.round(3).tolist(),
             'mean phase change',delta.mean(axis=0).round(3).tolist(),'variance',score)
        report.append(dict(test=i,parameters=v,ratio=ratios.tolist(),phase=delta.mean(axis=0).tolist(),score=score))
        visuals.append(illustrate(m,big))
    exportjson('test/'+tag+'.json',dict(series=report,nominal=nominal.tolist()))
    make_grid(visuals,1).save('proof/'+tag+'.png',compress_level=2)
    c.gpu();c.release();size()
if __name__=='__main__':study(sys.argv[1])
