"""A single decode of selected native crops from the 181-frame timing clip."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from board import frames
import json
clip=S/'wave3-cost.mp4'
positions=json.loads((S/'wave3-cost.json').read_text())['rows']
w=338;h=242
cuts=[
    (7,957,958),       # baseline
    (99,1062,570),     # felt edge against the tape
    (111,983,955),     # service contact
    (48,1070,477),     # picker
    (74,850,511),      # prototype motion
    (94,964,540),      # actual seam crossing
]
seq={index+j:(i,j,x,y) for i,(index,x,y) in enumerate(cuts) for j in range(4)}
sheet=np.full((len(cuts)*(h+4)-4,4*(w+4)-4,3),34,np.uint8)
for index,im in frames(clip,seq,1920):
    i,j,cx,cy=seq[index]
    x=j*(w+4);y=i*(h+4)
    if j==0:print(index,positions[index]['frame'])
    sheet[y:y+h,x:x+w]=im[cy-h//2:cy+h//2,cx-w//2:cx+w//2]
cv.imwrite(str(S/'edge-screen.png'),sheet[:,:,::-1])
