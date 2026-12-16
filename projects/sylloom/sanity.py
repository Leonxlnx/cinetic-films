"""Private single-camera pose proof, with one full-resolution accent per pose."""
from camera import Photo, motion_spec, cv2, P, np, guard
import time, json
from PIL import Image, ImageDraw, ImageFont

FRAGMENTS=(
    (51,1135,540),(119,905,550),(233,976,534),
    (473,625,468),(683,878,410),(875,919,570),
    (1148,861,524),(1336,1201,757),(1476,1166,579),
    (1811,1087,536),(1958,1108,566),(2228,493,514),
    (2269,1267,496),(2540,956,495),(2602,743,544),
)
def report(fr):
    ink=(240,230,251)
    cw=384
    ch=216
    h=132
    image=Image.new("RGB",(3*(cw+6)+6,((len(fr)+2)//3)*(ch+h+31)+6),(24,17,34))
    canvas=ImageDraw.Draw(image)
    face=ImageFont.truetype(str(P/'assets'/'Onest.ttf'),13)
    cam=Photo()
    results=[]
    for i,(k,x,y) in enumerate(fr):
        n=len(motion_spec(k))
        t=time.process_time()
        shot=cam.shoot(k)
        elapsed=time.process_time()-t
        assert shot.dtype==np.uint8 and shot.shape==(1080,1920,4)
        assert np.min(shot[:,:,3])>=255
        pic=cv2.cvtColor(shot,cv2.COLOR_BGRA2RGB)
        cell=cv2.resize(pic,(cw,ch),interpolation=cv2.INTER_AREA)
        focus=pic[y-h//2:y+h//2,x-cw//2:x+cw//2]
        x0=6+i%3*(cw+6);y0=6+i//3*(ch+h+31)
        image.paste(Image.fromarray(cell),(x0,y0))
        image.paste(Image.fromarray(focus),(x0,y0+ch+3))
        canvas.text((x0+2,y0+ch+h+6),f'{k}     {x}, {y}     {n} exposure' + ('s'if n>1 else ''),font=face,fill=ink)
        record=dict(frame=k,area=[x,y],exposures=n,process_ms=round(elapsed*1000,1))
        results.append(record)
    image.save(P/'proof'/'optical.png',compress_level=3)
    print(results,flush=True)
    (P/'proof'/'optical.json').write_text(json.dumps(results,indent=2),'utf-8')
def verify():
    from soundcheck import sf, C, contacts
    check=contacts(sf.read(C/'program.wav',dtype='float32')[0],False)
    print(check,flush=True)
if __name__=='__main__':
    guard.budget(P,10)
    report(FRAGMENTS)
    verify()
