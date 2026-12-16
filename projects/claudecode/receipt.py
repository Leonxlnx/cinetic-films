"""Two file receipts. Balance hierarchy and the beats which complete each Read."""
from proofs import *
from reader import ordinates
import turn
from turn import ReadLight

CHOICES=(ReadLight(0.,563.,591.,602.,0.), ReadLight(.18,558.,589.,598.,3.),
         ReadLight(.27,555.,587.,596.,5.5),ReadLight(.43,552.,584.,596.,8.))
ANCHORS=(552,581,596,609)
def marks(pic,t):
    # Local luminance percentiles on the upper and lower filename and count.
    p=turn.reading_page(t)
    lo=733.+43.*(1.-wind(567.,585.,t,.354,2.7))
    rectangles=[(329,515,852,49),(328,593,468,40),(329,lo,852,49),(328,lo+78,468,40)]
    values=[]
    for x,y,w,h in rectangles:
        x0,y0=p(x,y-h*.5)
        x1,y1=p(x+w,y+h*.5)
        if y0<0. or y1>=H:
            values.append(None)
            continue
        box=tuple(round(e) for e in (x0,y0,x1,y1))
        pix=ordinates(pic.crop(box))
        values.append(round(float(np.quantile(pix,.937)-np.quantile(pix,.08)),1))
    return values

def proof(tag):
    c=Canvas(W)
    a=Spectrum(c)
    saved=turn.READ_LIGHT
    log=[]
    sheet=[]
    try:
        for mode in CHOICES:
            turn.READ_LIGHT=mode
            guard.budget(ROOT,10)
            marks_at=[]
            for f in ANCHORS:
                c.start(f)
                turn.show(c,a,f)
                pic=c.image()
                values=marks(pic,f)
                marks_at.append([f,values])
                sheet.append(pic.resize((368,207),Image.Resampling.LANCZOS))
            print(mode,marks_at)
            log.append(dict(option=mode,locations=marks_at))
        make_grid(sheet,4).save('proof/'+tag+'.png',compress_level=2)
        exportjson('test/'+tag+'.json',log)
    finally:
        turn.READ_LIGHT=saved
        c.gpu()
        c.release()
if __name__=='__main__':proof(sys.argv[1])
