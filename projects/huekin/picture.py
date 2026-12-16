"""Frame score. Evaluation at an arbitrary fractional 60 Hz film position."""
from seal import *
def frame(c,f):
 if f<466:pulse(c,f)
 elif f<609:presentation(c,f)
 elif f<682:answer(c,f)
 elif f<734:change_rail(c,f)
 elif f<1100:hold(c,f)
 elif f<1280:press(c,f)
 elif f<1355:question(c,f)
 elif f<1724:inverse(c,f)
 elif f<1856:assign(c,f)
 elif f<2113:contexts(c,f)
 elif f<2241:painted(c,f)
 elif f<2409:argument(c,f)
 else:finale(c,min(2699.,f))
