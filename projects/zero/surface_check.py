"""Sparse direct-versus-cached specimen checks and the offline browser test."""
from pathlib import Path
import math,sys,subprocess
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()

def frames(label):
    import cv2 as cv
    cv.setNumThreads(1)
    import numpy as np
    from boards import gallery
    samples={0:'brush',499:'brush',875:'mid1',2010:'end1',2192:'end1',2346:'end1',2418:'brush',2534:'brush'}
    count=len(samples)
    gallery(label,list(samples),1440,2,cached=True)
    for k,target in samples.items():
        path=Z/'review'/f'{target}-{k}.jpg'
        if not path.exists():continue
        cur=cv.imread(str(Z/'review'/f'{label}-{k}.jpg'))
        ref=cv.imread(str(path))
        gap=cv.absdiff(cur,ref)
        luma=cv.cvtColor(gap,cv.COLOR_BGR2GRAY)
        _,high,_,xy=cv.minMaxLoc(luma)
        print(k,'mean luma delta',round(cv.mean(luma)[0],3),'percent over 18',round(np.mean(luma>18.)*100.,3),'worst point',xy,high,flush=True)

if __name__=='__main__':
    guard.budget(Z,10)
    if len(sys.argv)>1 and sys.argv[1]=='atlas':
        frames('atlas')
    else:
        errors=[]
        for script,tag in [('surface_check','atlas'),('webtest','web4')]:
            guard.budget(Z,10)
            code=subprocess.call([sys.executable,'-B','-X','utf8',str(Z/(script+'.py')),tag])
            if code:errors.append((script,code))
        if errors:raise SystemExit(str(errors))
