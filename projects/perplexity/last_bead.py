"""Read the last visible groups and exact cut dimensions, without rendering."""
from machine import *
import spray,finale
def test():
    for frame in range(2577,2590):
        cfg=finale.hero(frame)
        points=spray.projected(frame,cfg)
        n=len(points)
        last=max(points,key=lambda x:x[8]) if n else (0.,)*14
        print('%4d %2d   diameter %.2f alpha %.5f at %.1f,%.1f'%(
            frame,n,2.*last[7], last[8],last[0],last[1]))
    for part in ('symbol','wordmark'):
        glyph,rect=finale.actual_logo(part)
        ww=finale.SYMBOL_W if part=='symbol' else 474.
        print(part,rect,ww,ww*rect.height()/rect.width())
    print('shutter',[(f,finale.expose(f,finale.hero(f),2)['pop']) for f in (2419,2420,2539,2540,2541,2542)])
if __name__=="__main__":test()
