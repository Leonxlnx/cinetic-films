"""Inspect both ends of each phrase on the calibrated positions before exposure."""
from proofs import *
from delivery import MASTER
from readingtrack import Readings,signal
from reader import ordinates
import replay
import gc

def check(tag):
    probe=Readings(MASTER)
    assert probe.enabled
    c=Canvas(W)
    a=Spectrum(c)
    page=[]
    reports=[]
    try:
        for i,row in enumerate(probe.rows):
            guard.budget(ROOT,10)
            span=[]
            for f in (row['readable'],row['read_until']-1):
                c.start(f)
                replay.show(c,a,f)
                viewed=c.image()
                result={}
                for w in (1920,390):
                    picture=viewed if w==W else viewed.resize((w,round(9*w/16)),Image.Resampling.LANCZOS)
                    y=ordinates(picture)*(219./255.)+16.
                    d=signal(y,probe.poses[f],probe.marks[i],probe.tones[i],w/W)
                    result[w]=[round(float(r),3) for r in d]
                    if w==390:
                        # Keep a generous amount of the background to see when
                        # a passing cut edge would approach the reading line.
                        target=int(round(probe.poses[f,1]*w/W))
                        top=max(0,min(picture.height-72,target-36))
                        page.append(picture.crop((0,top,w,top+72)))
                span.append(dict(f=f,levels=result))
            print(row['role'],[(r['f'],*[r['levels'][w][0] for w in (W,390)]) for r in span])
            reports.append(dict(line=row['line'],timing=span))
        c.gpu()
        make_grid(page,2).save('proof/'+tag+'.png',compress_level=2)
        exportjson('test/'+tag+'.json',reports)
    finally:
        c.release()

def release(tag='thresholds'):
    import plancheck,readingtrack
    plancheck.actual('release')
    guard.budget(ROOT,10)
    readingtrack.prepare('release')
    gc.collect()
    check(tag)
    guard.budget(ROOT,10)
if __name__=='__main__':release(*sys.argv[1:])
