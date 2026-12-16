"""Verify the actual JavaScript interaction against the film's acoustic clock."""
from replay import *
from files import BEFORE,AFTER,PLAYER,COUNTS
import shutil
import shlex

def fixtures():
    assert len(PLAYER)==182
    assert len(BEFORE)==17
    assert COUNTS=='Added 28 lines, removed 1 line'
    assert len(AFTER)==44
    assert len(readjson('wave/record.json')['peaks'])==320
    expected=[dict(gesture='initial',at=(FIRST-1)/FPS,seconds=BEAT*3),
              dict(gesture='launch',at=seconds(64),seconds=BEAT*3)]
    def add(f,gesture):
        x,y=pointer(f)
        row=dict(frame=f,gesture=gesture,at=f/FPS,seconds=clock_at(f),x=x,y=y,
                 label=stamp(clock_at(f)),hover=stamp((x-160)/1600*BEAT*LENGTH))
        expected.append(row)
    for f in (1928,1947,1978,2020,hit(71),2077):add(f,'hover')
    add(DOWN,'grip')
    # Representative events from the gesture, not a stream of rendered frames.
    for f in (2100,2103,2107,2114,2118,2127,2132,2135,2141,2148,2155,2162,2166,2169):
        add(f,'drag')
    add(UP,'release')
    for f in (2175,2208,2236,2268,AGAIN):add(f,'hover')
    exportjson('test/player-events.json',expected)

def run():
    guard.budget(ROOT,10)
    exe=shutil.which('node')
    if not exe:raise RuntimeError('Node is needed for the example tests.')
    opts=dict(cwd=ROOT/'wave',text=True,encoding='utf-8',env=os.environ|{'UV_THREADPOOL_SIZE':'1'},
              stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    def capture(args,name):
        proc=subprocess.run([exe,'--v8-pool-size=1',*args],**opts)
        Path('test/'+name+'.txt').write_text(proc.stdout,encoding='utf8')
        print(proc.stdout)
        if proc.returncode:raise RuntimeError(f'{name} failed')
        return proc.stdout
    fixtures()
    package=readjson(ROOT/'wave/package.json')
    script=shlex.split(package['scripts']['test'])
    assert script==['node','--test','--test-reporter=spec','waveform.test.js']
    evidence=capture(script[1:],'node-spec')
    assert all(name in evidence for name in bounds.CASE)
    capture(['../player-check.mjs'],'event-receipt')
    guard.budget(ROOT,10)
    size()

if __name__=='__main__':run()

