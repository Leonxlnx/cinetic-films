from pathlib import Path
import sys,json,subprocess as sp
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import cv2 as cv,numpy as np
cv.setNumThreads(1)
from PIL import Image,ImageDraw
for name in sys.argv[1:]:
    guard.budget(D)
    width=384;h=216
    movie=D/'prev'/f'{name}.mp4'
    small=D/'prev'/f'{name}-phone.mp4'
    sp.run(['ffmpeg','-v','error','-y','-filter_threads','2','-threads','2','-i',str(movie),
        '-vf','scale=384:216:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1',
        '-c:v','libx264','-preset','fast','-threads','3','-g','90','-crf','15',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
        '-c:a','copy','-movflags','+faststart',str(small)],check=True)
    windows=[0,24,66,95,119,145,164,188,216,259,323,359]
    if name!='sign-A':windows=[0,66,114,139,145,157,205,252,322,343,389,520]
    if name.startswith('drop-'):windows=[1,23,30,31,43,56,61,68,81,100,132,180]
    if name.startswith('street-'):windows=[1,31,66,103,166,210,261,288,337,403,437,485]
    if name.startswith('lens-'):windows=[1,52,105,163,251,315,375,409,488,539,617,690]
    if name.startswith('soup-'):windows=[0,25,61,197,288,331,356,412,466,509,607,743]
    if name.startswith('service-'):windows=[1,52,93,117,131,160,181,202,223,248,281,300]
    if name.startswith('tokyo-'):windows=[1,164,437,590,963,1051,1347,1463,1663,1842,2224,2593]
    sheet=Image.new('RGB',(3*width,4*(h+18)),(12,13,16));draw=ImageDraw.Draw(sheet)
    raw=sp.Popen(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-i',str(small),'-an','-vf',
      'scale=in_color_matrix=bt709:out_range=full,format=rgb24','-f','rawvideo','-threads','1','-'],stdout=sp.PIPE)
    j=0;values=[];steps=[];prev=None
    while True:
        data=raw.stdout.read(width*h*3)
        if not data:break
        pic=np.frombuffer(data,'u1').reshape(h,width,3)
        y=cv.cvtColor(pic,cv.COLOR_RGB2GRAY)
        if j in windows:
            n=windows.index(j)
            im=Image.fromarray(pic)
            x=n%3*width;b=n//3*(h+18)
            sheet.paste(im,(x,b))
            draw.text((x+7,b+h+2),f'{j:03}    {j/60:.2f} s',fill=(199,211,217))
        values.append([float(np.mean(y<4)),float(np.mean(y>248)),float(np.percentile(y,1)),float(y.mean())])
        if prev is not None:steps.append(float(cv.absdiff(y,prev).mean()))
        prev=y;j+=1
    assert raw.wait()==0
    values=np.array(values)
    sheet.save(D/'prev'/f'{name}-phone.jpg',quality=95,subsampling=0)
    report=dict(file=small.name,frames=j,below4_max=round(float(values[:,0].max()),5),
        above248_max=round(float(values[:,1].max()),5),first_percentile_min=int(values[:,2].min()),
        lowest_mean=round(float(values[:,3].min()),1),brightest_mean=round(float(values[:,3].max()),1),
        max_step=round(max(steps),2),step_frame=1+int(np.argmax(steps)),min_step=round(min(steps),2))
    print(report)
    (D/'prev'/f'{name}-phone.json').write_text(json.dumps(report,indent=2),'utf8')
