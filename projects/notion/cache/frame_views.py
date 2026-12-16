"""Visual study of the active phase-matched contact poses."""
from pathlib import Path
import math,sys,subprocess as sp
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import taro_revision
sys.modules['taro']=taro_revision
from finale_revision import *
from compare_review import framecode,save
if __name__=='__main__':
    s=Press(408)
    imgs=[]
    for b in (62.84,63.15,63.33,63.61,64.11,64.46,64.63,64.82,65.11,66.94,67.15,67.25,67.31,67.37,67.42,67.50):
        guard.budget(D)
        s.start();chase(s,b);s.expose()
        imgs.append(framecode(s.read()[:,:,::-1],f'{b:.2f} b'))
    s.release()
    save('locked-gait.png',imgs,4)

