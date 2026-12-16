"""Regenerate the small working route replay used to validate the filmed repair."""
from inkline import *
import bay
import json
from pathlib import Path
import difflib,subprocess
D=P/'demo'
def proof():
    src=(D/'route.js').read_text(encoding='utf-8')
    previous=src.replace('  "Harbor",\n','')
    route=list(difflib.unified_diff(previous.splitlines(True),src.splitlines(True),fromfile='a/route.js',tofile='b/route.js'))
    tests=(D/'route.test.js').read_text(encoding='utf-8')
    test=list(difflib.unified_diff([],tests.splitlines(True),fromfile='/dev/null',tofile='b/route.test.js'))
    assert len(tests.splitlines())==12
    (P/'proof'/'repair.diff').write_text(''.join(route+test),encoding='utf-8')
    old=subprocess.run(['node','--input-type=module','-'],cwd=D,input=tests.replace('import { line2 } from "./route.js";',previous),
                    text=True,encoding='utf-8',capture_output=True,check=False)
    new=subprocess.run(['node','--test'],cwd=D,text=True,encoding='utf-8',capture_output=True,check=True)
    (P/'proof'/'before.tap').write_text(old.stdout,encoding='utf-8')
    (P/'proof'/'after.tap').write_text(new.stdout,encoding='utf-8')
    assert old.returncode and 'not ok 1 - Line 2 stops at Harbor' in old.stdout
    assert 'ok 1 - Line 2 stops at Harbor' in new.stdout
    assert '# pass 1' in new.stdout
    print('Old test correctly failed. Repaired replay output',new.stdout,flush=True)
def compose():
    guard.budget(P,10)
    detail={}
    for s,on in [('direct',0),('local',1)]:
        surface=sk.Surface(2880,1620);c=surface.getCanvas()
        c.scale(3.,3.);c.translate(480,270)
        bay.mapview(c,0,on,0,0,0,ui=0,show_train=False,name=0,spot=0)
        surface.makeImageSnapshot().save(str(D/(s+'.png')),sk.kPNG)
        route,ms,_=bay.measures(on)
        arr=[]
        for i in range(math.ceil(ms.getLength())+1):
            p=ms.getPosTan(i)[0]
            arr.append([round(p.x(),4),round(p.y(),4)])
        names={q:min(range(len(arr)),key=lambda i:(arr[i][0]-x)**2+(arr[i][1]-y)**2) for q,(x,y) in zip(bay.STOPS,[bay.WEST,bay.HARBOR,bay.EAST])}
        detail[s]=dict(path=arr,stations=names)
        guard.budget(P,10)
    (D/'distances.json').write_text(json.dumps(detail,separators=(',',':')),encoding='utf-8')
    for i,name in [(-1,'rear'),(0,'coach'),(1,'lead')]:
        surface=sk.Surface(240,192);c=surface.getCanvas();c.clear(0);c.scale(6.,6.);c.translate(20,16)
        bay.wagon(c,i)
        surface.makeImageSnapshot().save(str(D/(name+'.png')),sk.kPNG)
if __name__=='__main__':
    proof()
    if 'assets' in sys.argv:compose()
