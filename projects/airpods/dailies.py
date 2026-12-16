"""One-to-one crop review of the actual encoded 60 fps frame sequence.

The rapid cutovers need both an overview and unresized edge comparisons.
Source frame numbers, here and in the cue list, are zero-based.
"""
from core import *
from build import info
from PIL import ImageDraw
import argparse,subprocess as sp,json
import cv2 as cv
cv.setNumThreads(2)

class Strip:
    def __init__(self,name,frames,width=288,n=5,box=None,h=None):
        self.name=name
        self.frames={frame:j for j,frame in enumerate(frames)}
        self.box=box
        self.width=width; self.n=n
        if not h:
            if box:h=round((box[3]-box[1])*width/(box[2]-box[0]))
            else:h=round(width*9/16)
        self.h=h
        self.sheet=Image.new('RGB',(6+(width+6)*n,6+(h+24)*math.ceil(len(frames)/n)),(12,13,16))
        self.pen=ImageDraw.Draw(self.sheet)
    def add(self,k,a):
        if k not in self.frames:return
        j=self.frames[k]
        m=a
        if self.box:
            x,y,r,b=self.box
            m=m[y:b,x:r]
        if m.shape[1]!=self.width or m.shape[0]!=self.h:m=cv.resize(m,(self.width,self.h),interpolation=cv.INTER_AREA)
        frame=Image.fromarray(np.ascontiguousarray(m))
        x=6+j%self.n*(self.width+6)
        y=6+j//self.n*(self.h+24)
        self.sheet.paste(frame,(x,y))
        self.pen.text((x+1,y+self.h+2),f'f{k}      {k/60:5.3f}s',(190,193,201))
    def save(self,folder):
        self.sheet.save(folder/(self.name+'.png'),compress_level=2)

def decoded(path,start=0,stop=None):
    f=info(path)[0]
    assert f['avg_frame_rate']=='60/1'
    w,h=f['width'],f['height']
    if stop is None:stop=int(f['nb_frames'])
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2','-ss',str(start/60),'-i',str(path),'-an',
         '-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24','-frames:v',str(stop-start),
         '-threads','2','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
    proc=sp.Popen(cmd,stdout=sp.PIPE)
    try:
        for i in range(start,stop):
            budget(HERE)
            q=proc.stdout.read(w*h*3)
            if len(q)!=w*h*3:raise IOError((path,i,len(q),w*h*3))
            yield i,np.frombuffer(q,np.uint8).reshape((h,w,3))
    finally:
        proc.stdout.close()
        if proc.wait():raise RuntimeError('decode failed')

def selector(clip,folder,first):
    checks=[Strip('contact',range(608,637),294,5),
            Strip('pearl',range(658,692),294,5),
            Strip('endcaps',[616,623,631,642,650,658],438,3,(1312,252,1750,590)),
            Strip('arc',[665,674,675,676,677,678,679,680],642,2,(660,134,1302,434)),
            Strip('arc-motion',[668,670,672,674,676,677,679,681,683,685,687,689],496,3)]
    frames=[]
    for i,a in decoded(clip):
        k=first+i
        for s in checks:s.add(k,a)
        if 608<=k<652:
            r=a[286:636,180:1760]
            m=(r[:,:,0]<110)&(r[:,:,1]>105)&(r[:,:,2]>175)
            y,x=np.nonzero(m)
            if len(x):frames.append([k,round(float(x.mean()+180),2),round(float(y.mean()+286),2),int(len(x))])
        if k in (610,616,664,665,676,677,683):Image.fromarray(a).save(folder/f'f{k}.png',compress_level=2)
    for s in checks:s.save(folder)
    (folder/'blue-centroid.json').write_text(json.dumps(frames,indent=2),'utf8')
    print(frames[6:31:3])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--clip',default='meter-d/switch.mp4')
    p.add_argument('--first',type=int,default=597)
    p.add_argument('--out',default='meter-d/switch')
    args=p.parse_args()
    folder=HERE/args.out
    folder.mkdir(exist_ok=True,parents=True)
    selector(HERE/args.clip,folder,args.first)
