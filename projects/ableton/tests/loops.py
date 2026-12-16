"""Independent measurements of the two cycles and the powder-to-vector match.
Read the actual center and height of all 23 blocks, then compare the centers
of the eight bar silhouettes with the 45 × 21 geometry of the official logo.
"""
from pathlib import Path
import sys,argparse,json,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import poster
import resolve
from clockwork import T,FPS,soft
from paths import ROOT,C,F,np,cv,guard
import math

BEG=math.ceil(68*T*FPS)
END=math.ceil(72*T*FPS)
FOOTAGE=[2679,2682,2689,2691,2692,2693,2694,2697,2703,2713,2722,2734,2748,2758,2783,2829,2880,2926]
COVER=[2682,2691,2692,2693,2697,2713,2748,2783,2926]
def phase(frame,arr,index):
    count=(7,16)[index]
    y=321+424*index
    step=(1784.-494.)/count
    xs=[round(494+(i+.5)*step-6.5) for i in range(count)]
    centers=np.array([np.median(arr[y-4:y+4,x-4:x+4,0]) for x in xs])
    lengths=np.array([np.count_nonzero(arr[y-195:y+195,x,0]<122.) for x in xs])
    # Programmed positions are black even when idle. A passing empty
    # position is brown. A passing programmed position lifts the bar.
    black=np.flatnonzero(centers<47.).tolist()
    dim=np.flatnonzero((centers>=47.)&(centers<140.)).tolist()
    if len(dim)>1:raise ValueError(f'Two moving lights at frame {frame}')
    active=int(dim[0]) if dim else int(np.argmax(lengths))
    # Count 16 beats from launch at 123 BPM, independently of the compositor.
    sixteenth=math.floor(4.*(((frame+.5)/FPS)/T-8.)+1.e-7)%64
    expected=sixteenth%count
    return dict(row=count,frame=frame,screen=active+1,expected=expected+1,
                occupied=[n+1 for n in black],height=int(lengths[active]))

def mark_rectangles(frame):
    b=frame/(T*FPS)
    loc=resolve.image_gate(b)
    drift=1.+.017*soft(b,94.1,100.)
    w=loc.w*drift
    scale=w/45.
    x=960.+(loc.x-960.)*drift-w*.5
    y=540.+(loc.y-540.)*drift-10.5*scale
    boxes=[]
    for j in range(4):boxes.append((x+6*j*scale,y,3.*scale,21.*scale))
    for j in range(4):boxes.append((x+24.*scale,y+6*j*scale,21.*scale,3.*scale))
    return boxes

def coverage(frame,arr):
    boxes=mark_rectangles(frame)
    result=[]
    for k,(x,y,w,h) in enumerate(boxes):
        margin=.35*min(w,h)
        left=round(x-margin);top=round(y-margin)
        sample=arr[top:round(y+h+margin),left:round(x+w+margin)].astype('f')
        amber=(sample[:,:,0]-sample[:,:,2]>45.)&(sample[:,:,0]>82.)&(sample[:,:,1]>38.)
        yy,xx=np.nonzero(amber)
        xp=xx+.5+left;yp=yy+.5+top
        hit=(xp>=x)&(xp<x+w)&(yp>=y)&(yp<y+h)
        if not len(xp):raise ValueError(f'No amber detected at {frame} bar {k+1}')
        nx=math.ceil(x+w-.5)-math.ceil(x-.5)
        ny=math.ceil(y+h-.5)-math.ceil(y-.5)
        result.append(dict(bar=k+1,coverage=round(float(hit.sum()/(nx*ny)),5),
                           outside=round(float((~hit).mean()),5),
                           dx=round(float(xp.mean()-x-w*.5),3),dy=round(float(yp.mean()-y-h*.5),3)))
    return dict(frame=frame,kind='dust' if frame<math.ceil(92.*T*FPS) else 'print',
                mean_coverage=round(float(np.mean([d['coverage'] for d in result])),5),
                max_center_error=round(float(max(math.hypot(d['dx'],d['dy']) for d in result)),3),
                bars=result)
def card(f,image,text):
    tile=np.full((204,324,3),23,'u1')
    tile[:180,2:-2]=cv.resize(image,(320,180),interpolation=cv.INTER_AREA)[:,:,::-1]
    cv.putText(tile,f'{f}    /   {text}',(8,197),cv.FONT_HERSHEY_DUPLEX,.445,(163,193,221),1,cv.LINE_AA)
    return tile

def run(movie,tag):
    sections=list(range(BEG,END))
    pulses=[];marks=[];labels=[];finish=[]
    thumbnails={BEG,1992,2011,2023,2034,2048,2060,2083,END-1}
    for f,img in poster.selected(movie,sections+FOOTAGE):
        guard.budget(ROOT)
        raw=np.asarray(img)
        if f in sections:
            values=[phase(f,raw,j) for j in range(2)]
            pulses+=values
            if f in thumbnails:
                message=f'step {values[0]["screen"]} of 7     /    {values[1]["screen"]} of 16'
                labels.append(card(f,raw,message))
        else:
            c=coverage(f,raw)
            marks.append(c)
            if f in COVER:
                message=f'{c["kind"]}    /   {c["mean_coverage"]*100.:.1f}% amber'
                finish.append(card(f,raw,message))
    for label,images in (('cycles',labels),('finish',finish)):
        assert len(images)==9
        board=np.vstack([np.hstack(images[i:i+3]) for i in [0,3,6]])
        cv.imwrite(str(F/f'{label}-{tag}.jpg'),board,[cv.IMWRITE_JPEG_QUALITY,96])
    unexpected=[q for q in pulses if q['screen']!=q['expected'] or
                q['occupied']!=([1,4] if q['row']==7 else [1,5,9,12])]
    report=dict(count=len(pulses),unexpected=unexpected,measurements=pulses,mark=marks)
    (C/f'cycles-{tag}.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(len(pulses),'independent readings, unexpected',len(unexpected),flush=True)
    for entry in marks:
        if entry['frame'] in COVER:print(entry['frame'],entry['kind'],entry['mean_coverage'],entry['max_center_error'],flush=True)
    assert len(pulses)==2*(END-BEG)
    assert not unexpected,unexpected[:4]
    return report

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--movie',default='final.mp4')
    args.add_argument('--tag',default='final')
    opts=args.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',opts.tag):args.error('Use a short identifier')
    run(ROOT/opts.movie,opts.tag)

