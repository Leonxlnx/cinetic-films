"""Static type and contact decisions before the scored motion study."""
from studio import *
from render import Page,store
import sheet,finish
def point():
 result=np.zeros((4*162,4*352,3),np.uint8)
 for v in (0,1):
  p=Page(1920,v)
  print('Request',v,'period',sheet.first_stop(v))
  for j,f in enumerate((514,525,537,553)):
   guard.budget(R,10)
   shot=p(f)
   x=352*j;y=162*v
   u=int(round(sheet.first_stop(v)[0]))-304
   result[y:y+162,x:x+352]=shot[423:585,u:u+352,:3]
 for j,f in enumerate((2112,2134,2143,2193)):
  shot=p(f)
  x=352*j;y=162*2
  result[y:y+162,x:x+352]=cv.resize(shot[:324,608:1312,:3],(352,162),interpolation=cv.INTER_AREA)
 for j,f in enumerate((798,815,830,853)):
  shot=p(f)
  x=352*j;y=162*3
  result[y:y+162,x:x+352]=cv.resize(shot[:432,490:1430,:3],(352,162),interpolation=cv.INTER_AREA)
 print(store('period.jpg',result,99))
 print('Title clearance',finish.last_dot(1))
if __name__=='__main__':point()

