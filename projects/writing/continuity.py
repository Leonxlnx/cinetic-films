"""Replay a small screening strip out of order. An absolute frame must be independent of its prior shot."""
from movie import *
from receipt import save
from PIL import Image,ImageDraw
from random import Random
import master
POINTS=[
    0,58,99,100,143,165,196,226,260,273,
    318,319,382,451,522,629,630,631,633,655,
    705,735,898,900,912,917,923,931,932,979,992,1034,
    1035,1084,1226,1231,1260,1406,1574,1575,1628,1695,1755,1784,1829,
    1830,1878,2030,2031,2076,2114,2115,2153,2173,2202,2270,2314,
    2360,2402,2420,2467,2510,2530,2609
]
def compare(o):
    assert o.width%16==0 and o.width<=528
    scene=Film(o.width,2)
    order=POINTS.copy()
    Random(4027).shuffle(order)
    def shoot(f):
        budget(ROOT)
        times=shutter(f,o.density)
        raw=scene.expose(times)
        return dict(frame=f,exposures=len(times),sha256=hashlib.sha256(raw).hexdigest())
    start=clock()
    first={f:shoot(f)for f in POINTS}
    print('Chronological playback',round(clock()-start,2),flush=True)
    again={f:shoot(f)for f in order}
    mismatches=[f for f in POINTS if first[f]!=again[f]]
    report=dict(method='Chronological then shuffled frame access on the same renderer.',
                width=o.width,density=o.density,elapsed=clock()-start,chronology=first,replay=again,
                order=order,changed=mismatches,inputs=master.picture())
    save(V/'continuity.json',report)
    if mismatches:raise ValueError(('Different pixels on replay',mismatches))
    print(len(POINTS),'frames matched in both orders',round(clock()-start,2),'s')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=352)
    p.add_argument('--density',type=float,default=.211)
    compare(p.parse_args())

