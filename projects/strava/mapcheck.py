"""Follow the actual green start, finish squares and selected bend in decoded frames."""
from inspection import V,ROOT,C,cv,np,budget,save,bar,decode,argparse,json
from art import A,toXY,g
from sequence import deviceCut,BEAT
from render import clock_time
def endpoints():
    raw=np.load(A/'ss38.npy',mmap_mode='r')
    xyz=raw[np.array([24650,0,24650-7708])]
    return toXY(xyz)/[400.,802.]
def project(k,which,points):
    b=clock_time(k)[0]/BEAT
    pose,scene,touch,expand,*_=deviceCut(b)
    crop=552 if which=='a' else 594
    mt=g.step(b,25.79,26.86)
    f=0. if scene=='ride' else expand
    down=g.ramp(mt,.01,.17)*(1.-g.ramp(mt,.26,.67))
    lo=np.array([23.+4.24*down,208.+3.32*down])*(1.-f)
    hi=np.array([377.-4.24*down,484.-3.32*down])*(1.-f)+f*np.array([400.,802.])
    first=np.array([5./364.,crop/2406.])*(1.-f)
    last=np.array([359./364.,(crop+1010.)/2406.])*(1.-f)+f
    display=lo+(hi-lo)*(points-first)/(last-first)
    uv=np.array([pose.project([*p,0.]) for p in display])
    gain=(hi-lo)/(last-first)/[400.,802.]
    radius=pose.zoom*np.mean(gain)*np.array([5.,5.9,1.19])
    bottom=hi[1]-display[1,1]-5.9*gain[1]
    tap=np.array([205.2,370.9]) if which=='a' else display[2]
    error=np.linalg.norm(uv[2]-pose.project([*tap,0.])) if 0.<mt<1. else 0.
    return uv,radius,float(bottom),float(error),pose,tap,mt
def ring_fit(image,pose,tap,mt,road):
    """Fit the light annulus from pixels. The two shoulders carry its shadow."""
    if not .13<=mt<=.86:return None
    phase=np.linspace(0.,2.*np.pi,128,endpoint=False)
    axes=np.stack([np.cos(phase),np.sin(phase)],axis=1)
    offsets=np.linspace(-5.,5.,81)
    local=tap+axes[:,None,:]*(15.+43.*mt+offsets)[None,:,None]
    points=np.dstack([local,np.zeros(local.shape[:2])])
    model=(points-np.array(pose.anchor))@pose.turn().T*pose.zoom
    xy=np.array(pose.focus)+model[:,:,:2]*(pose.focal/(pose.focal-model[:,:,2:]))
    st=xy.astype('float32')*(image.shape[1]/1920.)-.5
    rgb=cv.remap(image,st,None,cv.INTER_LINEAR).astype('float32')
    y=rgb@np.array([.2126,.7152,.0722],dtype='float32')
    response=y[:,16:-16]-.5*(y[:,:-32]+y[:,32:])
    peak=np.argmax(response,axis=1)
    strong=response.max(axis=1)>7.
    radial=offsets[peak+16]
    valid=strong&(abs(radial)<2.35)
    design=np.c_[axes,np.ones(len(phase))]
    for lim in [1.4,.84,.64]:
        if valid.sum()<36:return None
        x=np.linalg.lstsq(design[valid],radial[valid],rcond=None)[0]
        valid=strong&(abs(radial-design@x)<lim)
    decoded=pose.project([*(tap+x[:2]),0.])
    expected=pose.project([*tap,0.])
    return dict(inlier_rays=int(valid.sum()),offset_to_press_px=round(float(np.linalg.norm(decoded-expected)),4),
                offset_to_road_px=round(float(np.linalg.norm(decoded-road)),4),radius_error_pt=round(float(x[2]),4))
def measure(image,uv,radius,category):
    h,w=image.shape[:2]
    r=max(3.2,1.45*radius)
    x,y=uv
    if not 0<=x<w or not 0<=y<h:return None
    x0=max(0,int(np.floor(x-r)))
    y0=max(0,int(np.floor(y-r)))
    rgb=image[y0:min(int(y+r+1),h),x0:min(int(x+r+1),w)]
    R,G,B=rgb.astype('float32').transpose(2,0,1)
    if category==0:
        score=np.minimum.reduce([G-R-16.,G-B-43.,199.-G,142.-B])
    elif category==1:
        score=144.-np.maximum.reduce([R,G,B])
    else:
        score=np.minimum.reduce([R-147.,R-G-44.,125.-B])
    iy,ix=np.indices(score.shape)
    dx=ix+.5+x0-x
    dy=iy+.5+y0-y
    distance=np.hypot(dx,dy)
    score=np.maximum(0.,score)*(distance<r)
    if score.sum()<1.:return None
    if category==2:return round(float(np.min(distance[score>0.])),4)
    location=np.array([np.sum(dx*score),np.sum(dy*score)])/score.sum()
    return round(float(np.linalg.norm(location)/radius),4)
def review(path,which):
    cells=[];records=[]
    points=endpoints()
    selected=[686,704,709,717,722,724,727,732,744,754,780,807]
    for k,image in decode(path,674,820,output=(960,540)):
        budget(ROOT)
        pos,r,foot,contact,pose,tap,mt=project(k,which,points)
        detected=[measure(image,pos[i]*.5,r[i]*.5,i) for i in range(3)]
        records.append(dict(frame=k,start_radii=detected[0],finish_radii=detected[1],
                    nearest_orange_px_960=detected[2],flag_inset_pt=round(foot,3),press_error_native_px=round(contact,4),
                    decoded_ring=ring_fit(image,pose,tap,mt,pos[2])))
        if k not in selected:continue
        region=image[162:468,244:712]
        cells.append(np.vstack([bar(region.shape[1],f'Frame  {k}'),region]))
    board=np.vstack([np.hstack(cells[i:i+3]) for i in range(0,len(cells),3)])
    save(board,V/(path.stem+'-map.png'))
    overview={}
    for label in ('start_radii','finish_radii','nearest_orange_px_960','flag_inset_pt','press_error_native_px'):
        values=[q[label] for q in records if q[label] is not None]
        if values:
            overview[label]=dict(count=len(values),min=min(values),p95=round(float(np.percentile(values,95)),4),max=max(values))
    for label in ('offset_to_press_px','offset_to_road_px'):
        values=[q['decoded_ring'][label] for q in records if q['decoded_ring'] is not None]
        if values:
            overview[label]=dict(count=len(values),median=round(float(np.median(values)),4),max=max(values))
    print(overview,flush=True)
    (V/(path.stem+'-map.json')).write_text(json.dumps(dict(metrics=overview,values=records),indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    p.add_argument('--revision',choices=['a','b'],default='b')
    o=p.parse_args()
    review(ROOT/o.source,o.revision)
