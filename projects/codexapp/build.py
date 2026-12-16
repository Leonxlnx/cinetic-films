"""Render one continuous, original 45-second 60 Hz Codex design on the active GPU.
Use the workspace queue and local rebuild instructions in README.
"""
from gate import Camera,FORMATS,schedule
from media import *
import argparse
COUNTER_SAMPLES=(0,17,45,131,207,249,317,359,397,470,545,575,619,646,659,676,708,753,
                 831,862,907,946,964,1012,1040,1117,1186,1268,1381,1420,1480,1543,1617,
                 1663,1746,1819,1862,1937,1981,2007,2050,2075,2109,2170,2211,2265,2304,
                 2360,2402,2440,2477,2503,2559,2598,2699)
def fingerprint(data):
    import numpy as np
    # Compute reference mean, luminance and independent, pre-encode hashes.
    a=np.frombuffer(data,dtype='u1').reshape(-1,3)
    pixels=a[::41].astype('f4')
    return dict(rgb_mean=[round(float(i),4)for i in pixels.mean(axis=0)],
                sha256=hashlib.sha256(data).hexdigest(),
                full_range=round(float(pixels.max()-pixels.min()),3))
def record(target,crf=None,preset=None):
    spec=FORMATS[target]
    path=H/(target+'.mp4')
    tmp=CACHE/(target+'.partial.mp4')
    log=V/(target+'-encode.log')
    assert spec.width in (960,1920)
    room()
    start=stamp()
    t0=time.perf_counter()
    audio=validate_stems()
    sources=dependencies()
    cmd=encode_cmd(spec,tmp,crf,preset)
    cam=Camera(spec)
    board={'source':sources,'digest':digest(sources),'start':start,'target':target,'timing':[],
           'camera':asdict(spec),'command':cmd,'markers':{},'stems':audio['stems']}
    save(V/(target+'-start.json'),board)
    print('project',target,'source',board['digest'][:15],start,flush=True)
    p=None
    last=None
    tick=time.perf_counter()
    with log.open('wb') as errors:
        p=subprocess.Popen(cmd,cwd=H,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
                           stderr=errors,bufsize=2**20)
        try:
            for f in range(POSITIONS):
                if f%30==0:room()
                # Exact hold from the final centered frame, after all optical motion has settled.
                # Every earlier frame has its own continuous-time exposures.
                if f<=2598:
                    rgb=cam.expose(f)
                    if f==2598:last=rgb
                else:rgb=last
                if len(rgb)!=spec.width*spec.size[1]*3:raise IOError('Invalid pixel count')
                if f in COUNTER_SAMPLES:board['markers'][str(f)]=fingerprint(rgb)
                p.stdin.write(rgb)
                if (f+1)%180==0 or f==2699:
                    now=time.perf_counter()
                    done=f+1
                    board['timing'].append([done,round(now-tick,3)])
                    tick=now
                    output=(f'{done:4d}/{POSITIONS}  elapsed {now-t0:6.1f}s  '
                            f'{done/(now-t0):5.2f} fps  GL {cam.memory/1e6:6.1f} MB')
                    print(output,flush=True)
            p.stdin.close()
            result=p.wait()
        except BaseException:
            if p.poll()is None:p.kill()
            p.wait()
            raise
        finally:
            board['gl_buffer_bytes']=cam.memory
            board['device']=cam.gl.info['GL_RENDERER']
            cam.finish()
    if result:
        print(log.read_text('utf8','replace')[-2400:])
        raise RuntimeError(f'Encoding failed with status {result}')
    if dependencies()!=sources:raise RuntimeError('Editorial inputs changed during this encode')
    board['encode_complete']=stamp()
    report=packet_summary(tmp,spec.size)
    board['clock']=report
    board['elapsed']=round(time.perf_counter()-t0,3)
    assert board['markers']['2598']['sha256']==board['markers']['2699']['sha256']
    save(V/(target+'-receipt.json'),board)
    tmp.replace(path)
    print('master path',here(path),report['sha256'],flush=True)
    return path
def check(target):
    from screen import inspect_movie
    inspect_movie(target)
def main():
    args=argparse.ArgumentParser()
    args.add_argument('target',choices=tuple(FORMATS))
    args.add_argument('--crf',type=float)
    args.add_argument('--preset',choices=['veryfast','faster','fast','medium'])
    args.add_argument('--check-only',action='store_true')
    args.add_argument('--encode-only',action='store_true')
    args.add_argument('--audit',action='store_true',help='Cross-check the private production receipts after inspection')
    p=args.parse_args()
    if not p.check_only:record(p.target,p.crf,p.preset)
    if not p.encode_only:
        check(p.target)
        if p.audit:
            from delivery import inspect_delivery
            inspect_delivery(p.target)
if __name__=='__main__':main()
