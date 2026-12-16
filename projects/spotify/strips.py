"""Proofing grids. Every image is evaluated from its original display frame."""
from common import *
import time
def sheet(scene,frames,prefix,cols=4,w=512,version=0,stills=False,**kwargs):
    h=w*9//16
    gap=5
    rows=(len(frames)+cols-1)//cols
    board=np.full(((h+25)*rows+gap,(w+gap)*cols+gap,3),38,np.uint8)
    start=time.perf_counter()
    for i,f in enumerate(frames):
        q0=time.perf_counter()
        c,arr=new_canvas(w,h)
        c.scale(w/1920,w/1920)
        scene(c,float(f),version=version,raster=max(768,w),**kwargs)
        x=i%cols*(w+gap)+gap;y=i//cols*(h+25)+gap
        board[y:y+h,x:x+w]=arr[:,:,:3]
        cv.putText(board,str(f),(x+8,y+h+14),cv.FONT_HERSHEY_SIMPLEX,.43,(228,228,228),1,cv.LINE_AA)
        if stills:write(f'review/{prefix}-{f}.jpg',arr,97)
        print(f'{f} {1000*(time.perf_counter()-q0):.0f} ms',flush=True)
    print(f'{time.perf_counter()-start:.1f} s',flush=True)
    write(f'review/{prefix}.jpg',board,97)
if __name__=='__main__':
    import splice
    sheet(splice.scene,[1434,1478,1517,1549,1575,1610,1657,1688,1716,1771,1772,1800,1820,1846,1855,1856,1865,1874,1883,1893,1906,1912,1913,1928,1941,1969,2019,2038],'splice-c',4,480)
