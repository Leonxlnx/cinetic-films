"""Short listening test around the printed words. Uses the same samples as the cut."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mix as m
from mix import B,N,S,SR,take,taper,amp,tone,signal,FX,guard,ROOT,A,sf,np,ball
start=56.7;end=66.66
offset=m.at(start*B);finish=m.at(end*B)
time=m.CLOCK[offset:finish]
def env(keys):return np.interp(time,*zip(*keys)).astype('f')
master,sr=sf.read(S/'master.wav',start=offset,stop=finish,dtype='float32')
musicPath=A/'160.mp3'
with sf.SoundFile(musicPath) as f:
    seek=round(f.samplerate*(m.FIRST+(16.+start)*B))
    f.seek(seek)
    sample=signal.resample_poly(f.read(round(4.79*f.samplerate),dtype='float32'),SR,f.samplerate,axis=0)
sample=sample[:finish-offset].copy()
smooth=tone(sample,1850)
def bed(k):
    gain=env([(55,-2.4),(58,-1.7),(68,-1.8)])
    closed=env([(54.35,.03),(58,0),(68,.15)])
    for beat,lead,release,amount in [(58,.21,.23,4.),(61,.21,.28,4.),(64.9,.16,.3,3.)]:
        gain-=amount*np.exp(-((time-beat)/np.where(time<beat,lead,release))**2*1.7)
    gain-=env([(0,0.),(64.48,0.),(64.83,4.2),(65.01,4.2),(65.34,0.),(96.,0.)])
    if k==1:
        gain-=env([(57.76,0.),(57.96,2.4),(58.12,2.4),(58.37,.0),
                   (60.79,.0),(60.98,2.8),(61.10,2.8),(61.35,0.)])
    if k==2:
        gain-=env([(57.68,0.),(57.91,4.8),(58.13,4.8),(58.45,.0),
                   (60.71,.0),(60.93,4.7),(61.15,4.7),(61.4,0.)])
    return (sample+(smooth-sample)*closed[:,None])*amp(gain)[:,None]

def segment(k):
    FX[:]=.0
    take(354,54.63,'Match applause',1.185,.41,4.74,-30,.07,1.12,3200,attack=.41,release=.65)
    for i,(b,h,p) in enumerate([(58.03,1.755 if k==0 else 1.739,.34),(61.04,3.115,-.34),(64.88,1.157,.32)]):
        sample=[.744,1.234,1.694][i]
        take('dribble',b+.008,'Hard court',sample,sample-.056,sample+.332,(-21-.3*i) if k!=1 else -20.3-.17*i,p,.82+.09*i,8800,release=.108)
        ball(b,h,['Game','Set','Match'][i],([-19.,-18.6,-16.2] if k!=1 else [-17.7,-17.2,-16.2])[i],p,.91+.11*i)
        take(2083,b+.013,'Print flex',.25,.181,.69,-26,p,.79+i*.11,790)
    take(1530,59.68,'Game turns',.356,.17,.59,-27,-.11,.94,5100)
    take(1530,63.55,'Set turns',.356,.17,.59,-26,.11,1.16,5100)
    music=bed(k)
    fx=FX[offset:finish]
    out=tone(music+fx,27,'highpass')*.958
    print(k,'peak',round(float(m.dbfs(np.max(abs(out)))),2))
    for b in [58.03,61.04,64.88]:
        lo=m.at((b-start)*B)-240
        hi=lo+2400
        ratio=lambda x:np.std(x[lo:hi])
        print('  ',b,'fx/music',round(float(m.dbfs(ratio(fx)/ratio(music))),1),'dB')
    sf.write(S/('three-%d.wav'%k),taper(out,.035,.086),SR)
for k in range(3):
    guard.budget(ROOT)
    segment(k)
