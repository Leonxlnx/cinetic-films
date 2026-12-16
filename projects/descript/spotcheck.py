"""Nonconsecutive design checks against the independent, mute-viewing witness."""
from reading import *
import film
from types import SimpleNamespace
import time

def inspect(name):
    if name=='lights':
        frames=[448,493,522,539,555,573,602,719,726,1165,1315,1437,1808,1830,1941,2064]
    elif name=='ink':
        frames=[45,166,326,585,699,800,1020,1156,1240,1430,1513,1706,1802,1930,2190,2620]
    else:raise ValueError(name)
    grid,d=layer(4*(TW+8)+8,4*(TH+31)+8,INK)
    witness=Witness(SimpleNamespace(name='study-'+name,output=Path('isolated-designs')))
    for i,f in enumerate(frames):
        guard.budget(ROOT,10)
        before=time.perf_counter()
        native=film.picture(f,960)
        assert np.min(native[:,:,3])==255
        pic=cv2.resize(native,(TW,TH),interpolation=cv2.INTER_AREA)
        z=pic[:,:,:3]
        witness.observe(f,z)
        if name=='ink':
            rows=[j for j,r in enumerate(ROWS) if r['readable']<=f<r['read_until']]
            if rows:
                j=rows[0]
                yy=round(zone(j,f)[2]*Z)
                lo=min(TH-72,max(0,yy-36))
                strip=z[lo:lo+72].copy()
                print(f,compare_ink(j,f,strip),flush=True)
        x=(i%4)*(TW+8)+8
        y=(i//4)*(TH+31)+8
        d.drawImage(dataimg(pic),x,y)
        label(d,f'{f:04d}    {f/FPS:.2f} s',x+3,y+TH+15,16,CANVAS)
        print(f,round(time.perf_counter()-before,3),flush=True)
    jpg(PROOF/f'check-{name}.jpg',grid.makeImageSnapshot(),98)
    print(witness.finish(),witness.outliers,flush=True)
if __name__=='__main__':inspect(sys.argv[1])
