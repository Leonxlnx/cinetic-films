"""Landscape artwork for the film, drawn with the poster type and live sphere."""
from argparse import ArgumentParser
from controls import select,cursor
from common import *
from poster import court_layers,shade
from render import Stage

def cover(g,b):
    # The long line and singles mark meet under the ball. Keep each corner of
    # the selection inside the blue field and clear of the italic letter T.
    c=g.c
    bg,stops,_=court_layers(0.)
    rr(c,0,0,1920,1080,i=bg)
    gradient(c,0,0,1920,1080,stops,(300,-120),(1450,1250))
    rr(c,-6,831,1932,22,i=CHALK)
    rr(c,1480,-6,22,845,i=CHALK)
    stamp(c,'OPEN',80,70,907,341,CHALK,-.015,.084)
    stamp(c,'COURT',54,428,974,347,CHALK,-.015,.084)
    txt(c,'Smart',78.,952.,105,CHALK,'Heavy',-.022,0)
    txt(c,'animate',406.,952.,105,CHALK,'Heavy',-.022,0)
    g.paper(0,0,1.)
    x,y,r=1467.,426.,342.
    shade(c,x,y,r)
    g.ball(x,y,r,ax=20.,ay=34.,az=-43.)
    select(g.fg,x,y,r,4.92,b)
    cursor(g.fg,x+123.,y+44.,2.34,b,angle=-13.)
    # Unaltered white wordmark. Its 600 x 224 visible area starts at
    # (212, 208) in the source SVG. Leave one mark height on every side.
    xf(g.fg,1840.,1000.,72./224.)
    g.fg.translate(-812,-432)
    identity('Figma Wordmark/Figma Wordmark (White)').render(g.fg)
    g.fg.restore()

def make(out,width=1920,vectors='gl'):
    if out.exists():raise FileExistsError(out)
    if out.suffix.lower() not in ('.jpg','.png'):raise ValueError('Choose a JPG or PNG destination.')
    guard.budget(ROOT)
    stage=Stage(width,2,vectors)
    try:
        data=stage.photo(cover,180/(FPS*B))
        rgb=np.frombuffer(data,np.uint8).reshape((stage.h,stage.w,3))
        flags=[cv.IMWRITE_JPEG_QUALITY,98,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444]
        if out.suffix.lower()=='.png':flags=[cv.IMWRITE_PNG_COMPRESSION,2]
        if not cv.imwrite(str(out),rgb[:,:,::-1],flags):raise IOError(out)
    finally:
        stage.close()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--vectors',choices=('gl','raster'),default='gl')
    a=p.parse_args()
    make(a.out,a.width,a.vectors)
