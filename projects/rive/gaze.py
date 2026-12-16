"""Last isolated design studies and sound/control calibration, before the motion proof."""
from film import *
from PIL import Image,ImageDraw,ImageFont
import recognize
def test():
    # Deliberately disjoint editor contacts, macro, reaction peaks and break.
    checks=[651,697,711,829,857,957,1093,1136,1150,1232,1311,1349,1448,1588,1759,1848,1926,1964,1997,2013]
    accepted={};art=Renderer(1080)
    out=Image.new('RGB',(4*388+2,5*237+3),'#232326');font=ImageFont.truetype(str(A/'Inter.ttf'),12)
    d=ImageDraw.Draw(out)
    costs=[]
    cv2=cv()
    for j,f in enumerate(checks):
        start=time.monotonic()
        rgba=art.exposed(f)
        duration=time.monotonic()-start
        n,w=gate(f)
        costs.append(dict(frame=f,samples=n,duration=round(duration,4)))
        small=cv2.resize(rgba[:,:,:3],(384,216),interpolation=cv2.INTER_AREA)
        if f>=1391:
            accepted[str(f)]={}
            for width in (1920,390,192):
                size=width,round(width*.5625)
                pic=rgba[:,:,:3].copy() if width==1920 else cv2.resize(rgba[:,:,:3],size,interpolation=cv2.INTER_AREA)
                accepted[str(f)][str(width)]=recognize.detect(cv2,pic,f,width/1920)
        x=2+j%4*388;y=2+j//4*237
        out.paste(Image.fromarray(small),(x,y));d.text((x+4,y+216),f'{f:04d}    {f/60:5.2f}s','#d3cddd',font=font)
    out.save(P/'screening.jpg',quality=97,subsampling=0)
    save(N/'stills-cost.json',costs)
    save(N/'stills-detection.json',accepted)
    sampletime=sum(k['duration'] for k in costs)/sum(k['samples'] for k in costs)
    print('sample',round(sampletime,6),'projected draw',round(sampletime*sum(gate(i)[0] for i in range(2700))),flush=True)
    for f,group in accepted.items():print(f,group['192'],flush=True)
    guard.budget(D,10)
    from music import FS,LEN,pcm
    decoded=pcm(M/'master.m4a',FS,2)[:LEN]
    recognize.coupling(decoded,'master')
if __name__=='__main__':test()
