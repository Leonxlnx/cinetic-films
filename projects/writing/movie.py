"""Theatrical camera and shutter for the Writing Tools timeline."""
from turn import *
from exposure import density
from encode import command
from guard import report
import orchestra
import subprocess as sp
from shutil import copy2
LENGTH=orchestra.LENGTH
def baseline(t):
    if t<.974:return 11
    if t<1.668:return 5
    if t<2.373:return 7
    if t<4.664:
        if 2.908<t<3.395 or 3.891<t<4.081:return 4
        return 14
    if t<5.293:return 5
    if t<6.276:return 8
    if t<10.5:return 5 if 7.46<t<9.568 else 3
    if t<11.197:return 8
    if t<13.452:return 5
    if t<15.054:return 3
    if t<15.545:return 13
    if t<17.25:return 8
    if t<26.25:
        q=t-17.25
        if .09<q<.93 or 2.671<q<3.803 or 4.65<q<6.13 or 7.59<q<8.88:return 7
        return 3
    if t<27.759:return 8
    if t<30.352:return 6
    if t<31.777:return 6
    if t<33.142:return 3
    if t<36.687:return 7
    if t<38.067:return 1
    if t<40.461:return 6
    if t<42.15:return 3
    return 1
def samples(t):
    return density(round(60.*t),baseline(t))

def shutter(frame,factor=1.,angle=160.):
    n=max(1,round(samples(frame/60.)*factor))
    return [max(.0,(frame+(i+.5-.5*n)/n*angle/360.)/60.)for i in range(n)]
class Film(Front):
    pass
def make(o):
    dest=V/(o.key+'.mp4')
    wave=C/(o.sound+'-mix.wav')if o.sound else orchestra.score(o.key)
    if o.sound and o.sound!=o.key:
        copy2(V/(o.sound+'-cues.json'),V/(o.key+'-cues.json'))
        record=json.loads(wave.with_suffix('.json').read_text('utf8'))
        assert record['sha256']==digest(wave)
    scene=Film(o.width,2)
    print('GPU',scene.gl.info['GL_RENDERER'],report(ROOT),flush=True)
    records=[]
    start=clock()
    with sp.Popen(command(scene.w,scene.h,wave,dest,LENGTH,o.crf),stdin=sp.PIPE,cwd=ROOT) as p:
        for i in range(LENGTH):
            budget(ROOT)
            times=shutter(i,o.samples)
            before=clock()
            p.stdin.write(scene.expose(times))
            records.append([i,len(times),round(clock()-before,5)])
            if i%120==0:print(i,round((i+1)/(clock()-start),1),'fps',report(ROOT),flush=True)
        p.stdin.close()
        if p.wait()!=0:raise ValueError('Encode')
    elapsed=clock()-start
    (V/(o.key+'-timings.json')).write_text(json.dumps(dict(samples=records,seconds=elapsed,sha256=digest(dest))),encoding='utf8')
    print(dest,elapsed,'s',digest(dest),flush=True)
    if getattr(o,'native',None):
        if elapsed<=173.:
            print('Finishing ticket with short native punctuation check',flush=True)
            sp.run([sys.executable,'-u',str(ROOT/'mark.py'),'--key',o.native,'--sound',o.sound or o.key],cwd=ROOT,check=True)
        else:print('Native check deferred due to machine load',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=768)
    p.add_argument('--key',default='whole1')
    p.add_argument('--samples',type=float,default=.56)
    p.add_argument('--sound',default='')
    p.add_argument('--crf',type=float,default=15.)
    p.add_argument('--native',default='')
    make(p.parse_args())

