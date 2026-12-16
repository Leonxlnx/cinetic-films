"""Scored visual proof. The public time values are native frame centres."""
from core import *
from mix import proof as music_proof
from guard import report
def command(w,h,sound,dest,n,crf=15):
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24',
         '-s:v',f'{w}x{h}','-r','60','-i','-']
    if sound:cmd.extend(['-threads','1','-i',str(sound),'-c:a','aac','-ac','2','-ar','48000','-b:a','256k'])
    else:cmd+=['-an']
    cmd+=['-filter_threads','2','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,setsar=1,format=yuv420p,setparams=field_mode=prog:range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
          '-c:v','libx264','-preset','fast','-threads','4','-g','120','-crf',str(crf),'-movflags','+faststart',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',
          '-t',f'{n/60.:.9f}',str(dest)]
    return cmd
def samples(t):
    if .16<t<1.17 or 1.77<t<2.31 or 2.45<t<3.12 or 3.76<t<4.96:return 7
    if 1.17<=t<=1.84 or 3.1<=t<3.8 or t>5.43:return 2
    return 4
def times(k,count,factor=1.,angle=171.):
    n=max(1,round(count*factor))
    low=0.
    if k>=255:low=4.25
    elif k>=141:low=2.35
    return [max(low,(k+(i+.5-.5*n)/n*angle/360.)/60.)for i in range(n)]
def render(o):
    start=clock()
    track=music_proof(o.key)
    dest=V/(o.key+'.mp4')
    stage=Stage(o.width,o.look)
    print('GPU',stage.gl.info['GL_RENDERER'],report(ROOT),flush=True)
    log=[]
    with sp.Popen(command(stage.w,stage.h,track,dest,480),stdin=sp.PIPE,cwd=ROOT) as p:
        for i in range(480):
            budget(ROOT)
            t=clock()
            poses=times(i,samples(i/60.),o.samples)
            rgb=stage.expose(poses)
            p.stdin.write(rgb.tobytes())
            log.append((i,len(poses),round(clock()-t,5)))
            if i%60==0:print(i,round((i+1)/(clock()-start),1),'fps',report(ROOT),flush=True)
        p.stdin.close()
        if p.wait()!=0:raise ValueError('Encode')
    elapsed=clock()-start
    (V/(o.key+'-timings.json')).write_text(json.dumps(dict(samples=log,seconds=elapsed,sha256=digest(dest))),encoding='utf8')
    print(dest,elapsed,'s',digest(dest),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=800)
    p.add_argument('--look',type=int,default=1)
    p.add_argument('--samples',type=float,default=1.)
    p.add_argument('--key',default='p1')
    render(p.parse_args())

