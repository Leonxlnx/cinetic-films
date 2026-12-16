"""Four signature auditions, each with a measured, finite string decay."""
import bench as b
from conduction import *
def signed(tone='B'):
 p=impulse('0363',.31,.731,.128,(221,10720),edge=.076)
 desk=tine(197.52,168,material='willow',brake=.85,duration=.38)
 light=group((0.,p.shape(-20.,.01)),(.001,desk.shape(-21.,-.04)),name='folio')
 if tone=='A':return light.shape(-20.1)
 if tone=='B':
  # Last chord, the quieter mode of the instrument one octave below.
  tail=tine(156.62,551,duration=.883,material='felt',brake=.63,tail=.224,detuning=.006)
  return group((0.,light),(.003,tail.shape(-26.5,.04)),name='low string').shape(-19.42)
 if tone=='C':
  string=resonant([(98.7,-23,.35,0),(197.56,-24,.311,.09),(313.18,-27,.3,-.13),
                    (626.35,-31,.264,.14),(941.,-37,.169,.31)])
  return group((0.,light),(.005,string),name='felt chord').shape(-19.7)
 if tone=='D':
  plate=field('2213',.475,.384,.732,.92,(372,9830),(.059,.174))
  string=tine(197.59,232,duration=1.23,material='tape',brake=.341,tail=.31)
  return group((0.,plate.shape(-20.,-.07)),(.002,string.shape(-26.,.06)),name='felled paper').shape(-20.19)
 raise ValueError(tone)
def listen():
 import mastering as m
 x=b.decode('private/effects.wav',ss=41,limit=4).copy()
 x[-round(1.817*R):]=0
 out=[]
 for label,gain in [('A',-32),('B',-35.1),('C',-36.5),('D',-33.)]:
  y=m.musical(2614,gain)[-4*R:]+x
  signed(label).mix(y,(2592-2460)/60)
  y=shaped(y,.059,.165)
  y=scaled(y,-.8)
  out.append(y)
  print(label,db(peak(y)),m.meter(y),flush=True)
 f=b.path('private/tails.wav')
 sf.write(f,np.concatenate(out),R,'PCM_24')
if __name__=='__main__':
 import os
 assert os.getenv('CINETIC_JOB_CAPPED')
 listen()
