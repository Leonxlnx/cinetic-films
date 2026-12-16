"""The complete two-photograph edit at 60 fps."""
from device import *
from through import Through,render,samples_at,EXIT
from strip import Filmstrip,WAVE
from lake import Lake
from longlight import After
from lock import Finish,TIME
from underwater import DURATION,record
import argparse
TOTAL=round(DURATION*60)
def sample_count(t,n):
    if n==1:return 1
    if t<EXIT:return samples_at(t,n)
    if t<WAVE:
        if t<25.302 or 25.872<t<27.4 or 27.649<t<28.202 or 28.378<t<29.063 or 29.112<t:return n
        return max(2,n//2)
    if t<TIME:
        if t<31.259 or 32.86<t<34.614:return max(2,n-1)
        if t<35.852 or 35.88<t<36.857 or 38.13<t<38.76:return max(2,n//2)
        return 1
    if t<40.437:return n+2
    if t<40.965:return max(2,n-2)
    return 1
def span(t):
    if t<16.:return .492
    if t<WAVE:return .52
    if t<TIME:return .567
    return .458
class Film:
    def __init__(self,width=960,lens=None,words=0,style=0,title=0,tone=0,tail=False,edition=1):
        self.lens=lens if lens is not None else Device(width)
        self.thru=Through(lens=self.lens) if not tail else None
        self.strip=Filmstrip(self.lens,bench=self.thru.wb if not tail else None,color=self.thru.color if not tail else None)
        self.lake=Lake(self.lens,self.strip,title,tone)
        self.print=After(self.lens,self.lake,words) if words>=0 else None
        self.finish=Finish(self.lens,self.lake,self.thru.wb.opening.gate.etched if not tail else None,style)
        self.decisions(edition)
    def decisions(self,edition):
        transit,track,rough,fill=[(0,0,0,0),(3,4,4,2)][edition]
        if self.thru is not None:
            self.thru.wb.transit=transit
            self.thru.lift.tracking=track
        self.lake.key=fill
        self.lake.rough=rough
    def expose(self,t,tm):
        if t<EXIT:self.thru.expose(t,tm)
        elif t<WAVE:self.strip.expose(t,tm)
        elif t<TIME:self.lake.expose(t,tm)
        else:self.finish.expose(t,tm)
    def frame(self,k,samples=4):
        t=k/60.
        return self.lens.output(self.expose,t,sample_count(t,samples),span(t))
def build(a):
    if not a.picture_only:record(a.name)
    scene=Film(a.width,words=a.words,style=a.style,title=a.title,tone=a.tone,tail=a.first>round(EXIT*60),edition=a.edition)
    render(scene,a.name,a.name+'.wav',a.first,a.stop,a.samples,a.crf)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--stop',type=int,default=TOTAL)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--name',default='draft-b')
    p.add_argument('--edition',type=int,default=1)
    p.add_argument('--picture-only',action='store_true')
    for key in ['words','style','title','tone']:p.add_argument('--'+key,type=int,default=0)
    build(p.parse_args())
