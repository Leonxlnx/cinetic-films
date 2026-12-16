from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from music import *
import time
class Thread(Score):
    mode=0
    def take(self,name,sec,action,target,*rest,**kw):
        base=super().take
        if not (24.0<=sec<29.5):return
        if self.mode>0:
            if name=='mouseclick1':
                kw['lp']=6963
                target-=1.52
            if name=='mouserelease1':
                kw['lp']=5641
                target-=2.76
            if action=='Down one printed line':
                if self.mode==1:
                    return base('clothBelt',sec,action,-29.4,.552,.293,.647,.861,-.161,213,7191,.076,.124,room=-17.4)
                else:
                    return base('impactWood_light_003',sec,action,-29.2,.001,
                          rate=392./281.,pan=-.161,hp=172,lp=3282,room=-17.4)
            if action=='Four wires take tension':
                if self.mode==2:target-=2.9
                if self.mode==3:return base('cloth2',sec,action,-31.85,.114,.044,.291,.861,-.382,179,4462,.046,.09,True,room=-17.4)
        return base(name,sec,action,target,*rest,**kw)
    def extra(self):
        if self.mode>=2:
            for j,hz in enumerate((293.66,349.23,392.,523.25)):
                self.take('pluck_002',27.41+.051*j,'Four printed threads '+str(j+1),-33.1-.55*j,.002,
                    rate=hz/1251.,pan=-.28+.112*j,hp=223,lp=5211,room=-17.5)
def hear():
    now=time.monotonic()
    t0=23.911;t1=29.25
    buf=Score()
    band(buf)
    crop=slice(samples(t0),samples(t1))
    rendered=[]
    for mode in range(4):
        s=Thread();s.mode=mode
        receipt(s);threaded(s);s.extra()
        y=buf.music[crop].copy()+s.effects[crop]
        room=shape(s.room[crop],7170,'lowpass')
        for d,g in [(.018,.73),(.051,.56),(.082,.42),(.136,.17)]:add(y,room,samples(d),g)
        out=fade(y,.034,.177)
        print(mode,round(float(level(np.max(np.abs(out)))),3),round(float(level(np.sqrt(np.mean(out*out)))),3))
        rendered.append(out)
    peak=max(np.max(np.abs(x)) for x in rendered)
    for i,x in enumerate(rendered):
        sf.write(D/'cache'/f'weaves-{i}.wav',x*.823/peak,FS)
    print(round(time.monotonic()-now,2))
if __name__=='__main__':hear()
