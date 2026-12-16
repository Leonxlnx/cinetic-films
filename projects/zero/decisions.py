"""Small stills and isolated listening tests for the revised drawing board."""
from pathlib import Path
import math,sys
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()

def run():
    from boards import gallery
    item=sys.argv[1]
    guard.budget(Z,10)
    if item=='brush':
        gallery('brush',[0,139,145,151,499,517,530,2369,2393,2418,2439,2466,2526,2534,2583,2586],1440,2)
        from soundtrack import listening
        listening([(0,3.54),(406,3.33),(975,3.96),(1289,2.4),(2396,3.78)],alternative=True)
    elif item=='rows':
        gallery('rows',[0,140,146,151,2392,2401,2418,2439,2466,2526,2537,2578,2584,2585,2586,2587],1920,3,cached=True)
        import cv2 as cv
        cv.setNumThreads(1)
        import numpy as np
        for f in (2578,2584,2585,2586,2587):
            im=cv.imread(str(Z/'review'/f'rows-{f}.jpg'))
            primary=np.min(im,axis=2)<251
            plate=primary[465:615,814:1106].copy()
            primary[465:615,814:1106]=False
            row,col=np.where(primary)
            if len(row): print('corners',f,len(row),col.min(),row.min(),col.max(),row.max(),flush=True)
            else:print('flat',f,flush=True)
        from soundtrack import listening
        listening([(336,1.36),(766,3.8),(1405,1.93),(1688,2.44),(1912,5.49)],alternative=False)
        import spacing  # produce the numerical path chart
    elif item=='water':
        from soundtrack import listening
        listening([(0,3.194),(764,3.9),(1405,1.93),(1688,2.44),(1912,5.49)],alternative=False)
    else:raise KeyError(item)

if __name__=='__main__':run()
