from musicstudy import *
# All timings derive from the 90 BPM source's measured 128000 samples/bar.
SR=48000
N=45*SR
def arrangement(version=0):
 if version==0:return 96,[(0,1),(5,8),(12,16),(28,32),(56,60),(68,70)]
 if version==1:return 90,[(0,1),(5,8),(12,16),(28,32),(57,60),(68,70)]
 if version==2:return 96,[(0,1),(5,8),(20,24),(40,44),(56,60),(68,70)]
def edit(y,version=0):
 bpm,spans=arrangement(version)
 total=sum((b-a)*128000 for a,b in spans)
 mix=np.zeros((total,2),np.float32)
 at=0
 for i,(a,b) in enumerate(spans):
  n=(b-a)*128000
  pre=3280 if i>0 else 0
  end=0
  inpt=a*128000
  clip=y[inpt-pre:inpt+n+end].copy()
  if pre:
   x=.5-.5*np.cos(np.linspace(0,np.pi,pre,dtype='f4'))
   clip[:pre]*=x[:,None];mix[at-pre:at]*=1.-x[:,None]
  if i==0:clip*=1.33
  if i==1:clip*=.984
  if i==4:clip*=.929
  mix[at-pre:at+n+end]+=clip
  at+=n
 mix=signal.resample_poly(mix,90,bpm,axis=0,window=('kaiser',8.4))[:N].astype('f4') if bpm!=90 else mix[:N]
 mix[:190]*=np.linspace(.0,1.,190)[:,None]
 mix[-14340:]*=(np.cos(np.linspace(0.,pi/2,14340))**2)[:,None]
 return mix
def sample_edits():
 y=decode()
 for v in [0,1,2]:
  music=edit(y,v)
  for i,s in enumerate([0,15,30]):
   excerpt(f'edit{v}-{i}',music[s*SR:(s+15)*SR]*.56)
  if v==0:write(str(private/'edit-reference.wav'),SR,np.int16(np.clip(music*.59,-1,1)*32766))
 print('Built arrangement tests')
if __name__=='__main__':sample_edits()
