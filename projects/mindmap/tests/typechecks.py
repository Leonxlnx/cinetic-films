"""Quick checks on the two small typographic judgements in the film."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import notebook as ui
from glyph import *
labels=(
    ('Inside a pixel','Mixing light','The viewing distance'),
    ('Inside a pixel','Mixing light','Distance'),
    ('Inside a pixel','Mixing light','Viewing distance'),
    ('Subpixels','Mixing light','Viewing distance'),
    ('RGB pixels','Mixing light','Distance'),
    ('Pixels','Light','Distance'),
)
def names():
    orig=ui.SOURCE
    examples=[]
    for texts in labels:
        ui.SOURCE=texts
        p,c=ui.page(1920,1080,.5,0xD6E4FB)
        c.translate(960,540)
        c.scale(4.26,4.26)
        c.translate(-198.5,-218)
        g.rr(c,0.,0.,397.,990.,19.,0xffffff)
        ui.sources(c)
        pic=ui.result(p)[:,:,:3][:,:,::-1]
        examples.append(cv.resize(pic,(384,216),interpolation=cv.INTER_AREA))
    ui.SOURCE=orig
    board=np.vstack([np.hstack(examples[i:i+2]) for i in range(0,len(examples),2)])
    cv.imwrite(str(F/'sources.png'),board,[cv.IMWRITE_PNG_COMPRESSION,1])
def lettering():
    # Keep the contour points, color and actual original coverage. Evaluate
    # edge interpolation and neutralization of the launch background only.
    rgb=cv.imread(str(ROOT/'refs/first-hero.png'),cv.IMREAD_COLOR)[331:400,387:914].astype('f')
    luma=rgb.mean(axis=2)
    high=np.clip((luma-228.)/20.,0.,1.)
    paper=high*high*(3.-2.*high)
    cleared=np.rint(rgb+(255.-rgb)*paper[:,:,None]).astype('uint8')
    samples=[]
    for mode in (cv.INTER_LINEAR,cv.INTER_CUBIC,cv.INTER_LANCZOS4):
        up=cv.resize(cleared,None,fx=4,fy=4,interpolation=mode)
        # One native pixel approximated as a 3x3 area integral.
        large=cv.resize(up,(3330,436),interpolation=cv.INTER_LINEAR)
        small=cv.resize(large,(1110,145),interpolation=cv.INTER_AREA)
        samples.append(small)
        print(mode,np.round((255.-small.mean((0,1))),4),np.std(small),flush=True)
    cv.imwrite(str(F/'identity.png'),np.vstack(samples))
def metrics():
    checks=[
        ('Mind Maps',565,-.011,132.,144),
        ('Red',643,-.006,87.,None),
        ('green',643,-.006,87.,None),
        ('Yellow',410,-.003,32.,None),
        ('RGB screens',410,-.003,32.,None)]
    for s,w,ls,z,opt in checks:
        q,l,m=shape(s,w,ls,opt=opt)
        bounds=q.computeTightBounds()
        shift=.35 if opt else .341
        rect=[(bounds.left()/m-l*.5)*z,(bounds.top()/m+shift)*z,(bounds.right()/m-l*.5)*z,(bounds.bottom()/m+shift)*z]
        print(s,'advance',round(l*z,1),'letter bounds',np.round(rect,3),flush=True)
if __name__=='__main__':
    names();lettering();metrics()
