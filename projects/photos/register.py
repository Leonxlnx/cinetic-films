"""Read film-plane coordinates and a few editorial framing tests for camera blocking."""
from optics import *
from plates import *
def framing():
    for k in (105,109,112):
        p=Camera(1344)
        p.clear()
        photo(p,k,0,0,1920,1080)
        p.save(ROOT/'proof'/f'view-{k}.jpg')
    p=Camera(1280)
    p.clear()
    src=original(105)
    a=src.toarray()
    print(a.shape,a.dtype)
    for y in range(120,1650,20):
        lane=a[y,1600:3000,:3].mean(axis=-1)
        ix=np.nonzero(lane<115)[0]
        if len(ix):print(y,ix[0]+1600,ix[-1]+1600,len(ix))
    print('corners',a[0,0],a[300,2100])
    # Original 1:1 inspection of the critical lower stitch.
    p.c.drawImageRect(src,R(1670,846,1280,720),R(0,0,1920,1080))
    p.save(ROOT/'proof'/'lower-105.png')
if __name__=='__main__':framing()
