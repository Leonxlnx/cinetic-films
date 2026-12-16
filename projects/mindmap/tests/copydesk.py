"""At reading size. The copy must answer the opening, including the distance."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from reply import *
COPY=[
('Red and green subpixels are on.','Blue is off.','From a distance, you see yellow.'),
('Red and green subpixels','look yellow from a distance.','Blue is off.'),
('Red and green. Blue is off.','Step back and you see yellow.',''),
('Red and green subpixels','blend into yellow from afar.',''),
('Red and green subpixels','look yellow from afar.','Blue stays dark.'),
('Red and green subpixels','appear yellow together.','Blue stays off.'),
('Red and green light','look yellow from a distance.','The blue subpixel stays off.'),
('Red and green subpixels','make yellow. Blue is off.',''),
]
def render(i):
    p,c=ui.page(1920,1080,.4,0xC5F1DF)
    g.rr(c,90,50,1740,2100,55,0xFFFFFF)
    maincap(c,'Chat',157,142,75,0x1C1C1F,533)
    g.line(c,90,234,1830,234,3.8,ui.rule)
    lines=[line for line in COPY[i] if line]
    z=87 if i==0 else 96 if i in (1,4,5,7) else 92
    n=0
    for j,line in enumerate(lines):
        x=RX
        for word in line.split(' '):
            fat=word.lower().strip(',.') in ('yellow','red','green')
            t=word+' '
            w=643 if fat else 418
            maincap(c,t,x,343.+j*121.,z,0x26282B,w)
            x+=wide(t,z,w,-.006);n+=1
        if x>1771:print('over',i,j,x,flush=True)
    g.xf(c,RX,403.+121.*len(lines),4.19)
    ui.action(c,0.,0.,153.,'Save to note','save',fill=0xF0F1FB)
    for j,sym in enumerate(('again','copy','up','down')):ui.icon(c,sym,187.+45*j,0.,22.)
    c.restore()
    im=ui.result(p)[:,:,:3][:,:,::-1]
    print(i,n,'words,',round(n/((41.57-37.99)*BEAT)*60),'wpm',flush=True)
    return cv.resize(im,(384,216),interpolation=cv.INTER_AREA)
if __name__=='__main__':
    all=[render(i) for i in range(len(COPY))]
    board=np.vstack([np.hstack(all[i:i+2]) for i in range(0,len(all),2)])
    cv.imwrite(str(F/'words.png'),board)

