"""How long does each period sit completely inside the next letter?

The camera keeps moving. Check the narrowest patch of paper round each dot for
every exposure, then sample each possible phase of a slower display. Margins
use the Geometric Inter outline at 532 px/em and actual motion of the page.
"""
from apertures import Relay,textmat,np,cv,budget,ROOT,shutter,V,save
from itertools import groupby

def hold_at_rate(observed,rate):
    # Source timeline units are 1/1200 s. Display the latest completed film frame.
    period=1200//rate
    assert rate*period==1200
    first,last=min(observed),max(observed)
    return min(sum(u//20 in observed for u in range(20*first+d,20*(last+1),period))for d in range(period))

def measure(i,reference):
    watch=Relay()
    hole=textmat(i)
    frames={}
    for f in range(reference-10,reference+17):
        budget(ROOT)
        deep=[]
        for t in shutter(f):
            center,r,a,stress,width,x=watch.watch(i,t-26.25)
            offset=hole-center
            gate=stress*np.exp(-9.*(offset[:,0]/(702./532.))**2)
            offset[:,0]*=1.+gate*.16
            offset[:,1]-=gate*.103*(702./532.)
            margin=(cv.pointPolygonTest(offset.astype('f4'),(0.,0.),True)-r)*width
            x0,y0=x
            safe=min(x0,y0,1920.-x0,1080.-y0)-r*width
            deep.append((margin,safe,a,2*r*width))
        frames[f]=np.min(deep,axis=0)
    # Quantify the longest uninterrupted hold with the whole counter open.
    valid=[f for f,(m,v,a,w)in frames.items()if m>=5. and v>=0. and a>.97]
    runs=[list(j for k,j in items) for _,items in groupby(enumerate(valid),key=lambda p:p[1]-p[0])]
    seq=max(runs,key=len)
    m,v,a,w=np.min([frames[f]for f in seq],axis=0)
    rates={n:hold_at_rate(seq,n)for n in [60,50,40,30,25,24]}
    return dict(glyph="dPB"[i],first=seq[0],last=seq[-1],original_frames=len(seq),
                minimum_paper=round(float(m),2),minimum_frame_edge=round(float(v),2),
                minimum_diameter=round(float(w),2),visible_samples=rates)

if __name__=="__main__":
    data=[measure(i,f)for i,f in enumerate((1726,1748,1771))]
    for item in data:print(item,flush=True)
    save(V/'counterhold.json',dict(crossings=data,
           note="Five pixels of paper surround a fully exposed dot through the entire native shutter. Counts are minima over all display phases on a 1200 Hz timebase with prior-frame hold."))

