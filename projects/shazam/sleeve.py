"""Render the final warm camera with a square vertical gate for our own sleeve."""
from stage import *
from rhythm import glazed
import argparse
COVER=C/'gatefold.npy'
def expose(n,width=1536,path=COVER):
    studio=Studio(width,square=True)
    s=studio
    s.start()
    for i in range(n):
        guard.budget(ROOT)
        shift=(i+.5)/n-.5
        b=7.+shift*.251/(FPS*BEAT)
        shot=glazed(s,b)
        s.sub(shot,1./n,(shift,.61803398875*(i+1)%1.-.5))
    pixels=np.frombuffer(s.blend.read(components=4,alignment=1,dtype='f2'),'f2').reshape(width,width,4)
    np.save(path,pixels)
    img=s.rgb(round(39*FPS*BEAT))
    cv.imwrite(str(F/'cover-capture.jpg'),img[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,96])
    print(path,width,n)
def texture(g):
    image=np.load(COVER)
    tex=raw(g,image)
    tex.repeat_x=False;tex.repeat_y=False
    return tex
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('-w',default=1536,type=int)
    args.add_argument('-n',default=8,type=int)
    a=args.parse_args()
    expose(a.n,a.w)

