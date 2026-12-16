"""Optical position of the moving cursor in long typographic runs."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from paper import *
import chat,conversation as q, recall as a

def sample(f,k):
    t=f/60.
    if f<q.SEND:
        string=q.text_at(f,q.INPUTS);z=q.lens(t)[2]
    else:
        string=a.RUN+q.text_at(f,a.K0);z=a.view(t)[2]
    path=shape(string,'Text',-.017)[0]
    x,y,w,h=boxshape(path)
    advance=width(string,63.,'Text',-.017)
    tight=(x+w)*63./2048.
    marks=[advance+2.,max(advance+2.,tight+6.6),advance+5.715]
    cursor=marks[k]
    sheet=sk.Surface(360,168)
    c=sheet.getCanvas()
    c.clear(color(WHITE))
    frame(c,298.,84.,z,(advance,472.))
    chat.word(c,string,.0,472.,False)
    chat.caret(c,cursor)
    c.restore()
    return pixels(sheet),round((cursor-2.5-tight)*z,2)
def contact():
    table=[382,397,403,405,409,416,420,469]
    doc=np.full((141*(len(table))+1,3*360+4,3),64,np.uint8)
    for i,f in enumerate(table):
        gaps=[]
        for k in range(3):
            guard.budget(PROJECT)
            sketched,gap=sample(f,k)
            gaps.append(gap)
            y=1+i*141;x=1+k*361
            doc[y:y+140,x:x+360]=sketched[14:-14]
            small=cv.resize(sketched,(72,34),interpolation=cv.INTER_AREA)
            doc[y:y+34,x:x+72]=small
        print(f,gaps)
    encode(S/'tap.png',doc)
if __name__=='__main__':contact()
