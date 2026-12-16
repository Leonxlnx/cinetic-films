"""What crosses the cut into Game and does the impact move through the nearest letter?"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from render import Stage
import rally, rally_base, court
s=Stage(480,1,'gl')
beats=[55.93,56.,56.19,56.67,57.31,57.87,58.03,58.17,58.67,59.86]
a=np.full((4*183-3,5*323-3,3),54,np.uint8)
try:
    for i,mod in enumerate([rally_base,rally]):
        for j,b in enumerate(beats):
            guard.budget(ROOT)
            buf=s.photo(court.court if b<56 else mod.rally,b,1)
            p=np.frombuffer(buf,np.uint8).reshape((270,480,3))
            if s.balls:print(i,b,*(round(v) for v in (s.balls[0].x,s.balls[0].y,s.balls[0].rx)))
            x=(j%5)*323;y=(j//5*2+i)*183
            a[y:y+180,x:x+320]=cv.resize(p,(320,180),interpolation=cv.INTER_AREA)
finally:s.close()
cv.imwrite(str(S/'impact-choices.jpg'),a[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,96])
