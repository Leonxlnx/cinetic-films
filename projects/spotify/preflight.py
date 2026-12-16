"""A short native sample at the heaviest landmarks, encoded with the intended settings.

Pictures and score in this discontinuous sample are not in sync. The sample tests
raster quality, final chapter assembly, credit fidelity and the container clock.
"""
from common import *
import render,edition,verify_master as verify
import time, subprocess as sp
WORK=H/'review'/'native-test'
CASES=(
    ((52,12,56),(219,12,225),(264,6,267)),
    ((299,12,303),(416,12,422)),
    ((587,12,591),(630,6,632)),
    ((745,12,747),(763,6,766),(779,6,783)),
    ((911,24,928),(1119,12,1125)),
    ((1344,12,1350),(1433,12,1434),(1572,12,1575)),
    ((1830,12,1834),),
    ((1880,6,1883),),
    ((1913,6,1915),(2017,18,2025)),
    ((2080,12,2081),(2188,12,2194)),
    ((2392,12,2398),(2548,6,2550)),
    ((2561,12,2568),)
)
def measure(path):
    sizes=verify.probe(path,'-select_streams','v:0','-show_entries','packet=pts,size,flags')['packets']
    return sorted(((int(p['pts']),int(p['size']),'K' in p['flags']) for p in sizes),key=lambda p:p[0])
def rate(sample):
    return int(round(sum(sample)/len(sample))) if sample else 0
def frame_score(n,got,master):
    # Compare against a copy of the exact pre-encode BGR, including shutter.
    a,b=[cv.cvtColor(x,cv.COLOR_BGR2GRAY) for x in (master,got)]
    e=cv.absdiff(a,b)
    strong=cv.Canny(a,40,90)>0
    q=dict(frame=n,psnr=round(cv.PSNR(a,b),2),rgb_psnr=round(cv.PSNR(master,got),2),
           mean_delta=round(float(e.mean()),3),strong_edge_error=round(float(e[strong].mean()),2) if strong.any() else 0,
           pct_over_6=round(float(100*np.mean(e>6)),3))
    return q
def paint(b,index,tests,offset):
    path=WORK/(edition.NAMES[index]+'.mp4')
    cmd=render.command(path,b,0,1,None,edition.CRF[index],'medium')
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    targets={}
    frame_indices=[]
    t0=time.perf_counter()
    try:
        for start,count,key in tests:
            assert edition.TIMES[index]<=start<start+count<=edition.TIMES[index+1]
            for f in range(start,start+count):
                if len(frame_indices)%12==0:guard.budget(H,10)
                arr=render.getscene('film',b,f)
                if f==key:
                    v=arr[:,:,:3].copy()
                    file=WORK/f'raw-{f:04}.bmp'
                    assert cv.imwrite(str(file),v)
                    targets[offset+len(frame_indices)]=f
                frame_indices.append(f)
                proc.stdin.write(memoryview(arr).cast('B'))
    finally:
        try:proc.stdin.close()
        finally:code=proc.wait()
    verify.need(code==0,'Native sample failed',index)
    pkts=measure(path)
    verify.need(len(pkts)==len(frame_indices),'Unexpected count',index,len(pkts))
    sustained=[n for i,(_,n,k) in enumerate(pkts) if i and not k and frame_indices[i]==frame_indices[i-1]+1]
    per_frame=rate(sustained)
    dt=round(time.perf_counter()-t0,2)
    chapter_frames=edition.TIMES[index+1]-edition.TIMES[index]
    rec=dict(name=edition.NAMES[index],crf=edition.CRF[index],elapsed=dt,
             frames=len(frame_indices),chapter_frames=chapter_frames,
             bytes=path.stat().st_size,i_bytes=rate([n for _,n,k in pkts if k]),
             p_and_b_bytes=per_frame,projected_mib=round(per_frame*chapter_frames/2**20,2))
    print(rec,flush=True)
    return path,rec,targets
def run():
    guard.budget(H,11)
    WORK.mkdir(exist_ok=True,parents=True)
    edition.verify_sources()
    b=render.Budget(1920,'native')
    parts=[];measurements=[];targets={};n=0
    for i,tests in enumerate(CASES):
        path,rec,keys=paint(b,i,tests,n)
        parts.append(path);measurements.append(rec)
        targets.update(keys)
        n+=rec['frames']
    print('Duration',n,n/60.,flush=True)
    p=WORK/'test.mp4'
    assert n%3==0 and edition.mux(parts,H/'review/mix.wav',p)==n
    info=verify.describe(p,n)
    scores=[]
    for f,decoded in verify.captures(p,sorted(targets)):
        n=targets[f]
        origin=WORK/f'raw-{n:04}.bmp'
        raw=cv.imread(str(origin))
        score=frame_score(n,decoded,raw)
        scores.append(score)
        print(score,flush=True)
        verify.jpg(WORK/f'decoded-{n:04}.jpg',decoded,98)
        origin.unlink()
    info['parts']=measurements;info['quality']=scores
    (WORK/'report.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf-8')
    print('Sustained data, extrapolated MiB',round(sum(q['projected_mib'] for q in measurements),1),flush=True)
    print('Full native chapter and assembly test passed',info['bytes'],info['sha256'],flush=True)
if __name__=='__main__':run()
