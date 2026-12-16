"""Inspect the brightest materials before the colour conversion."""
from proofs import *
import replay
from scipy.ndimage import uniform_filter

STOPS=(0,60,78,115,319,541,709,746,786,856,1844,2127,2296,2357,2437,2502)

def levels(pic):
    u=np.asarray(pic)
    red,green,blue=[u[:,:,i] for i in range(3)]
    vivid=(red>green.astype('u2')+22)&(green>blue.astype('u2')+4)
    one=(red>=254)&vivid
    bleach=np.min(u,axis=2)>=254
    shoulder=(red>=244)&(red<254)&vivid
    toe=np.max(u,axis=2)<=7
    # Block density separates broad flat clamping from small highlights on
    # the actual illuminated lips of the samples.
    blocks=one.reshape(90,12,160,12).mean(axis=(1,3))
    density=uniform_filter(blocks,(5,5))
    y,x=(int(i) for i in np.unravel_index(density.argmax(),density.shape))
    hot=[x*12+6,y*12+6]
    result=dict(burn=int(one.sum()),color=int(vivid.sum()),
       white=round(float(100.*bleach.mean()),3),black=round(float(100.*toe.mean()),3),
       clipped=round(float(100.*one.mean()),3),shoulder=round(float(100.*shoulder.mean()),3),
       density=round(float(density.max()),3),where=hot)
    negative=np.zeros_like(u)+28
    negative[shoulder]=[83,82,86]
    negative[one]=[255,133,81]
    negative[bleach]=[239,239,236]
    water=Image.fromarray(negative).resize((326,183),Image.Resampling.LANCZOS)
    report=pic.resize((326,183),Image.Resampling.LANCZOS)
    return result,Image.blend(report,water,.66)

def grade(tag,positions=STOPS):
    c=Canvas(W)
    a=Spectrum(c)
    data=[]
    page=[]
    try:
        for f in positions:
            guard.budget(ROOT,10)
            c.start(f)
            replay.show(c,a,f)
            image=c.image()
            marks,chart=levels(image)
            data.append(dict(f=f,**marks))
            page.append(chart)
            print(f,'white',marks['white'],'red',marks['clipped'],'near',marks['shoulder'],
                  'block',marks['density'],'where',marks['where'])
        make_grid(page,4).save('proof/'+tag+'.png',compress_level=2)
        exportjson('test/'+tag+'.json',data)
        c.gpu()
    finally:c.release()
if __name__=='__main__':grade(sys.argv[1])
