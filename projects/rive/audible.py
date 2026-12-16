"""Read the same moving shot against two score choices.

Each strip covers identical time in the thumbnails and the decoded waveform.
The central line through both alternatives marks the intended contact time.
Waveforms share a scale throughout a page. Numerical onset verification lives
in mix.py and uses the actual isolated designed sounds.
"""
from desk import *
from PIL import Image,ImageFont,ImageDraw
import numpy as np
OFFSETS=(-12,-8,-4,0,4,8,12)
PITCH=224
LINE=126
FULL=PITCH*len(OFFSETS)
def stereo(file):
    args=['-xerror','-i',file,'-vn','-ar',48000,'-ac',2,'-f','f32le','pipe:1']
    raw=ff(args,stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw,'<f').reshape(-1,2).mean(axis=1)
def strip(pen,frame,wave,x,y,h,color):
    nsamp=800
    start=(frame-14)*nsamp
    stop=(frame+14)*nsamp
    chunk=wave[max(0,start):min(len(wave),stop)]
    blank=np.pad(chunk,(max(0,-start),max(0,stop-len(wave))))
    # One pixel per bucket. Use peak values to keep the attack transients.
    breaks=np.floor(np.linspace(0,len(blank),num=FULL+1)).astype('i4')
    low=np.minimum.reduceat(blank,breaks[:-1])
    hi=np.maximum.reduceat(blank,breaks[:-1])
    for step,(lo,up) in enumerate(zip(low,hi)):
        upper=y+h/2-h*.49*min(1,max(float(up),0.)*1.72)
        lower=y+h/2-h*.49*max(-1,min(float(lo),0.)*1.72)
        pen.line((x+step,upper,x+step,lower),color,1)
def align(job,pictures,sources):
    import witness
    guard.budget(D,10)
    cues=[row for row in read(D/'cues.json') if job.start<=row['frame']<job.stop]
    picks=sorted(set(max(job.start,min(job.stop-1,r['frame']+d)) for r in cues for d in OFFSETS))
    chunks=[(f-job.start,f-job.start+1) for f in picks]
    shots={f:Image.fromarray(p).copy() for f,p in zip(picks,witness.decoded_frames(pictures,PITCH,LINE,chunks),strict=True)}
    both=[(k,stereo(file),color) for k,file,color in sources]
    font=ImageFont.truetype(str(A/'Inter.ttf'),13)
    align=ImageFont.truetype(str(A/'Mono.ttf'),12)
    stride=LINE+35+34*len(both)
    for page in range(0,len(cues),5):
        seq=cues[page:page+5]
        part=Image.new('RGB',(FULL+20,stride*len(seq)+8),'#17171A')
        pen=ImageDraw.Draw(part)
        for k,r in enumerate(seq):
            y=4+stride*k
            f=r['frame']
            xf=f-job.start
            pen.text((10,y+2),f"{f}    {r['action']}",'#FAFAFA',font=font)
            pen.text((FULL-287,y+1),f'Local {xf/60:5.2f}s  ·  Film {f/60:5.2f}s','#BEBDC6',font=align)
            for i,dt in enumerate(OFFSETS):
                x=10+i*PITCH
                if f+dt in shots:part.paste(shots[f+dt],(x,y+22))
                if dt==0:pen.rectangle((x,y+22,x+PITCH-1,y+LINE+21),None,'#FF4164',2)
            for i,(name,track,fill) in enumerate(both):
                z=y+24+LINE+34*i
                pen.rectangle((10,z,FULL+9,z+32),'#222227')
                for t in range(7):
                    tx=10+(t+.5)*PITCH
                    pen.line((tx,z,tx,z+33),'#343439',1)
                strip(pen,xf,track,10,z,32,fill)
                x=FULL/2+10
                pen.line((x,z,x,z+32),'#FF234D',2)
                pen.rectangle((10,z+1,36,z+31),'#17171a')
                pen.text((17,z+6),name,fill,font=font)
        part.save(P/f'{job.name}-soundboard-{page//5}.jpg',quality=96,subsampling=0)
def annotate(job):
    if job.name=='trial':
        a,b=P/'score-a.mp4',P/'score-b.mp4'
        align(job,a,[('A',a,'#FDD3A7'),('B',b,'#A7C9FF')])
    else:
        file=D/(job.name+'.mp4')
        align(job,file,[('A',file,'#FDD3A7')])
if __name__=='__main__':
    from build import get_job
    annotate(get_job(sys.argv[1]))
