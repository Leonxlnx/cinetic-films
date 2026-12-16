"""Decoded native regions for the two specific reads revised after the excerpt."""
from machine import *
from dataclasses import dataclass
@dataclass(frozen=True)
class Window:
    file:str
    x:int
    y:int
    w:int
    h:int
    frames:tuple
    columns:int
    print_size:int
    def read(self,t,picture):
        s=picture.shape[1]/1920.
        x,y,w,h=[int(coord*s) for coord in (self.x,self.y,self.w,self.h)]
        return picture[y:y+h,x:x+w].copy()

SAMPLE=[
 Window('read-first',254,718,1280,152,(520,522,523,524,525,526,527,528,529,530,532,538),2,775),
 Window('read-move',156,434,1612,420,(606,609,613,617,619,621,624,625,629,634),2,784),
 Window('read-last',125,437,1670,180,(638,640,641,642,643,644,645,646,647,648,649,650),2,810),
 Window('watch-inversion',558,148,950,380,tuple(range(2063,2075)),2,662),
 Window('watch-arrival',472,358,974,272,(2075,2079,2084,2088,2093,2107,2120,2198),2,648),
 Window('source-handoff',742,502,870,324,(488,490,492,494,495,496,497,499,501,503,505,507),3,504),
 Window('inverse',616,298,688,320,tuple(range(773,785)),3,490),
 Window('rise',556,226,808,408,(798,802,806,809,812,814,817,819,821,823,826,831),3,490),
 Window('mode',1190,494,452,222,(874,876,878,880,881,882,883,884,885,886,888,890),4,334)]
SELECTED={f for region in SAMPLE for f in region.frames}
class Frames:
    def __init__(self):
        self.cache={a.file:{} for a in SAMPLE}
    def add(self,t,picture):
        for a in SAMPLE:
            if t in a.frames:
                self.cache[a.file][t]=a.read(t,picture)
    def write(self,target,sheet):
        for a in SAMPLE:
            z=self.cache[a.file]
            assert len(z)==len(a.frames)
            sheet(z,a.frames,target/(a.file+'.jpg'),cols=a.columns,width=a.print_size)
def preview(target,path,w,frames,sheet):
    picks=sorted(SELECTED)
    collected=Frames()
    n=0
    for image in frames(path,w,picks):
        collected.add(picks[n],image)
        n+=1
    assert n==len(picks)
    collected.write(target,sheet)

