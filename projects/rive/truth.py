"""Decoded color against native pre-matrix artwork, plus signature placement."""
from film import *

def gamut(path,j):
    """Match real source colors to nearest neighboring flat regions in the same picture."""
    from witness import seek_image
    cv2=cv();p=Renderer(j.h,j.mode);tables={}
    hues={685:[('warm','#FF483C'),('amber','#FFA41C')],790:[('matte',INK),('type',PAPER)],
          894:[('active','#2576B2')],977:[('cherry','#F30058')],1094:[('bright','#FFB42B'),('reverse',WHITE)],
          1178:[('paper',PAPER),('letter',INK)]}
    for f,colors in hues.items():
        shot=p.exposed(f)[:,:,:3].copy()
        other=np.asarray(seek_image(path,f-j.start))
        assert other.shape==shot.shape
        rad=5 if j.h>=720 else 3
        dil=cv2.dilate(shot,np.ones((rad,rad),'uint8'))
        low=cv2.erode(shot,np.ones((rad,rad),'uint8'))
        flat=cv2.inRange(dil-low,(0,0,0),(15,15,15))>0
        for label,target in colors:
            # Search actual RGB values in narrow successive boxes to avoid
            # averaging unrelated bright material into a sampled brand tone.
            r,g,b=rgb(target)
            for radius in (0,3,7,10,14,20,28,40,58):
                lo=tuple(max(0,x-radius) for x in (r,g,b));hi=tuple(min(255,x+radius) for x in (r,g,b))
                match=flat & (cv2.inRange(shot,lo,hi)>0)
                count=int(match.sum())
                if count>25:break
            if count<4:continue
            yy,xx=np.nonzero(match)
            pick=max(1,len(xx)//4000)
            yy=yy[::pick];xx=xx[::pick]
            source=shot[yy,xx].astype('i2')
            sample=other[yy,xx].astype('i2')
            delta=sample-source
            values=lambda v:[round(float(a),1) for a in np.median(v,axis=0)]
            tables[label]=dict(frame=f,count=count,search_radius=radius,
                 source=values(source),decoded=values(sample),bias=values(delta),
                 p95=float(np.percentile(np.abs(delta),95)))
    save(N/f'{j.name}-gamut.json',tables)
    print('color medians',[(key,x['source'],x['decoded']) for key,x in tables.items()],flush=True)
    return tables
def signature(path,j):
    from witness import seek_image
    snapshots=[]
    first=None
    for f in (2603,2649,2699):
        im=seek_image(path,f)
        y=np.asarray(im.convert('L'))
        yy,xx=np.nonzero(y>127)
        x0=min(map(int,xx));x1=max(map(int,xx))
        y0=min(map(int,yy));y1=max(map(int,yy))
        center=[(x0+x1+1-j.w)/2,(y0+y1+1-j.h)/2]
        if first is None:first=y
        dd=np.abs(first.astype('int16')-y)
        core=dd[y0:y1+1,x0:x1+1]
        far=y.copy();far[max(0,y0-16):y1+17,max(0,x0-16):x1+17]=0
        snapshots.append(dict(f=f,bounds=[x0,y0,x1+1,y1+1],offset_px=center,
            maximum_elsewhere=int(far.max()),mean_change=round(float(core.mean()),4),peak_change=int(core.max())))
    print('signature',snapshots,flush=True)
    return snapshots
def picture(path,j):
    state={'color':gamut(path,j)}
    if j.name!='trial':state['signature']=signature(path,j)
    return state
