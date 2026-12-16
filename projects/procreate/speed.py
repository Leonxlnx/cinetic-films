from pigment import *
import pigment
def probe(name,func,n=6):
 t=time.perf_counter();u=time.process_time()
 for i in range(n):func(i)
 print(name,round((time.perf_counter()-t)/n,5),'wall',round((time.process_time()-u)/n,5),'cpu',flush=True)
def run():
 assert_budget()
 s=sk.Surface(1920,1080);c=s.getCanvas()
 print(s.imageInfo(),flush=True)
 x=get('sky')
 print(x.imageInfo(),flush=True)
 def draw(i):
  with saved(c,-50,-50,.62+i*.015):
   c.drawImage(x,0,0,pigment.Q)
 probe('tri',draw,2)
 pigment.Q=LIN
 probe('lin',draw,8)
 pigment.Q=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kNearest)
 probe('near',draw,5)
 pigment.Q=LIN
 def fleetdraw(i):
  with saved(c,-120,-50,1.08+i*.018,2):fleet(c)
 probe('loads',fleetdraw,1)
 probe('lin fleet',fleetdraw,5)
if __name__=='__main__':run()
