"""Quick mix auditions of the repeated accents. Same clock and sampled sources."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import tones
from score import *
from contacts import attack
RUNS=(
    (12.967,13.689,('Ruling ',)),
    (18.012,19.001,('Half-turn 3 ','Half-turn 4 ')),
    (30.725,32.284,('Axle ','Column ','Row ')))
# First rate and ratio of the two ends of each phrase.
INTERVAL={'Ruling ': (.82,4/3,7),'Half-turn 3 ':(.892,4/3,5),
          'Half-turn 4 ':(1.168,3/4,7),'Column ':(1.22,4/3,5),
          'Axle ':(.813,5/3,5),'Row ':(1.56,4/5,5)}
class Voice(Studio):
    def __init__(self,a,b,version):
        super().__init__(b-a,a)
        self.version=version
    def place(self,t,action,key,before,after,attack,rms_db=-28,speed=1.,pan=0.,
              passband=(48.,17500.),taper=(.018,.085),reverse=False):
        for prefix,(start,ratio,count) in INTERVAL.items():
            if not action.startswith(prefix):continue
            j=int(action[-1])-1
            q=j/(count-1)
            if self.version in ('b','c'):
                speed=start*(ratio**q)
            if self.version=='c':
                strength=np.sin(np.pi*q)
                if prefix.startswith('Half-turn '):
                    # The count of turning cells is 1,2,...,n,...,2,1.
                    amount=1.+min(j,count-1-j)
                    rms_db+=10.*np.log10(amount/((count+1)**2/(4.*count)))
                if prefix=='Axle ':rms_db+=1.3*(1.-strength)
                if prefix=='Ruling ':rms_db+=1.4*strength-.4
                if prefix in ('Column ','Row '):rms_db+=.87
            break
        return super().place(t,action,key,before,after,attack,rms_db,speed,pan,passband,taper,reverse)
def shaped(row):
    return tones.sample(**{k:row[k] for k in ('recording','trim','attack','speed','rms_db','pan','passband','taper','reverse')})
def energy(x,p,n=.004):
    u,v=max(0,p-at(n*.5)),min(len(x),p+at(n*.5))
    return float(20.*np.log10(rms(x[u:v])))
def band(x,cut=2900.):
    return signal.sosfilt(signal.butter(2,[cut,7900.],fs=RATE,btype='bandpass',output='sos'),x,axis=0)
def print_take(version):
    full=[];dry=[];phone=[]
    density=[]
    for a,b,families in RUNS:
        voice=Voice(a,b,version).run()
        wet=voice.mix()
        hi=band(wet)
        other=np.zeros_like(wet)
        for row in voice.rows:
            if not row['action'].startswith(families):continue
            x,p=shaped(row)
            j=row['start_sample'];k=row['attack_sample']
            n=min(len(x),len(wet)-j)
            on=attack(x,p)['relative_ms']
            other[j:j+n]+=x[:n]
            e=energy(hi,k)
            surrounding=np.mean([energy(hi,k+at(q)) for q in (-.013,-.009,.008,.013)])
            density.append(dict(marker=row['action'],time=round(a+k/RATE,6),peak=on['peak'],
                                high_ms=round(e,2),above_ambient=round(float(e-surrounding),2)))
        mini=band(wet*.5,315.).sum(axis=1,keepdims=True)
        for stack,w in [(full,wet),(dry,other*db(5.5)),(phone,mini)]:
            if stack:stack.append(np.zeros((at(.166),w.shape[1]),'f'))
            stack.append(w*fade(len(w),.012,.025))
    dest=PROJECT/'scratch'/'accents';dest.mkdir(exist_ok=True)
    for name,pieces in [('mix',full),('dry',dry),('phone',phone)]:
        x=np.concatenate(pieces,axis=0)
        if len(x)>5*RATE or abs(x).max()>=1.:raise ValueError((name,len(x),abs(x).max()))
        sf.write(dest/(version+'-'+name+'.wav'),x,RATE)
    print('take',version)
    for key in INTERVAL:
        hit=[v['above_ambient'] for v in density if v['marker'].startswith(key)]
        print(key,hit)
    (dest/(version+'.json')).write_text(json.dumps(density,indent=2))
if __name__=='__main__':print_take(sys.argv[1])
