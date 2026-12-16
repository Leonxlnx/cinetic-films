"""Still designs for the type gobo, wet aperture and shutter pressure."""
from machine import *
import boards,opening,film
import time,cv2
from PIL import Image
def opt(choice,edge):
    def draw(s):
        opening.MENISCUS=edge
        opening.NEGATIVE=choice
        opening.draw(s)
    return draw
def static_look():
    ed=boards.Edit(1280,2)
    try:
        # Different poses, in corresponding columns for each treatment.
        poses=[(opt(v,0.),t) for t in (9.,13.,18.) for v in (0.,.71,1.24)]
        boards.page(ed,'type-gobo',poses,width=478,cols=3)
        print(heartbeat(),flush=True)
        poses=[(opt(.71,v),t) for t in (142.,149.,157.) for v in (0.,.76,1.54)]
        boards.page(ed,'wet-rim',poses,width=478,cols=3,native=[4,5])
    finally:
        ed.close()
def mono_exposures():
    opening.NEGATIVE=.71
    opening.MENISCUS=.92
    rd=film.Render(1280,2)
    poses=[48,146,265,497,667,721,812,1126,2069]
    sheet=Image.new("RGB",(480*3,270*3))
    try:
        for i,k in enumerate(poses):
            t=time.perf_counter()
            a=rd.compose(k)
            ms=round((time.perf_counter()-t)*1000)
            image=Image.fromarray(a).convert('RGB')
            sheet.paste(image.resize((480,270),Image.Resampling.LANCZOS),(i%3*480,i//3*270))
            print(k,film.stock(k).taps,ms,'ms',heartbeat(),flush=True)
            if k in (146,497):image.save('proofs/exposure-'+str(k)+'.png')
        sheet.save('proofs/exposure-a.jpg',quality=96,subsampling=0)
    finally:
        rd.close()
if __name__=="__main__":
    static_look()
    mono_exposures()
