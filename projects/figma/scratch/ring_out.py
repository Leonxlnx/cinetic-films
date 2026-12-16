"""Short edit check for the last full stop. Do not write to the real master."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mix as m
from mix import B,N,S,SR,take,taper,amp,tone,signal,FX,guard,ROOT,A,sf,np
offset=m.at(85.5*B)
time=m.CLOCK[offset:]
def env(keys):return np.interp(time,*zip(*keys)).astype('f')
master,sr=sf.read(S/'master.wav',start=offset,dtype='float32')
musicPath=A/'160.mp3'
with sf.SoundFile(musicPath) as f:
    seek=round(f.samplerate*(m.FIRST+(240.+5.5)*B))
    f.seek(seek)
    sample=signal.resample_poly(f.read(dtype='float32'),SR,f.samplerate,axis=0)
sample=sample[:N-offset].copy()
if len(sample)<N-offset:sample=np.pad(sample,((0,N-offset-len(sample)),(0,0)))
taper(sample,0.,.024)
smooth=tone(sample,1850)
def bed(k):
    gain=env([(80,0.),(88,0.),(92,0.),(96,-5.)])
    closed=env([(80,.43),(89,.1)])
    if k==1:
        gain-=env([(85.81,0),(86.31,2.4),(86.74,5.1),(87.03,5.8),(87.54,2.1),(88.65,0.)])
        closed=env([(80,.43),(85.63,.222),(86.78,.71),(87.1,.57),(88.5,.1)])
    if k==2:
        gain-=env([(85.81,0.),(86.74,2.8),(87.01,4.2),(87.22,.0)])
        closed=env([(80,.43),(85.63,.222),(86.8,.51),(87.22,.1)])
    z=sample+(smooth-sample)*closed[:,None]
    return taper(z*amp(gain)[:,None],0.,.43)
reference=tone(bed(0),27,'highpass')
level=np.std(master[100000:174000])/np.std(reference[100000:174000])
print('bed',float(level))
def segment(k):
    FX[offset:]=.0
    if k==1:
        take(1530,86.61,'Period arc',.356,.08,.59,-26.,-.11,.93,5400,True)
        take(2073,86.925,'Signature',.006,0,.27,-20.,.0,1.4,5400,attack=.001)
    if k==2:
        take(1530,86.64,'Period arc',.356,.08,.59,-27.,-.11,.83,4100,True)
        take('catch',86.925,'Signature',2.236,2.171,2.539,-20.,.0,.90,7700,release=.089)
    if k==0:
        take(1530,86.84,'Reveal Figma',.356,.08,.59,-27,.13,.83,4100,True)
        take(2073,87.36,'Signature',.006,0,.27,-26.,0.,1.25,3100,attack=.001)
    out=tone(bed(k)+FX[offset:],27,'highpass')*level
    print(k,'peak',round(float(m.dbfs(np.max(abs(out)))),2))
    sf.write(S/('ring-%d.wav'%k),out,SR)
for k in range(3):
    guard.budget(ROOT)
    segment(k)
