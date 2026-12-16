"""Calibrate screen light by the visible area of the physical stem."""
from render import *
from dailies import Strip
from register import REFERENCE
import cv2 as cv
cv.setNumThreads(2)

def test(film,folder):
    aim=film.register
    frames=[406,419,426,430,431]
    settings=[(REFERENCE,0.),(aim,0.),(aim,.49),(aim,.82),(aim,1.27)]
    panel=Strip('screen-key',range(len(settings)*len(frames)),278,len(frames),h=243)
    for i,(params,power) in enumerate(settings):
        film.register=params;film.panel=power
        for j,k in enumerate(frames):
            budget(HERE)
            a=film.frame(k/60.)
            h,w=a.shape[:2]
            x,y=int(w*.466),int(h*.216)
            crop=a[:round(h*.45),x-round(w*.145):x+round(w*.145)]
            q=i*len(frames)+j
            panel.add(q,crop)
            sx=6+(panel.width+6)*j
            sy=6+(panel.h+24)*i+panel.h+1
            g=cv.cvtColor(crop,cv.COLOR_RGB2GRAY)
            v=np.median(g[round(.18*h):round(.33*h),round(.11*w):round(.16*w)])
            panel.pen.rectangle((sx,sy,sx+panel.width,sy+18),fill=(12,13,16))
            label='A' if not i else 'B'
            panel.pen.text((sx+2,sy+2),f'{label}   f{k}     key {power:.2f}      Y{v:.0f}',fill=(208,211,217))
    panel.save(folder)
if __name__=='__main__':
    folder=HERE/'street-g';folder.mkdir(exist_ok=True,parents=True)
    test(Film(960,4),folder)
