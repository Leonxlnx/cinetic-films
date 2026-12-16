"""Private encoded comparisons. Use smaller gates to check a phone view."""
from device import *
import argparse
class Take:
    def __init__(self,name):
        self.src=ROOT/(name+'.mp4')
        self.reader=cv.VideoCapture(str(self.src),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
        if not self.reader.isOpened():raise FileNotFoundError(self.src)
        self.count=int(self.reader.get(cv.CAP_PROP_FRAME_COUNT))
        self.fps=self.reader.get(cv.CAP_PROP_FPS)
        self.pos=0
    def read(self,f):
        if not 0<=f<self.count:raise ValueError(f)
        if self.pos>f or self.pos+284<f:
            self.reader.set(cv.CAP_PROP_POS_FRAMES,int(f))
            self.pos=f
        while self.pos<f:self.reader.grab();self.pos+=1
        self.pos+=1
        ok,r=self.reader.read()
        if not ok:raise ValueError(self.src)
        return cv.cvtColor(r,cv.COLOR_BGR2RGB)
def board(files,keys,out,w=390,n=2):
    takes=[Take(q) for q in files]
    h=w*9//16
    bg=Image.new('RGB',(n*(w+4)-4,ceil(len(files)*len(keys)/n)*(h+21)),(9,12,16))
    pen=ImageDraw.Draw(bg)
    i=0
    for f in keys:
        for j,take in enumerate(takes):
            r=take.read(f)
            x=i%n*(w+4);y=i//n*(h+21)
            bg.paste(Image.fromarray(cv.resize(r,(w,h),interpolation=cv.INTER_AREA)),(x,y))
            pen.text((x+3,y+h+3),f'{files[j]}   {f}   {f/take.fps:.3f}',(185,205,224))
            i+=1
    bg.save(ROOT/'research'/out,quality=95,subsampling=0)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('files',type=str,nargs='+')
    p.add_argument('--keys',type=int,nargs='+',required=True)
    p.add_argument('--width',type=int,default=390)
    p.add_argument('--cols',type=int,default=2)
    p.add_argument('--out',type=str,default='takes.jpg')
    a=p.parse_args()
    board(a.files,a.keys,a.out,a.width,a.cols)
