"""Selection, duration, pan and signoff. Keep the actual camera closures together."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from render import Stage
from edit import frame
g=Stage(640,1,'gl')
beats=[11.43,12.41,12.48,27.70,27.72,28.28,28.32,29.52,32.73,33.46,34.34,34.82,35.81,36.57,36.66,36.76,37.83,38.17,38.24,42.,72.39,74.59,74.65,83.5,85.94,86.23,86.42,86.56,86.68,86.84,86.92,87.43]
q=np.zeros((8*207-4,4*364-4,3),np.uint8)
q.fill(50)
try:
    for j,b in enumerate(beats):
        guard.budget(ROOT)
        p=np.frombuffer(g.photo(frame,b,1),np.uint8).reshape((360,640,3))
        if j in (3,6,8,10,14,24,28,30):cv.imwrite(str(S/('fixed-%g.png'%b)),p[:,:,::-1])
        x=(j%4)*364;y=(j//4)*207
        q[y:y+203,x:x+360]=cv.resize(p,(360,203),interpolation=cv.INTER_AREA)
finally:g.close()
cv.imwrite(str(S/'new-gestures.jpg'),q[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,96])
