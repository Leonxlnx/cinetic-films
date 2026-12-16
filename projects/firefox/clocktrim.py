"""Re-expose the frames that contain the little player's visible timestamp.

The untouched part of the lift reel and the replacement section are decoded
as native 4:2:0 and joined losslessly. Every decoded frame must come back
with the same SHA-256 as its corresponding input. A complete build.py run
draws the latest player directly and does not need this intermediate edit.
"""
from master import *
from contextlib import contextmanager
import optics,level
FRAME_BYTES=W*H*3//2
RDATA=ROOT/'work'/'clock'
@contextmanager
def raw(path):
    command=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(path),'-an',
             '-fps_mode','passthrough','-pix_fmt','yuv420p','-threads','1','-f','rawvideo','-']
    proc=sp.Popen(command,stdout=sp.PIPE,bufsize=1<<20)
    try:
        yield proc.stdout
        if proc.stdout.read(1):raise RuntimeError('Additional frame data.')
        if proc.wait()!=0:raise RuntimeError('Failed lossless decode.')
    finally:
        proc.stdout.close()
        proc.wait()
def pull(stream):
    data=stream.read(FRAME_BYTES)
    if len(data)!=FRAME_BYTES:raise EOFError(f'Only {len(data)} bytes.')
    return data
def stitch(active,insert,destination,frames):
    start,a,b,stop=frames
    vf='setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    command=['ffmpeg','-nostdin','-v','error','-xerror','-y']+FEATURES+[
      '-f','rawvideo','-pix_fmt','yuv420p','-video_size','1920x1080','-framerate','60','-i','pipe:0',
      '-an','-vf',vf,'-fps_mode','passthrough']+LOSSLESS+COLOR+['-threads','2']+FAST+[str(destination)]
    writer=sp.Popen(command,stdin=sp.PIPE,bufsize=1<<20)
    expected_hash=[]
    altered=[]
    try:
        with raw(active) as source,raw(insert) as section:
            for n in range(start,stop):
                if n%60==0:guard.budget(ROOT,10)
                frame=pull(source)
                if a<=n<b:
                    chosen=pull(section)
                    if chosen!=frame:altered.append(n)
                else:chosen=frame
                expected_hash.append(hashlib.sha256(chosen).digest())
                writer.stdin.write(chosen)
    finally:
        writer.stdin.close()
        writer.wait()
    if writer.returncode:raise RuntimeError('Failed lossless write.')
    validate_stream(destination,stop-start)
    with raw(destination) as check:
        for index,h in enumerate(expected_hash):
            if hashlib.sha256(pull(check)).digest()!=h:raise RuntimeError(f'Mismatch at {index+start}.')
    return command,altered
def corrected():
    guard.budget(ROOT,10)
    RDATA.mkdir(exist_ok=True,parents=True)
    name='lift'
    source=expected(name)
    old=json.loads(source.with_suffix('.json').read_text('utf-8'))
    assert sha(source)==old['sha256']
    if all(old['revision'].get(file)==sha(ROOT/file) for file in ('lift.py','player.py')):
        print('Current player present',flush=True)
        return
    start,stop=REEL[name]
    a,b=403,476
    segment=RDATA/'clock-visible.mp4'
    if not segment.exists() or not segment.with_suffix('.json').exists():
        export('film',a,b,segment,1920,'master',native=True,validate=True)
    fresh=json.loads(segment.with_suffix('.json').read_text('utf-8'))
    assert all(fresh['revision'][file]==sha(ROOT/file) for file in ('lift.py','player.py'))
    assert fresh['sha256']==sha(segment)
    validate_stream(segment,b-a)
    target=temporary(source)
    stamp=now();tic=time.monotonic()
    command,changed=stitch(source,segment,target,(start,a,b,stop))
    elapsed=time.monotonic()-tic
    assert changed
    updated=dict(old)
    times=old['timings'][:a-start]+fresh['timings']+old['timings'][b-start:]
    assert len(times)==stop-start and all(f==start+i for i,(f,*_) in enumerate(times))
    revised=old['revision'].copy()
    revised['player.py']=fresh['revision']['player.py']
    revised['lift.py']=fresh['revision']['lift.py']
    # Preserve the two complete render receipts for this patch.
    settle(RDATA/'prior.json',old)
    receipt=dict(source_sha256=old['sha256'],insert_sha256=fresh['sha256'],first=a,last=b-1,changed=changed,
                 frame_sha256_verified=stop-start,unchanged_outside=stop-start-(b-a),started=stamp,
                 splice_wall_seconds=round(elapsed,2),completed=now())
    updated.update(dict(sha256=sha(target),bytes=target.stat().st_size,revision=revised,clock_revision=receipt,
                        command=command,timings=times,exposures=sum(t[1] for t in times),end=now(),
                        wall_seconds=round(old['wall_seconds']+fresh['wall_seconds']+elapsed,2)))
    target.replace(source)
    settle(source,updated)
    settle(RDATA/'receipt.json',receipt)
    print('Visible clock exposure verified',len(changed),'changed, from',min(changed),'to',max(changed),
          'and',receipt['unchanged_outside'],'untouched outside the splice.',flush=True)
if __name__=='__main__':
    corrected()
    level.drift()
    optics.rushes(0)
    if '--continue' in sys.argv:reels(TICKETS[1])
