from pick import *
from encode import command
from guard import report
import score,subprocess as sp
def shutter(i,k=1.):
    t=i/60.
    n=2
    if .11<t<.87 or 2.67<t<3.78 or 4.68<t<6.12 or 7.61<t<8.87:n=6
    m=max(1,round(n*k))
    return [(i+(u+.5-.5*m)/m*.46)/60. for u in range(m)]
def film(args):
    n=540
    dest=V/(args.key+'.mp4')
    stage=Pick(args.width,args.look)
    music=score.proof(args.key)
    print('GPU',stage.gl.info['GL_RENDERER'],report(ROOT),flush=True)
    records=[]
    start=clock()
    with sp.Popen(command(stage.w,stage.h,music,dest,n,15),stdin=sp.PIPE,cwd=ROOT) as p:
        for i in range(n):
            budget(ROOT)
            samples=shutter(i,args.shutter)
            before=clock()
            p.stdin.write(stage.expose(samples))
            records.append([i,len(samples),round(clock()-before,5)])
            if i%60==0:print(i,round((i+1)/(clock()-start),1),'fps',report(ROOT),flush=True)
        p.stdin.close()
        if p.wait()!=0:raise ValueError('Encode')
    elapsed=clock()-start
    (V/(args.key+'-timings.json')).write_text(json.dumps(dict(samples=records,seconds=elapsed,sha256=digest(dest))),encoding='utf8')
    print(dest,elapsed,'s',digest(dest),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=800)
    p.add_argument('--look',type=int,default=2)
    p.add_argument('--shutter',type=float,default=.75)
    p.add_argument('--key',default='lift1')
    film(p.parse_args())

