"""An edit at 129 film frames to a bar. All cuts use source downbeats and short handles."""
from audition import *
import collections
TITLE='Ae/Synch.v6'
TRACK=424
MASTER=48000
T=45.
BAR=129./60.
BPM=240./BAR
# Adjust every source phrase by the same speed. Pitch change about 25 cents.
UP=473;DOWN=480
T0=.032*UP/DOWN
ROOT=0.
LENGTH=T/BAR
# output bar, source bar, lift in dB, incoming handle in ms, outgoing handle in ms
ARR={
 'aa':[(0,0,9.,0,0),(2,12,-.9,42,10),(6,112,3.8,34,72),(8,118,2.,35,10),(10,120,-1.7,30,18),(14,143,3.1,43,59),(15,131,-1.,40,29),(18,138,3.8,73,53),(19,151,7.5,124,89)],
 'bb':[(0,8,6.,0,0),(2,10,-.3,25,11),(6,60,2.1,23,56),(10,86,-.8,39,12),(14,116,3.4,34,90),(16,132,-1.1,34,12),(19,151,7.2,144,72)],
 'cc':[(0,116,3.,0,0),(2,118,.2,35,11),(4,84,-1.,35,27),(8,128,-1.8,38,12),(12,132,-1.6,75,29),(14,136,3.,30,16),(18,140,3.5,30,12),(19,151,7.,136,24)]}
ARR.update({
 'dd':[(0,116,2.4,0,0),(2,118,.2,48,20),(4,12,-.3,25,24),(8,60,2.3,52,115),(10,86,-1.2,21,36),(12,90,-.4,36,21),(14,0,4.7,32,175),(15,131,-1.,40,29),(18,138,3.8,73,53),(19,151,7.5,124,89)],
 'ee':[(0,114,2.4,0,0),(2,12,-1.,31,18),(6,60,2.,48,96),(10,116,3.6,26,52),(12,118,.3,32,14),(14,0,5.9,19,100),(15,131,-1.,23,29),(18,138,2.3,70,43),(19,151,7.2,116,68)],
 'ff':[(0,0,6.,0,0),(1,1,1.,74,42),(2,12,-1.,31,18),(6,114,3.3,60,48),(10,118,.5,30,29),(12,132,-.8,52,34),(14,134,-.5,30,29),(16,136,2.8,42,18),(19,151,7.,106,83)]})
def decode(path,sr,stereo=True):
 cmd=['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(path),'-vn','-ar',str(sr),'-ac','2' if stereo else '1','-f','f32le','-']
 return np.frombuffer(sp.check_output(cmd),np.float32).reshape(-1,2 if stereo else 1)
def resample(y,up,down):
 return signal.resample_poly(y,up,down,axis=0,window=('kaiser',9.4)).astype('f4',copy=False)
def level(y):return 20*np.log10(1.e-8+np.sqrt(np.mean(y.astype('f8')**2)))
def db(d):return 10.**(d/20.)
def stretch(y):return resample(y,UP,DOWN)
def source(sr=MASTER,stereo=True):
 # Constant speed, with the resampled timeline indexed in integer samples.
 x=decode(private/f't{TRACK}.mp3',sr,stereo)
 return stretch(x)
def sinephase(t):
 return np.sin(np.clip(t,0.,1.)*np.pi/2.)
def curve(a,b,y0,y1):
 u=np.linspace(0.,1.,b-a)
 return y0+(y1-y0)*u*u*(3.-2.*u)
def sourcepose(plan,bar):
 h=[p for p in ARR[plan] if p[0]<=bar][-1]
 return (bar-h[0]+h[1])*240/110+.032
def weave(x,name,sr):
 n=int(T*sr)
 y=np.zeros((n,x.shape[1]),np.float32)
 entries=ARR[name]
 for i,(bar,origin,lift,lead,tail) in enumerate(entries):
  center=round((ROOT+bar*BAR)*sr)
  offset=round((T0+origin*BAR)*sr)
  first=max(center-round(lead*sr/1000.),0,center-offset)
  nexttime=(ROOT+entries[i+1][0]*BAR if i+1<len(entries) else T)
  end=min(n,round(nexttime*sr))
  last=min(int(n),end+(round(entries[i+1][4]*sr/1000.) if i+1<len(entries) else 0))
  piece=x[offset+first-center:offset+last-center]
  assert len(piece)==last-first,(i,first,center,end,last,len(piece))
  scaled=piece*db(lift)
  if i:
   joint=center+round(tail*sr/1000.)-first
   u=np.linspace(0.,1.,joint,dtype='f4')[:,None]
   # Equal power for unrelated takes, complementary cosine for continuous takes.
   same=abs(origin-entries[i-1][1]-(bar-entries[i-1][0]))<1.e-5
   power=2. if same else 1.18
   y[first:first+joint]*=sinephase(1-u)**power
   scaled[:joint]*=sinephase(u)**power
  y[first:last]+=scaled
 n0=round(sr*.003)
 y[:n0]*=np.linspace(.025,1.,n0)[:,None]
 y[-round(sr*.43):]*=np.linspace(1.,0.,round(sr*.43))[:,None]
 hp=signal.butter(2,27.,fs=sr,btype='high',output='sos')
 y=signal.sosfilt(hp,y,axis=0).astype('f4')
 return y
def savecheck(name,y,sr):
 mono=y.mean(axis=1)
 fs=16000
 if sr!=fs:mono=resample(mono,fs,sr)
 mono*=min(.965/(1.e-8+np.max(abs(mono))),db(-16.-level(mono)))
 for i,j in enumerate(range(0,len(mono),fs*15)):
  write(proof/(name+'-'+str(i)+'.wav'),mono[j:j+fs*15],fs)
def sketch(names):
 sr=16000
 x=source(sr,False)
 for name in names:
  guard.budget(proj,10)
  y=weave(x,name,sr)
  levels=[round(float(level(y[round(i*BAR*sr):round((i+1)*BAR*sr)])),1) for i in range(20)]
  print(name,'peak',round(float(max(abs(y[:,0]))),2),'levels',levels,flush=True)
  savecheck('music-'+name,y,sr)
if __name__=='__main__':sketch(sys.argv[1:] or ['aa','bb','cc'])
