"""Make a private 960 × 540 viewing copy from the verified native export.

Preserve the accepted picture through reduction, including all changes
made after the first rendering of the internal preview. The full local
verification suite also runs on this smaller encode before delivery.
"""
from render import *
import verify

class Viewing(Job):
    @property
    def cache(self):return BUILD/'screening'

def sample(src,job,a,b):
    name=f'f{a:04d}-{b:04d}'
    path=job.cache/(name+'.mp4')
    before=job.cache/(name+'.framecrc')
    n=b-a
    settings=chapter(job,a,b,path)
    tail=settings[settings.index('-fps_mode'):]
    vf=(f'[0:v]trim=end_frame={n},setpts=PTS-STARTPTS,'
        f'scale={job.width}:{job.height}:in_range=limited:out_range=limited:'
        'in_color_matrix=bt709:out_color_matrix=bt709:flags=lanczos+accurate_rnd,'
        'format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:'
        'color_trc=bt709:colorspace=bt709,split=2[unit][small]')
    args=verify.decode_cmd(src,a)+['-filter_complex',vf,
        '-map','[unit]','-frames:v',str(n),'-fps_mode','passthrough',
        '-threads:v','1','-f','framecrc',str(before),
        '-map','[small]','-frames:v',str(n),*tail]
    t=time.perf_counter()
    sp.run(args,check=True)
    ref=verify.read_crc(before.read_text('ascii'))
    assert len(ref)==n
    assert all(r['pts']==i and r['duration']==1 and r['bytes']==job.width*job.height*3//2 for i,r in enumerate(ref))
    v=verify_video(probe(path),job,n)
    info=dict(a=a,b=b,source_crc32=[q['crc'] for q in ref],sha256=digest(path),
              avcc=v['extradata_hash'],bytes=path.stat().st_size,
              encode_seconds=round(time.perf_counter()-t,3))
    print(path.name,info['encode_seconds'],flush=True)
    return path,info

def payload(path):
    out=sp.check_output(FF+['-threads','1','-i',str(path),'-map','0:a:0',
                            '-c:a','copy','-f','streamhash','-hash','sha256','-'],encoding='ascii')
    return out.strip().split('=')[-1]

def print_viewing():
    minutes=preflight()
    started=stamp()
    src=JOBS['native']
    base=JOBS['preview']
    record=json.loads((PROOF/'native-verified.json').read_text('utf-8'))
    assert record['sha256']==digest(src.output)
    job=Viewing(base.name,base.width,base.quality,base.points,BUILD/'screening'/base.output.name)
    job.cache.mkdir(exist_ok=True)
    pieces=[]
    for a,b in job.entries:
        guard.budget(ROOT,10)
        pieces.append(sample(src,job,a,b))
    mux(job,pieces)
    assert record['sha256']==digest(src.output)
    assert payload(src.output)==payload(job.output)
    report=dict(file=job.output.name,started=started,finished=stamp(),design_minutes=minutes,
                points=job.points,bytes=job.output.stat().st_size,sha256=digest(job.output),
                source={src.output.name:record['sha256'],'review_copy.py':digest(ROOT/'review_copy.py')},
                mix=digest(MIX),chapters=[row for path,row in pieces])
    verify.verify(job,report)
    job.output.replace(base.output)
    dump(PROOF/'preview-production.json',report)
    print(base.output.name,report['bytes'],report['sha256'],flush=True)

if __name__=='__main__':print_viewing()

