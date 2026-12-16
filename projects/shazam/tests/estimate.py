"""Estimate native costs, and retain true RGB frames alongside a native AVC excerpt."""
from pathlib import Path
import argparse,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from camera import *

# Each group supplies a start frame and number of contiguous frames.
TESTS=[[(3,5),(64,3),(133,3),(211,4)],[(235,4),(307,4),(402,3)],[(540,4),(657,3),(740,6)],
       [(779,4),(872,5),(951,6),(999,3)],[(1064,5),(1143,5),(1244,4)],
       [(1266,4),(1381,3),(1459,3)],[(1516,4),(1599,4),(1623,20),(1666,4)],
       [(1692,4),(1738,5)],[(1812,4),(1929,3),(1986,4),(2036,3)],
       [(2106,4),(2150,3),(2210,3),(2232,4)],[(2292,4),(2372,3),(2443,4),(2480,3),(2602,3)]]
def trial(tag='native-test',select=None):
    out=C/tag
    out.mkdir(exist_ok=True)
    s=Native()
    file=out/'pilot.mp4'
    proc=encode(file,**PARAM)
    index=[]
    ledger=[]
    try:
        for i,group in enumerate(TESTS):
            if select and i+1 not in select:continue
            base=time.perf_counter();samples=0;count=0
            rows=[]
            for first,length in group:
                start=time.perf_counter()
                for f in range(first,first+length):
                    guard.budget(ROOT)
                    n,sh=setting(f/(BEAT*FPS))
                    buf=s.frame(f)
                    samples+=n;count+=1
                    if f==first+length//2 or f in (1624,1626,1628,1631,1636,1641):
                        rgb=np.frombuffer(buf,np.uint8).reshape(1080,1920,3)[::-1,::,::-1]
                        cv.imwrite(str(out/f'{f}.png'),rgb,[cv.IMWRITE_PNG_COMPRESSION,1])
                    proc.stdin.write(buf)
                    index.append(f)
                rows.append(dict(start=first,count=length,seconds=round(time.perf_counter()-start,3)))
            end=time.perf_counter()
            span=CUTS[i+1]-CUTS[i]
            nframes=sum(setting(f/(BEAT*FPS))[0] for f in range(CUTS[i],CUTS[i+1]))
            project=(end-base)*nframes/samples
            print(f'Piece {i+1} {count} frames, {end-base:.2f}s at {count/(end-base):.1f} fps, projected {project:.1f}s',flush=True)
            ledger.append(dict(part=i+1,total_samples=nframes,test_samples=samples,count=count,
                         timings=rows,elapsed=round(end-base,3),estimate=round(project,2)))
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('encode')
    vals=dict(settings=PARAM,frames=index,timing=ledger,sample_total=len(index),bytes=file.stat().st_size)
    (out/'basis.json').write_text(json.dumps(vals,indent=2))
    print('Projected runtime',sum(r['estimate'] for r in ledger),'s',flush=True)
    print(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,pix_fmt,color_range,color_transfer,color_primaries,color_space,profile,nb_frames,duration,sample_aspect_ratio,field_order','-of','json',str(file)]).decode())
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--tag',default='native-test')
    args.add_argument('--part',nargs='*',type=int)
    a=args.parse_args()
    trial(a.tag,a.part)

