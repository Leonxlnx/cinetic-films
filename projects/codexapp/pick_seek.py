from base import *
import subprocess
def source(name):return (H/name).read_text('utf-8-sig')
def write(name,value):(H/name).write_text(value,'utf8')
def update():
    old=source('live.py')
    if 'TRACE=' not in old:
        write('study/seek-start.test',old)
        path=source('live_seek.test').replace('TRACE=(0.,0.,0.)','TRACE=(134.,41.)')
        start=old.index('def enter(scene,')
        a=old.index('    a=coast(f,1081.,1107.)',start)
        b=old.index('    ink=active(f,1100.',a)
        new=old[:start]+path+'\n'+old[start:a]+'    x,y,z=seek(f,x,y)\n'+old[b:]
        new=new.replace('q.pointer(x,y,mix(83.,76.,a))','q.pointer(x,y,z)')
        assert new.count('x,y,z=seek(')==1
        write('live.py',new)
        path=source('pointer_paths.py')
        a=path.index('            a=coast(f,1081.,1107.)')
        b=path.index('        if 1183<=f',a)
        path=path[:a]+'            return Spot(f,*live.seek(f,x,y))\n'+path[b:]
        write('pointer_paths.py',path)
        q=source('pursue.py').replace("p=source('live.py')","p=source('study/seek-start.test')")
        write('pursue.py',q)
def run(*a):
    subprocess.run([sys.executable,'-B',str(H/a[0]),*a[1:]],check=True)
if __name__=='__main__':
    update()
    run('pointer_paths.py')
    trace=load(SEE/'pointer-paths.json')
    keep=[p for p in trace if 1108<=p['f']<=1183]
    assert len(keep)==76
    title=min(p['y']-582. for p in keep if p['f']<=1164)
    velocity=min(b['x']-a['x']for a,b in zip(keep,keep[1:]))
    print('clear title',title,'minimum forward movement',velocity,flush=True)
    assert title>21. and velocity>.0
    run('states.py','--target','final','--frames','1080','1109','1135','1157','1164','1171','1183','1197','1211','--key','seek-final','--width','390','--cols','3')
    run('registration.py','--key','ready')
