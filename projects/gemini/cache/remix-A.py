"""Second pass at the audible identity of the last three bands."""
from music import *
import music as cut
import scipy.ndimage as ndi

class Voiced(Score):
    def take(self,name,sec,action,target,*rest,**kw):
        base=super().take
        if action.startswith('Turn ') and 'strip' in action:
            row=int(action.split(' ')[1])-1
            j=int(action[-1])-1
            pan=(j-1.5)*.188
            if row==0:
                hz=(349.23,293.66,261.63,233.08)[j]
                return base('impactWood_light_003',sec,action,-31.17-.84*j,.001,.0,.147,
                    hz/281.,pan,171,4387,.0002,.087,room=-18.7)
            if row==1:
                return base('tick_002',sec,action,-34.42-.81*j,.001,rate=.821+.071*j,pan=pan,hp=253,lp=5436,room=-21.8)
            hz=(392.,523.25,698.46,932.32)[j]
            return base('pluck_002',sec,action,-33.5-.817*j,.002,.0,.148,hz/1251.,pan,195,6187,.0002,.199,room=-17.1)
        if action=='Along the face of the letters':
            return base('cloth4',sec,action,-31.27,.091,.012,.317,.711,.189,159,5539,.034,.183)
        if action=='The word follows the point':return
        if action=='Terminal point':
            return base('impactWood_light_003',sec,action,-32.11,.001,.0,.159,1.141,.51,279,5723,.0002,.069,room=-19.)
        if action=='KICK SUN returns on the downbeat':
            return base('impactSoft_heavy_004',sec,action,-23.53,.006,rate=.941,pan=-.123,hp=42,lp=2314,room=-18.7)
        if action=='Off the blue edge':
            return base('impactPlank_medium_001',36.113,action,-28.43,.024,.004,.38,.831,-.13,133,5838,.005,.163,room=-15.3)
        if action in ('The rest of the lineup returns','Three folds on the left','Printed face to reverse'):
            target-=2.7
        return base(name,sec,action,target,*rest,**kw)
class Spare(Voiced):
    """Reserve a clean beat of music for the orange row and for the pitch change."""
    def take(self,name,sec,action,target,*rest,**kw):
        base=Score.take
        if action=='The selected row takes tension':
            return base(self,name,36.03,action,-29.17,.171,.112,.314,.804,-.443,94,5197,.038,.071,True,room=-23.1)
        if action=='Off the blue edge':
            return base(self,'impactPlank_medium_001',36.113,action,-28.76,.024,.004,.217,.831,-.13,133,5838,.005,.136,room=-19.8)
        if action=='The first show opens':
            return base(self,name,36.264,action,-29.60,.038,.018,.158,.914,.199,119,5733,.053,.044,True,room=-24.)
        if action=='Three folds on the left':return
        if action.startswith('Turn 2'):
            j=int(action[-1])-1
            return base(self,'tick_002',sec,action,-36.79-2.37*j,.001,rate=.821+.071*j,pan=(j-1.5)*.188,hp=253,lp=3416,room=-26.8)
        return super().take(name,sec,action,target,*rest,**kw)
def echo(s):
    hit=s.take
    hit('computerNoise_003',36.793,'The FM color comes back',-32.72,1.497,1.291,1.735,
        .756,-.295,366,2971,.174,.241,room=-21.3)
    for i,(time,hz) in enumerate(((36.947,523.25),(37.073,783.99),(37.213,1046.5))):
        hit('pluck_001',time,'Loop at the foot of the sheet '+str(i+1),-29.1-1.13*i,.002,
            rate=hz/1320.,pan=(-.318,.34,.024)[i],hp=143,lp=6549,room=-15.1)
    hit('glass_005',42.716,'A short answer in the spark',-38.1,.001,rate=1567.98/2194.,pan=-.16,hp=223,lp=7269,room=-10.7)
def hear():
    s=Score();band(s)
    mix=[]
    for cls in (Score,Voiced,Spare):
        v=cls()
        cut.reprise(v);cut.finish_line(v)
        if cls is not Score:echo(v)
        index=slice(samples(35.62),samples(44.43))
        y=s.music[index].copy()+v.effects[index]
        room=shape(v.room[index],7170,'lowpass')
        for d,g in [(.018,.73),(.051,.56),(.082,.42),(.136,.17)]:add(y,room,samples(d),g)
        x=fade(y,.034,.177)
        mix.append(x)
    level=max(np.max(np.abs(x)) for x in mix)
    for i,x in enumerate(mix):
        sf.write(D/'cache'/f'voice-{i}.wav',x*.823/level,FS)
        print(i,round(float(np.max(np.abs(x))),4),round(float(np.mean(x*x)),6))
if __name__=='__main__':hear()
