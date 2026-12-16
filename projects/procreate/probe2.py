from speed import *
s=sk.Surface(1920,1080);c=s.getCanvas()
pigment.Q=LIN
for k in ['sky','main','base','stem']:
 x=get(k)
 def layer(i):
  with saved(c,0,0,.87,rot):
   if k in ['base','main']:c.translate(995,668)
   plate(c,k)
 for rot in [0,-5]:
  probe(k+' deg'+str(rot),layer,3)
 arr=np.load(location(k))
 def wrap(i):
  d=1/PLATES[k][2]
  cv.warpAffine(arr,np.float32([[d,.04,0],[-.04,d,0]]),(1920,1080),flags=cv.INTER_LINEAR)
 probe(k+' cv',wrap,4)

