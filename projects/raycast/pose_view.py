from character import *
def samples(tag,target):
 if tag=='air':
  cases=[flight(320,t,151)for t in (.11,.347,.56,.81)]
 elif tag=='race':
  cases=[race(320,a,True)for a in (.06,.325,.63,.818)]
 elif tag=='rest':
  cases=[rest(300,lean=x,lift=y,crouch=z)for x,y,z in [(0,0,0),(7,49,0),(12,0,1.3),(-7,0,-.52)]]
 elif tag=='trot':
  cases=[race(310,p,False)for p in (.04,.28,.66,.85)]
 elif tag=='leg':
  cases=[hurdle(320,d,160,770,650)for d in (-64,108,481,768)]
 else:
  raise ValueError(tag)
 s,c=dest(2110,1320,CREAM)
 for i,g in enumerate(cases):
  a,b=i%2,i//2
  x=a*1055+495
  h=max(0,min(-g.chest.y,-g.pelvis.y)-148)
  y=b*660+544+h*1.17
  with move(c,x,y,1.22):
   draw(c,g.move(-156,0),Acting(tongue=.7))
 write_snapshot(s,D/f'proof/{target}.png')
if __name__=='__main__':samples(sys.argv[1],sys.argv[2])
