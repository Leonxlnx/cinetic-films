from leaf import *
from checkprint import contact
from watch import render
from inspect_private import inspect
from boards import board

if __name__=='__main__':
 module,mode,name=sys.argv[1:4]
 mode=int(mode)
 guard.budget(HERE,10)
 report=contact(module,mode,name)
 board(name+'-arcs',[868,870,873,875,876,877,878,879,880,881,882,884],[mode],411,4,module=module)
 board(name+'-out',[917,924,932,935,938,942,945,948,951,954,957,961,965,969,974,981],[mode],394,4,module=module)
 if report['collisions'] or report['min_clearance'][0]<0 or report['min_outer_margin'][0]<0:
  raise RuntimeError('Check moving spacing against board before scoring.')
 render(module,mode,name)
 inspect(name)
 from preserve import sync
 sync(name)

