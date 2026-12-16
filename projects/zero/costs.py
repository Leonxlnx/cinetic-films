"""A small sparse CPU/GPU timing diagnostic. No clips or frame sequences."""
from pathlib import Path
import math,sys,io,time,pstats,cProfile,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from exposure import Camera,capture

def diagnose(tag,keys,width=1920,quality=3,level='native'):
    if len(keys)>9:raise ValueError('Keep sparse')
    guard.budget(P,10)
    r=Camera(width,quality,level)
    report=[]
    for k in keys:
        pr=cProfile.Profile()
        pre=time.monotonic()
        cpu=time.process_time()
        before=r.stage.vram_reads
        pr.enable()
        frame=r.draw(k)
        pr.disable()
        elapsed=time.monotonic()-pre
        consumed=time.process_time()-cpu
        assert frame.shape==(width*9//16,width,4)
        buf=io.StringIO()
        p=pstats.Stats(pr,stream=buf)
        p.sort_stats('tottime').print_stats(18)
        p.sort_stats('cumtime').print_stats(18)
        (P/'review'/f'{tag}-{k}.txt').write_text(buf.getvalue(),encoding='utf8')
        cv.imwrite(str(P/'review'/f'{tag}-{k}.jpg'),r.stage.photograph(),[cv.IMWRITE_JPEG_QUALITY,97])
        top=sorted([(j[2],i[2],j[1]) for i,j in p.stats.items()],reverse=True)[:6]
        print(k,'wall',round(elapsed,3),'cpu',round(consumed,3),'reads',r.stage.vram_reads-before,flush=True)
        for t,n,hits in top:print(f'  {t:.3f} {str(n)[:59]} ({hits})',flush=True)
        report.append(dict(frame=k,seconds=elapsed,cpu=consumed,top=top))
    r.close()
    (P/'review'/f'{tag}.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':diagnose(sys.argv[1],[int(i) for i in sys.argv[2].split(',')])
