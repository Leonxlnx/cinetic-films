"""Independent decoded-pixel check of playhead visibility through both cameras."""
import sys,json,argparse
from pathlib import Path
from trace import setup,analyze
from sequence import deviceCut,BEAT,FRAMES,FPS,smooth
from render import clock_time
from prep import ROOT,C,cv,np,budget
from scipy.ndimage import gaussian_filter1d
def pilot_track(path):
    track=gaussian_filter1d(path,.92,axis=0)
    z=np.load(C/'height.npy',mmap_mode='r')
    u=((track[:,0]+4000.)/2.5-.5).astype('float32')
    v=((5040.-track[:,1])/2.5-.5).astype('float32')
    hz=cv.remap(z,u,v,cv.INTER_LINEAR).ravel().astype('float32')/16.+768.
    track[:,2]=track[:,2]*.34+hz*.66
    return track
def projected(e,pilot,b):
    cam=e.camera(b)
    s=min(24649.9999,max(0.,cam.distance))
    k=2*int(s/2.)
    loc=pilot[k]+(pilot[k+2]-pilot[k])*((s-k)*.5)
    loc[2]+=max(.29,.00022*np.linalg.norm(loc-cam.eye))
    uv=cam.project(loc)
    if getattr(e,'locked',False):
        from matchcuts import alignment
        uv+=alignment(b)
    r=13.35+3.45*smooth(b,63.,70.)+1.84*smooth(b,76.,81.9)
    if b>=70. and getattr(e,'variation',0)!=0:
        r+=2.86*smooth(b,78.,81.42)-1.21*smooth(b,83.,85.2)
        r*=1.+.14*np.sin(np.pi*smooth(b,81.93,82.48))
    if b<50.:
        pose,scene,touch,expand,open_,zoom,dot=deviceCut(b)
        from bridge import aperture
        app=aperture(pose,uv,open_,zoom,3 if getattr(e,'variation',0)!=0 else 0)
        rel=(uv-[960.,540.])*.80/zoom-app.shift
        uv=pose.project([200.+rel[0],432.+rel[1],0.])
        r=13.35*max(.60,min(1.18,zoom/(.80*pose.zoom)))**.58*pose.zoom*.8/zoom
    return uv,r
def detect(image,point,r):
    h,w=image.shape[:2]
    x,y=point
    rad=2.1*r
    x0=max(0,int(np.floor(x-rad)))
    y0=max(0,int(np.floor(y-rad)))
    x1=min(w,int(np.ceil(x+rad)))
    y1=min(h,int(np.ceil(y+rad)))
    if x0>=x1 or y0>=y1:return np.array([0.,0.]),0.,99.
    crop=image[y0:y1,x0:x1,:]
    blue,green,red=np.moveaxis(crop.astype('float32'),2,0)
    score=np.maximum(0.,np.minimum(np.minimum(blue-green-23.,blue-red-58.),blue-138.))
    scores=score.sum()
    if scores<.0001:return np.array([0.,0.]),0.,99.
    yx=np.indices(score.shape)
    centroid=np.array([(yx[1]*score).sum(),(yx[0]*score).sum()])/scores+[x0+.5,y0+.5]
    strength=scores/max(.01,r*r*70.)
    return centroid,strength,float(np.linalg.norm(centroid-point)/r)
def audit(video,variant=7):
    budget(ROOT)
    from crest import dry
    data=dry()
    data.use(variant)
    data.locked=variant!=0 and video.stem not in {'strava-v3c','strava-v3d','strava-v3e','strava-v3f'}
    track=pilot_track(data.route)
    analyze(data,70.,82.,False)
    cap=cv.VideoCapture(str(video),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    if not cap.isOpened():raise IOError(video)
    w=round(cap.get(cv.CAP_PROP_FRAME_WIDTH))
    first=round((37.88 if variant==0 else 36.22)*BEAT*FPS)
    end=round(81.93*BEAT*FPS)
    cap.set(cv.CAP_PROP_POS_FRAMES,first)
    rows=[]
    for i in range(first,end):
        budget(ROOT)
        ok,im=cap.read()
        if not ok:raise RuntimeError('Decode stopped at '+str(i))
        b=clock_time(i)[0]/BEAT
        if 66.<=b<70.:continue
        point,r=projected(data,track,b)
        scaled=point*w/1920.
        radius=r*w/1920.
        measured,strength,shift=detect(im,scaled,radius)
        rows.append([i,b,*point,*measured*(1920./w),r,strength,shift])
    cap.release()
    result=np.array(rows)
    analysis={}
    for lower,upper in ((36.12,37.86),(37.86,47.),(47.,50.),(50.,57.),(57.,62.),(62.,66.),(70.,82.)):
        seg=result[(result[:,1]>=lower)&(result[:,1]<upper)]
        if not len(seg):continue
        confidence=seg[:,7]
        distance=seg[:,8]
        dark=seg[confidence<.025]
        spatial=np.linalg.norm(np.diff(seg[:,2:4],axis=0),axis=1)
        summary=dict(count=len(seg),missing=dark[:,0].astype(int).tolist(),
                     shift_ratio_p95=round(float(np.percentile(distance,95)),3),
                     shift_ratio_max=round(float(distance.max()),3),
                     min_confidence=round(float(confidence.min()),3),
                     max_px_per_frame=round(float(spatial.max()),2),
                     worst_frame=int(seg[distance.argmax(),0]))
        analysis[str(lower)]=summary
        print(lower,upper,{**summary,'missing':len(summary['missing'])})
    path=ROOT/'review'/(video.stem+'-marker')
    np.savetxt(str(path)+'.csv',result,fmt='%.5f',delimiter=',',header='frame,beat,expected_x,expected_y,decoded_x,decoded_y,radius,strength,shift_radii',comments='')
    Path(str(path)+'.json').write_text(json.dumps(analysis,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('video',nargs='?',default='review/strava-v2b.mp4')
    p.add_argument('--variant',type=int,default=None)
    args=p.parse_args()
    legacy=args.video.endswith(('strava-v2.mp4','strava-v2b.mp4'))
    audit(ROOT/args.video,(0 if legacy else 7) if args.variant is None else args.variant)
