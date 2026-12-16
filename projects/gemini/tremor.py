"""Visual rhythm of the high contrast live posters after compression.

Inspect reversing light/dark changes in adjoining pictures and in runs.
This editorial motion check allows the artist to locate fast texture movement
and isolate a double exposure. It is not a test of accessibility compliance.
"""
import json,re,sys,subprocess as sp
import reels as r
from reels import D,FPS,guard
import numpy as np
from PIL import Image,ImageDraw

def sample(file,a,b,shape=(160,90)):
    # Decode just the requested time range without converting to RGB.
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1']
    if a:cmd+=['-ss',f'{(a-.21)/FPS:.10f}']
    cmd+=['-i',str(file),'-an','-sn','-frames:v',str(b-a),'-vf',
          f'scale={shape[0]}:{shape[1]}:flags=area:out_range=tv,format=yuv420p,extractplanes=y',
          '-fps_mode','passthrough','-pix_fmt','gray','-threads','1','-f','rawvideo','-']
    buf=sp.check_output(cmd)
    return np.frombuffer(buf,np.uint8).reshape((b-a,shape[1],shape[0]))

def report(pics,a):
    result={}
    y=pics.astype('i2')
    for radius in (1,2,4,8):
        v=y[radius:]-y[:-radius]
        rev=((v[radius:]>45)&(v[:-radius]<-45))|((v[radius:]<-45)&(v[:-radius]>45))
        percent=100.*rev.mean(axis=(1,2))
        peak=int(percent.argmax())
        # A rolling count of places that change direction at this scale four
        # times in a row. Look only at the retained high-contrast thresholds.
        repeat=rev[:-3*radius]&rev[radius:-2*radius]&rev[2*radius:-radius]&rev[3*radius:]
        many=100.*repeat.mean(axis=(1,2))
        most=int(many.argmax())
        result[radius]=dict(maximum_reversal_pct=round(float(percent[peak]),4),frame=a+radius+peak,
                            maximum_four_pct=round(float(many[most]),4),start=a+most)
    diff=y.mean(axis=(1,2));levels=np.diff(diff)
    result['average']=dict(range=[round(float(diff.min()),2),round(float(diff.max()),2)],
                           strongest_step=round(float(levels[np.abs(levels).argmax()]),2),
                           destination=a+1+int(np.abs(levels).argmax()))
    return result

def inspect(name,short=False):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',name):raise ValueError(name)
    file=D/'out/masters'/f'{name}.mp4'
    if not file.exists():file=D/'prev'/f'{name}.mp4'
    dst=D/'prev'/(name+'-review')
    dst.mkdir(exist_ok=True,parents=True)
    records={}
    parts=[('loop',0,144),('sun',144,351),('wave',351,486),('staff',486,621)]
    if not short:parts.extend([('warp',1588,1833),('slats',2157,2339),('seal',2339,2584)])
    first=sample(file,0,621)
    board=Image.new('L',(5*160,len(parts)*106),20);draw=ImageDraw.Draw(board)
    for j,(key,a,b) in enumerate(parts):
        guard.budget(D)
        images=first[a:b] if b<=len(first) else sample(file,a,b)
        result=report(images,a)
        print(key,result[1],result[4],result['average'],flush=True)
        records[key]=result
        p=max(2,min(b-a-3,result[1]['frame']-a))
        for k in range(5):
            board.paste(Image.fromarray(images[p-2+k]),(k*160,j*106))
            draw.text((k*160+2,j*106+91),str(a+p+k-2)+'  '+key,fill=235)
    label='live-turns' if short else 'turns'
    board.save(dst/(label+'.png'))
    r.dump(dst/(label+'.json'),dict(file=file.name,sha256=r.digest(file),
           description='Fraction of Y samples at 160 wide returning by more than 45 in both directions.',sections=records))
    return records
if __name__=='__main__':inspect(sys.argv[1],'--opening' in sys.argv)

