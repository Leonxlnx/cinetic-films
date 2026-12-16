"""Follow the blue point before and after each hard cut over the bends."""
from inspection import *
from matchcuts import load as coordinates
from pilot_audit import detect,pilot_track,projected
def grid(cells):
    return np.vstack([np.hstack(cells[i:i+4]) for i in range(0,len(cells),4)])
def moving(paths,out):
    videos=[V/(p+'.mp4') for p in paths]
    crops=[]
    whole=[]
    report=[]
    for cut in (1555,1691):
        for key,video in zip(paths,videos):
            p=coordinates(V/(key+'-marker.csv'))
            w,h,n=metadata(video)
            for k,frame in decode(video,cut-2,cut+2):
                pct=w/1920.
                old=p[k]
                marker=np.array([old.real,old.imag])*pct
                found,power,err=detect(frame[:,:,::-1],marker,r=13.35*pct)
                report.append((cut,key,k,*found/pct,err))
                target=np.array([927.,620.])*pct
                box=centerCrop(frame,target,round(244*pct)*2,round(165*pct)*2)
                tile=cv.resize(box,(244,165),interpolation=cv.INTER_AREA if pct>=.5 else cv.INTER_LINEAR)
                caption=f'{key.replace("strava-","")}    {k}'
                crops.append(np.vstack([bar(244,caption),tile]))
                tile=cv.resize(frame,(320,180),interpolation=cv.INTER_AREA)
                whole.append(np.vstack([bar(320,caption),tile]))
            a,b=report[-3],report[-2]
            print(key,cut,'measured shift',round(float(np.linalg.norm(np.asarray(a[3:5])-b[3:5])),2))
    save(grid(crops),out.with_name(out.stem+'-points.png'))
    save(grid(whole),out.with_suffix('.jpg'))
    out.with_suffix('.json').write_text(json.dumps(report,indent=2),'utf8')
def stills():
    from fast import Fast
    from alps import Alps
    from sequence import BEAT,smooth
    from dataclasses import replace
    from render import clock_time
    a=Alps(576,n=417)
    e=Fast.__new__(Fast)
    e.makeRoute(a.track)
    e.phone_horizon=True
    e.use(7)
    crops=[]
    for cut in (1555,1691):
        for version in ('A','B'):
            for k in (cut-2,cut-1,cut,cut+1):
                budget(ROOT)
                t=clock_time(k)[0]
                b=t/BEAT
                cam=e.camera(b)
                cam.locator=13.35
                if version=='A':cam.frame_crop=(0.,0.,1.)
                frame=a.frame(cam,t)
                tile=centerCrop(frame,[278.,186.],216,152)
                crops.append(np.vstack([bar(216,version+'    '+str(k)),tile]))
    save(grid(crops),V/'cut-test.png')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--stills',action='store_true')
    p.add_argument('--keys',nargs='+',default=['strava-v3e','strava-v3g'])
    o=p.parse_args()
    if o.stills:stills()
    else:moving(o.keys,V/'cut-comparison')

