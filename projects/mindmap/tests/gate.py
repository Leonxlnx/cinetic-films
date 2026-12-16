"""Sanity check for the two cuts made entirely inside type.

Coordinates are local to the 1920 by 1080 optical image, with the origin
at its center. A continuous yellow rectangle must underlie every shutter
at beat 46.65. At beat 54.2 the old stems and the new panels must be the
same visible ink. Neither transition uses a dissolve to cover misalignment.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from glyph import *
def runs(mask):
    return np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)
def examine():
    m=plate('yellow',885,.009,92,8)
    x=(np.arange(m.shape[1])+.5-m.shape[1]*.5)/1.615
    y=(np.arange(m.shape[0])+.5-m.shape[0]*.5)/1.615
    bright=m>=128
    ycut=abs(y+24.)<22.5+1
    xcut=abs(x-126.)<40+1
    line=runs(np.all(bright[ycut,:],axis=0))
    section=[(x[l],x[r-1]) for l,r in line if x[l]<126<x[r]]
    visible=runs(bright.any(0))
    print('letter limits:',np.round([[x[l],x[r-1]] for l,r in visible],2))
    print('complete ink behind x=86 .. 166 and y=-46.5 .. -1.5:',section)
    whole=m[np.ix_(ycut,xcut)]
    print('aperture safety', whole.shape, whole.min(), int(np.sum(whole<255)))
    # Wording excludes the interval -211 .. 63. The only foreground
    # inside it should be the two vertical strokes.
    left=abs(x+143.96)<=66
    right=abs(x+4.98)<=66
    keep=(x<-211.)|(x>63.)
    cells=left|right
    lost=~cells&~keep
    print('overlap',np.sum(keep&cells),'missing ink',int(np.count_nonzero(m[:,lost])))
    for label,select in [('first',left),('second',right)]:
        rows,cols=np.nonzero(bright[:,select])
        yy=y[rows];xx=x[select][cols]
        print(label,'x',np.round([xx.min(),xx.mean(),xx.max()],2),'y',np.round([yy.min(),yy.mean(),yy.max()],2))
    print('escape',int(np.count_nonzero(m[:,cells][abs(y+49.25)>202.])))
    assert np.min(whole)==255 and not np.any(m[:,lost])
    assert not np.any(m[:,cells][abs(y+49.25)>202.])
    return True
if __name__=='__main__':examine()
