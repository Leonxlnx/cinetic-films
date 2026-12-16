"""Editorial monitoring print for the voices, attack points and moving record."""
from delivery import *
from clocking import position_at,LENGTH,BEAT,stamp
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np
import soundfile as sf
from story import TITLE,edit

PAPER='#F6F4ED'
GRAPH='#20201F'
MUTED='#706E68'
SOFT='#DAD7D0'
MARK='#BB4829'
ORANGE='#F28B5B'
DIM='#AFACA2'
WHITE='#F9F5ED'
GOOD='#95D09F'

@lru_cache(maxsize=32)
def face(size,mono=False):
    path='art/geistmono.ttf' if mono else 'art/geist.ttf'
    font=ImageFont.truetype(path,int(size))
    font.set_variation_by_axes([475 if mono else 443])
    return font

class Page:
    def __init__(self):
        self.base=Image.new('RGB',(2080,1180),PAPER)
        self.d=ImageDraw.Draw(self.base)
        self.left=205
        self.span=1800
        self.end=self.left+self.span
    def text(self,msg,x,y,size=23,ink=GRAPH,mono=False,how='lm'):
        self.d.text((round(x),round(y)),str(msg),anchor=how,font=face(size,mono),fill=ink)
    def line(self,x0,y0,x1,y1,color,weight=1):
        self.d.line((round(x0),round(y0),round(x1),round(y1)),fill=color,width=weight)
    def spot(self,x,y,r,color):
        self.d.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=color)
    def column(self,f):return self.left+self.span*f/FRAMES
    def timeline(self):
        for second in range(0,46):
            x=self.column(second*FPS)
            big=second%5==0
            self.line(x,149 if big else 156,x,163,MUTED)
            if big:
                self.text(str(second)+'s',x,122,19,MUTED,True,'mm')
                self.line(x,167,x,565,SOFT)
        self.line(self.left,162,self.end,162,SOFT)
        self.text('Reading',72,206,23)
        n=0
        for row in edit():
            if 'line' not in row:continue
            label=('Name','Build','Scrub','Read','Review','Test','Pass','Listen','Name')[n]
            x0,x1=(self.column(row[k]) for k in ('readable','read_until'))
            self.line(x0,185,x1-1,185,MARK,5)
            self.text(label,(x0+x1)*.5,209,18,MARK,False,'mm')
            n+=1
    def stem(self,name,tag,baseline,color):
        # The same amplitude scale for both stems. Forty blocks per second.
        src,sr=sf.read(name,dtype='float32')
        assert src.shape==(SAMPLES,2) and sr==SR
        bins=src.reshape(self.span,-1,2)
        low=bins.min(axis=(1,2))
        high=bins.max(axis=(1,2))
        rms=np.sqrt(np.mean(bins*bins,axis=(1,2)))
        self.text(tag,72,baseline,23)
        for i in range(self.span):
            x=self.left+i
            self.line(x,baseline-119.*high[i],x,baseline-119.*low[i],color)
            self.line(x,baseline-119.*rms[i],x,baseline+119.*rms[i],GRAPH)
        self.line(self.left,baseline,self.end,baseline,GRAPH)
    def hits(self,rows):
        self.text('Contact',72,523,23)
        self.line(self.left,523,self.end,523,SOFT,2)
        for j,row in enumerate(rows):
            f=row['frame']+row['delay_ms']*FPS/1000.
            x=self.column(f)
            self.line(x,497,x,529,MARK,2)
            self.spot(x,523,5,MARK)
            self.text(str(j+1),x,548,15,MARK,True,'mm')
    def motion(self,heard,seen,before):
        self.d.rectangle((0,599,2080,1180),fill=GRAPH)
        self.text('Follow the same sound through the drag',72,664,40,WHITE)
        self.text('Recorded source time',74,725,21,DIM)
        self.text('Planned playhead' if before else 'Measured playhead',1125,666,21,WHITE)
        self.line(1083,666,1110,666,ORANGE,4)
        self.spot(1391,666,6,GOOD)
        self.text('Audible passage',1412,666,21,WHITE)
        self.text('60 frames per second',2005,666,20,DIM,True,'rm')
        # Time in the movie advances across. Height is time in the source.
        lo,hi=1910,2302
        def tx(f):return self.left+self.span*(f-lo)/(hi-lo)
        def ty(t):return 1055.-(t-2.)*72.
        for sec in (2,3,4,5,6):
            y=ty(sec)
            self.line(self.left,y,self.end,y,'#383835')
            self.text(str(sec)+'s',143,y,19,DIM,True,'rm')
        for s in range(32,39):
            x=tx(60.*s)
            self.line(x,ty(6.),x,ty(2.),'#383835')
            self.text(str(s)+'s',x,1100,19,DIM,True,'mm')
        for f,action in ((2063,'Pickup'),(2098,'Grip'),(2171,'Release'),(2295,'Again')):
            x=tx(f)
            pos=position_at(f)*LENGTH*BEAT
            y=ty(pos)
            self.line(x,ty(6.),x,ty(2.),'#63605C')
            how='rm' if f==2295 else 'mm'
            self.text(action,x,739,21,WHITE,False,how)
            off=-13 if f==2295 else 13
            self.text(stamp(pos),x+off,y+37,19,WHITE,True,'rm' if f==2295 else 'lm')
        trace=[]
        ticks={r['frame']:r for r in seen}
        for f in range(lo,2296):
            at=position_at(f)*LENGTH*BEAT
            measured=ticks.get(f)
            if measured and measured.get('condition')=='read':at+=measured['ms_along_ruler']/1000.
            trace.append((tx(f),ty(at)))
        self.d.line(trace,fill=ORANGE,width=5,joint='curve')
        for row in heard['evidence']:
            if lo<=row['frame']<=2295:
                x=tx(row['frame'])
                y=ty(row['heard_sample']/SR)
                self.spot(x,y,9,GRAPH)
                self.spot(x,y,6,GOOD)
        self.text('Film time',73,1100,21,DIM)
        self.text('The vertical scale follows the player clock. Both searches of the five bars find the pickup at 04.83.',205,1144,18,DIM)
    def make(self,name):
        before=name=='monitor'
        matches=readjson('test/'+('sound-only' if before else name)+'-matches.json')
        data=readjson('test/'+name+'-heard.json')
        display=readjson('test/'+('pickup-01.json' if before else name+'-tab.json'))
        self.text(TITLE,72,61,44)
        label='Planned motion' if before else 'Decoded '+name
        self.text(label+'     /     45.000s      48 kHz      60 fps',2005,63,22,MUTED,True,'rm')
        self.timeline()
        self.stem('music.wav','Music',322,'#9D988D')
        self.stem('effects.wav','Effects',446,'#D8744F')
        self.hits(matches)
        self.motion(data,display['readings'],before)
        path='proof/'+name+'-timing.png'
        self.base.save(path,compress_level=3)
        thumb=self.base.resize((1456,826),Image.Resampling.LANCZOS)
        thumb.save('proof/'+name+'-timing-small.png',compress_level=3)
        print(path)
if __name__=='__main__':
    budget()
    Page().make(sys.argv[1] if len(sys.argv)>1 else 'monitor')
    budget()
