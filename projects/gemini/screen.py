"""One full editorial pass. Use the shared serial queue to render the film."""
from sequence import Stage,frame,video_cmd,guard,Image,D
from timing import N,FPS
import reels
import argparse,sys,time,json,re
import subprocess as sp

def exposure(i,public):
    target=reels.taps(i)
    if target>8:return 6 if public else 3
    if public:return 4 if target==8 else 3 if target==6 else 2
    if target==8:return 3 if (147<=i<190 or 1621<=i<1650) else 2
    if target==6:return 2
    return 1
def run(args):
    name=args.name
    if not re.fullmatch('[a-zA-Z0-9_-]+',name):raise ValueError('Use a short name.')
    width=args.width
    if width%32:raise ValueError('Use a multiple of 32 for even 16 by 9 output.')
    if args.public and width<960:raise ValueError('A public review needs at least 960 pixels of width.')
    for folder in ('cache','prev','out'): (D/folder).mkdir(exist_ok=True)
    file=D/'prev'/f'{name}.mp4'
    if file.exists():raise RuntimeError('Keep the earlier assembly. Use a new name.')
    start=time.monotonic()
    mix=reels.validate_mix() if args.audio_ready else reels.mix()
    wav=D/'out'/mix['file']
    inputs=lambda:[reels.stream(i,width,args.crf)['inputs'] for i in range(len(reels.NAMES))]
    stamp=inputs()
    source=reels.digest(D/'screen.py')
    picture=D/'cache'/f'{name}-mute.mp4'
    tmp=D/'cache'/f'{name}.assembling.mp4'
    taps=[exposure(i,args.public) for i in range(N)]
    elapsed={}
    cmd=video_cmd(width,args.crf,picture)
    cmd[cmd.index('-preset')+1]='faster' if args.public else 'veryfast'
    print('Proof',name,width,N,sum(taps),'shutter samples',flush=True)
    stage=Stage(width)
    job=sp.Popen(cmd,stdin=sp.PIPE)
    previous=time.monotonic()
    try:
        for i,k in enumerate(taps):
            guard.budget(D)
            x=frame(stage,i,k)
            job.stdin.write(x)
            chapter=reels.take(i)
            if i+1==reels.TAKES[chapter+1]:
                mark=time.monotonic()
                elapsed[reels.NAMES[chapter]]=round(mark-previous,2)
                previous=mark
                print(i,reels.NAMES[chapter],round(mark-start,2),guard.report(D),flush=True)
            elif i%120==0:
                print(i,round(time.monotonic()-start,2),flush=True)
    finally:
        job.stdin.close()
        if job.wait():raise RuntimeError('Proof encoder stopped.')
    if stamp!=inputs() or reels.digest(D/'screen.py')!=source:
        raise RuntimeError('Picture source changed while exposing. Keep the silent version for diagnosis.')
    if reels.validate_mix()['sha256']!=mix['sha256']:raise RuntimeError('Mix changed while exposing.')
    sp.run(['ffmpeg','-v','error','-y','-filter_threads','2','-i',str(picture),'-i',str(wav),
            '-c:v','copy','-c:a','aac','-b:a','240k','-movflags','+faststart',
            '-metadata','title=The lineup · Google Gemini','-ar','48000','-threads','2',str(tmp)],check=True)
    streams=reels.inspect(tmp,width,N,True)
    tmp.replace(file)
    cues=reels.read(D/'out'/mix['cues'])
    reels.dump(file.with_name(name+'-cues.json'),cues)
    report=dict(file=file.name,sha256=reels.digest(file),bytes=file.stat().st_size,mix=mix,
                sequence=stamp,script=source,samples=taps,streams=streams,chapters=elapsed,
                elapsed=round(time.monotonic()-start,2),title='The lineup')
    reels.dump(file.with_suffix('.json'),report)
    print(file,report['elapsed'],report['bytes'],report['sha256'],flush=True)
    print(elapsed,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--width',type=int,default=672)
    p.add_argument('--crf',type=float,default=15.8)
    p.add_argument('--audio-ready',action='store_true')
    p.add_argument('--public',action='store_true')
    run(p.parse_args())

