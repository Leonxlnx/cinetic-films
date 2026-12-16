"""Windward | geometric checks for the matched fold, ink hole and closed-loop action."""
from flight import *
def pins(f,sc=False,shift=0.,view=None):
 p=TOP if not sc else TIE
 if view is not None:p=view
 q=ribbon_mesh('twill' if sc else 'ensign',f+shift)
 t=knot_at(p,f,sc)
 x=q[0,:,2]
 y=q[:,0,3]
 def sample(s,h):
  u=s*(139 if sc else 261)
  v=h*(9.48 if sc else 17.8)
  a=[]
  for j in (0,1):a.append(np.interp(v,y,[np.interp(u,x,row) for row in q[:,:,j]]))
  return t(*a)
 return np.array([sample(u,h) for u in (.045,.15,.25,.35,.45,.58,.72,.84,.91) for h in (-.81,0,.81)])
def fit(p,q):
 # Fit one rigid similarity to corresponding landmarks, preserving orientation.
 a=p[:,0]+p[:,1]*1j;b=q[:,0]+q[:,1]*1j
 ca=a.mean();cb=b.mean()
 z=((b-cb)*(a-ca).conjugate()).sum()/(np.abs(a-ca)**2).sum()
 r=cb-ca*z
 return Pose(r.real,r.imag,abs(z),math.degrees(math.atan2(z.imag,z.real)))
def score_cut(f,show=False):
 targets=pins(f)
 v0=(pins(f+.25)-pins(f-.25))*2.
 q0=pins(f,True)
 data=[]
 for delay in np.arange(-12,23,.5):
  q=pins(f,True,delay,ID)
  camera=fit(q,targets)
  trial=pins(f,True,delay,camera)
  v1=(pins(f+.25,True,delay,camera)-pins(f-.25,True,delay,camera))*2
  err=np.linalg.norm(targets-trial,axis=1)
  vel=np.linalg.norm(v0-v1,axis=1)
  ans=err.mean()+vel.mean()*2+abs(camera.rot)*3+abs(camera.s-12.5)*16
  data.append((ans,delay,camera,err.mean(),vel.mean()))
 data.sort(key=lambda i:i[0])
 if show:
  print('Raw f943 mismatch',np.linalg.norm(targets-q0,axis=1).mean())
  print('Optimal f943',[(round(a,2),b,c,round(d,2),round(e,2)) for a,b,c,d,e in data[:7]])
  print('No timing correction',[q for q in data if q[1]==0.])
  print('Flag seam',targets[1::3].round(1))
  print('Scarf seam',q0[1::3].round(1))
 return data[0]
def inkdot():
 x,y=MID_EYE
 for j in (1280,1285,1286,1291,1304,1314):
  a,b=pupil(CATCH,j)
  print('iris',j,round(a,1),round(b,1),tuple(round(i,2) for i in charge(j)))
 word,tx,mx,w,_,_=geometry()
 b=nibparts()[2]
 for j in (2520,2552,2565,2571,2583,2609):
  p=logo_pose(j)
  print('center',j,p(b.centerX(),b.centerY()),'eye',p(1,-4))
 print('name dot',pureword()[2:5])
def loopcheck():
 for j in (START,START+24,START+66,START+137):
  p=ship(j);q=ship(j+240)
  boat=np.linalg.norm(np.array([*p(302,-52),*p(-137,-610)])-np.array([*q(302,-52),*q(-137,-610)]))
  sail=np.max(np.abs(sail_mesh('main',j).copy()-sail_mesh('main',j+240)))
  jet=np.max(np.abs(jet_mesh(j).copy()-jet_mesh(j+240)))
  wave=np.max(np.abs(water_mesh('front',j).copy()-water_mesh('front',j+240)))
  print('loop',j,'max',max(boat,sail,jet,wave),'pupil',pupil(p,j),pupil(q,j+240))
def main():
 print('Scarf cut',score_cut(943,True))
 inkdot();loopcheck()
if __name__=='__main__':main()

