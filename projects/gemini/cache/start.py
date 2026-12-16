from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(D))
from reprise import *
import reprise
# Show only the left-hand row numbers at the overlap.
def compare():
    letters.ink_at=lambda *args,**kwargs:None
    cols=[]
    for f in (2157,2159,2161,2163,2165,2167,2169):
        img,c=sheet(490.,1080.,.31)
        c.translate(960.,540.)
        reprise.reprise(c,f/60.)
        cols.append(pixels(img))
    Image.fromarray(np.hstack(cols)).save(D/'cache'/sys.argv[1])
if __name__=='__main__':
    sys.argv.append('return-numbers-a.png')
    compare()
    import start_reg as reprise
    sys.argv[1]='return-numbers-b.png'
    compare()
