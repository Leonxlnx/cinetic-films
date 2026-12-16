"""Windward | measure both wind triangle orientations over the live support at each pulse."""
from wind import *
def signed(q,dim,align):
 a=q[:-1,:-1,dim:dim+2];b=q[:-1,1:,dim:dim+2]
 c=q[1:,:-1,dim:dim+2];d=q[1:,1:,dim:dim+2]
 u,v=(b-a,c-a) if not align else (c-d,b-d)
 return u[...,0]*v[...,1]-u[...,1]*v[...,0]
def live(name):
 gas=source(name)
 q=sail_mesh(name,686)
 u=q[:,:,2];v=q[:,:,3]
 i=np.clip(np.int32((u-gas.x)*gas.den),0,gas.w-1)
 j=np.clip(np.int32((v-gas.y)*gas.den),0,gas.h-1)
 return cv.dilate(gas.data[j,i,3],np.ones((3,3),np.uint8))[:-1,:-1]>32
def run():
 for name in ('main','jib'):
  active=live(name)
  summary=[]
  assert_budget()
  for f in range(690,1093):
   q=sail_mesh(name,f)
   hold=active.copy()
   for diag in range(2):
    strain=signed(q,0,diag)/signed(q,2,diag)
    strain[~hold]=1
    i,j=np.unravel_index(strain.argmin(),strain.shape)
    vals=[float(strain[i,j]),float(strain.max()),f,diag,float(q[i,j,2]),float(q[i,j,3]),int(np.sum(strain<0))]
    summary.append(vals)
  summary.sort()
  print(name,'peak compression, largest stretch, frame, second triangle flag, local x y and count negative')
  for row in summary[:5]:print(' ',np.around(row,4))
  bad=np.asarray([r for r in summary if r[-1]>0])
  if len(bad):print('inversion span',bad[:,2].min(),bad[:,2].max(),'extent',np.min(bad[:,4:6],axis=0),np.max(bad[:,4:6],axis=0))
if __name__=='__main__':
 run()
 if '--hem' in sys.argv:
  import optics
  optics.main()
