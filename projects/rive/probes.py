"""Independent design checks before preproduction release. Only stills and audio."""
from survey import *
def stress():
    marks=[
      (158,802,527),(229,879,522),(338,939,543),(469,1174,675),
      (591,1362,825),(827,768,531),(1136,1283,544),(1316,820,830),
      (1649,650,543),(1970,894,171),(2324,1160,485),(2515,981,542)
    ]
    crop('polish-a',marks[:6],637,300)
    crop('polish-b',marks[6:],637,300)
    board('film','intent',4,385,[23,47,63,76,151,257,334,467,596,651,687,697,857,894,1307,1349,1717,1998,2198,2514])
if __name__=='__main__':
    stress()
    guard.budget(D,10)
    from auditions import trial
    trial()
