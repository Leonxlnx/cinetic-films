"""Absolute-time renderer. The same view and shutter are available for any frame interval."""
from show import *
import score
import proof
def samples(t):
    if t<7.436:
        if 1.429<t<2.113 or 3.346<t<3.913:return 13
        if t<.394 or 1.361<t<2.179 or 3.273<t<3.989 or 5.031<t<5.998 or 6.773<t<7.306:return 8
        if 1.12<t<1.38 or 3.002<t<3.289 or 4.77<t<5.064 or 6.21<t<6.719:return 5
        return 3
    if 16.11<t<17.77 or 18.782<t<20.1 or 21.03<t<21.91:return 6
    if 21.91<t<25.:return 7 if 23.45<t<24.5 or 24.63<t<24.94 else 4
    if 28.063<t<28.811:return 4
    if 25.<=t<33.:return proof.samples(t-25.)
    if 11.02<t<11.63 or 12.52<t<13.063 or 14.65<t<15.21 or t>15.99 and t<16.62:return 7
    if 7.93<t<8.62 or 9.02<t<9.6 or 9.87<t<10.36 or 13.41<t<14.1:return 5
    if 41.673<t<42.45:return 7
    if 33.42<t<34.24 or 35.36<t<35.97:return 5
    if 35.97<=t<37.214 or 38.14<t<39.17 or 40.12<t<41.26:return 8
    return 3
def shutter(k,factor=1.,angle=171.):
    t=k/60.
    n=max(1,round(samples(t)*factor))
    low=-.5 if k not in [0,1500,1641,1755,1980] else 0.
    return [(k+max(low,(i+.5-.5*n)/n*angle/360.))/60. for i in range(n)]
def render(o):
    start=clock()
    track=None if o.silent else score.score(o.key,o.begin,o.end)
    dest=V/(o.key+'.mp4')
    stage=Show(o.width,4)
    stage.style=o.style
    stage.optical=getattr(o,'optical',7)
    stage.edition=getattr(o,'edition',0)
    stage.casing=getattr(o,'casing',1)
    stage.stock=getattr(o,'stock',5)
    stage.spark=getattr(o,'spark',1)
    print('GPU',stage.gl.info['GL_RENDERER'],report(ROOT),flush=True)
    log=[]
    total=o.end-o.begin
    with sp.Popen(proof.command(stage.w,stage.h,track,dest,total,o.crf),stdin=sp.PIPE,cwd=ROOT) as p:
        for i in range(o.begin,o.end):
            budget(ROOT)
            t=clock()
            poses=shutter(i,o.samples)
            rgb=stage.expose(poses)
            p.stdin.write(rgb.tobytes())
            log.append((i,len(poses),round(clock()-t,5)))
            if (i-o.begin)%60==0:print(i,round((i-o.begin+1)/(clock()-start),1),'fps',report(ROOT),flush=True)
        p.stdin.close()
        if p.wait()!=0:raise ValueError('Encode')
    elapsed=clock()-start
    (V/(o.key+'-timings.json')).write_text(json.dumps(dict(samples=log,seconds=elapsed,sha256=digest(dest))),encoding='utf8')
    print(dest,elapsed,'s',digest(dest),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=800)
    p.add_argument('--style',type=int,default=4)
    p.add_argument('--optical',type=int,default=7)
    p.add_argument('--casing',type=int,default=1)
    p.add_argument('--stock',type=int,default=5)
    p.add_argument('--spark',type=int,default=1)
    p.add_argument('--edition',type=int,default=0)
    p.add_argument('--samples',type=float,default=1.)
    p.add_argument('--key',default='d3')
    p.add_argument('--begin',type=int,default=438)
    p.add_argument('--end',type=int,default=969)
    p.add_argument('--crf',type=float,default=15.)
    p.add_argument('--silent',action='store_true')
    render(p.parse_args())
