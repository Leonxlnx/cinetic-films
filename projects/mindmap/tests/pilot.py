"""Short native handoffs, camera timing, and a real mux round trip.

The soundtrack is the opening of the score solely for the duration test.
The pilot is a sequence of cuts for inspection, not an editorial preview.
"""
from pathlib import Path
import sys,time,argparse,json
sys.path.insert(0,str(Path(__file__).parents[1]))
import master
from camera import *

# One or more short spans per native storage interval, in groups of three.
SAMPLES=(
    ((0,3),(54,3),(76,3),(126,3),(142,21),(229,3),(278,3),(330,3)),
    ((427,3),(587,3),(709,3),(732,3),(763,6),(797,3),(896,3),(928,3)),
    ((938,3),(1029,3),(1157,3),(1181,3),(1208,6),(1231,3),(1264,3),(1274,3),(1282,3),(1384,3)),
    ((1438,3),(1469,3),(1594,3),(1645,3),(1771,6),(1795,6)),
    ((1859,3),(1880,6),(1908,3),(1941,3),(1971,3)),
    ((1982,3),(2019,6),(2043,6),(2113,6),(2183,3),(2228,3),(2288,3)),
    ((2311,6),(2327,3),(2347,3),(2381,3),(2396,3),(2416,3),(2468,3),(2501,3),(2552,3),(2727,3)))
def stage_check(out,short=False):
    mode=Native()
    plan=[]
    start=time.monotonic()
    runs=[]
    shots=[]
    paths=[]
    for i,spans in enumerate(SAMPLES,1):
        a,b=master.bounds(i)
        target=out/f'part{i:02}.mp4'
        paths.append(target)
        pipe=encode(target,**AVC)
        counts=0;total=0
        record=[]
        try:
            for j,(f0,n) in enumerate(spans):
                if short:n=3
                if short and j%2==1 and n==3:continue
                t0=time.monotonic()
                take=[]
                for f in range(f0,f0+n):
                    guard.budget(out,10)
                    assert a<=f<b,(i,f,a,b)
                    k,_=exposure(f)
                    total+=k;counts+=1;take.append(k)
                    raw=mode.frame(f)
                    pipe.stdin.write(raw)
                    plan.append(f)
                    if f==f0+n//2 or 142<=f<=162:
                        frame=np.frombuffer(raw,'u1').reshape(1080,1920,3)
                        name=f'gate-{f}.png'
                        cv.imwrite(str(out/name),frame[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,1])
                        shots.append((len(plan)-1,f,name))
                record.append(dict(frame=f0,counts=take,seconds=round(time.monotonic()-t0,4)))
        finally:
            pipe.stdin.close()
            if pipe.wait():raise OSError('native pilot encoder')
        master.check(target,counts,width=AVC['width'])
        work=sum(exposure(f)[0] for f in range(a,b))
        seconds=sum(k['seconds'] for k in record)
        estimate=round(seconds*work/total,2)
        runs.append(dict(piece=i,frames=counts,exposures=total,elapsed=round(seconds,2),projected=estimate,spans=record))
        print('Native panel',i,counts,'frames active estimate',estimate,'elapsed',round(time.monotonic()-start,1),flush=True)
    stats=master.mux(out,paths,master.checked_audio(C/'master'),out/'sample.mp4',len(plan),AVC['width'],True)
    result=dict(groups=runs,frames=plan,references=shots,settings=AVC,roundtrip=stats,
                active_seconds=round(time.monotonic()-start,3),projected_seconds=round(sum(x['projected'] for x in runs),2))
    master.write(out/'timing.json',result)
    print('Illustrative runtime in seconds',result['projected_seconds'],flush=True)
    return result
def compare(out,report):
    first={i:(f,name) for i,f,name in report['references']}
    sheet=[];film=[];measures=[]
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','1',
         '-i',str(out/'sample.mp4'),'-an','-vf','scale=1920:1080:in_color_matrix=bt709:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24',
         '-threads:v','1','-fps_mode','passthrough','-f','rawvideo','-']
    pipe=sp.Popen(cmd,stdout=sp.PIPE)
    for i,frame in enumerate(report['frames']):
        guard.budget(out,10)
        raw=pipe.stdout.read(1920*1080*3)
        pic=np.frombuffer(raw,'u1').reshape(1080,1920,3)
        if i not in first:continue
        f,name=first[i]
        assert f==frame
        if f==2728:
            import lockup
            lockup.check(out,pic)
        source=cv.imread(str(out/name))
        small=cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)
        original=cv.resize(source,(384,216),interpolation=cv.INTER_AREA)
        if 142<=f<=162:
            film.append((f,original,small))
        else:
            sheet.append(small)
        error=cv.absdiff(small,original)
        full_error=cv.absdiff(pic,source)
        ydiff=np.dot(pic.astype('f')-source,np.array([.0722,.7152,.2126],'f'))
        measures.append(dict(frame=f,phone_mae=round(float(error.mean()),4),rgb_mae=round(float(full_error.mean()),4),
                          y_psnr=round(float(10*np.log10(255.**2/(1.e-6+np.mean(ydiff*ydiff)))),3)))
    if pipe.stdout.read(1) or pipe.wait():raise OSError('decode count')
    def montage(ims,n,path):
        if not ims:return
        while len(ims)%n:ims.append(ims[0]*0)
        cv.imwrite(str(path),np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)]),[cv.IMWRITE_PNG_COMPRESSION,1])
    montage(sheet,4,out/'overview.png')
    montage([x for f,a,b in film if f%2==0 for x in (a,b)],4,out/'mobile.png')
    delta=[]
    for (f1,a1,b1),(f2,a2,b2) in zip(film,film[1:]):
        if f2!=f1+1:continue
        y=(b2.astype('f')-b1)-(a2.astype('f')-a1)
        delta.append(dict(frame=f2,codec_temporal_mae=round(float(np.abs(y).mean()),4),p99=round(float(np.percentile(abs(y),99)),3)))
    master.write(out/'compression.json',dict(measures=measures,temporal=delta))
    if len(film)>16:
        import motion
        motion.lens({f:a for f,a,b in film},out,'raw-turn')
        motion.lens({f:b for f,a,b in film},out,'codec-turn')
    print('Worst MAE at 384',max(measures,key=lambda v:v['phone_mae']),flush=True)
    print('Worst original luma',min(measures,key=lambda v:v['y_psnr']),flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--tag',default='pilot')
    args.add_argument('--read',action='store_true')
    args.add_argument('--short',action='store_true')
    opt=args.parse_args()
    out=C/opt.tag
    out.mkdir(exist_ok=True)
    report=master.read(out/'timing.json') if opt.read else stage_check(out,opt.short)
    compare(out,report)

