from reel import board_frames, stills
from optics import *
import flight,film,cinema
import time, optics
def validate():
    flight.print_matches()
    for f in range(1743,2266):
        k,v=flight.uv_for(f)
        im=original(k)
        factor=im.width()/330
        bounds=[v.left,v.top,330-v.width-v.left,im.height()/factor-v.top-v.height]
        if min(bounds)<-.002 or v.width*factor<1920:
            raise ValueError(f'Projection outside the gate at {f}, with {bounds} or width={v.width*factor}')
    print('All film crops inside the actual images with at least 1920 source pixels',flush=True)
def main():
    import mix
    mix.compose()
    board_frames(film,[964,981,997,1124,1167,1173,1185,1201,1449,1608,1658,1742],'middle-b',384,3,True)
    board_frames(film,[1743,1778,1807,1808,1823,1824,1857,1872,1873,1906,1938,1939,1971,1972,
            2004,2036,2037,2069,2070,2104,2145,2167,2168,2204,2237,2253,2266,2299,2311,2325,
            2364,2373,2382,2391,2418,2463,2488,2506,2519,2528,2546,2580],'flight',448,3,True)
    optics.PRELIGHT=False
    validate()
    stills(film,[1743,1824,1872,1873,1938,1939,1971,1972,2112,2183,2408],'flight',1920,False)
    p=Camera(1920)
    t0=time.perf_counter()
    for f in (840,866):
        cinema.scene(p,f)
        print(f,'native',round((time.perf_counter()-t0)*1000,1),'ms',flush=True)
        p.save(ROOT/'proof'/f'screen-{f}.jpg')
        t0=time.perf_counter()
if __name__=='__main__':main()

