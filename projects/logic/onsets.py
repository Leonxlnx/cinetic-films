"""Small auditions and isolated contact poses for the three-note pickup."""
from boards import board
from level import *
def latch():
    lo,hi=1526,1694
    first=Window(lo,hi)
    first.latch=0
    base=first.mix()-first.buses['gear']
    versions=[]
    for i in [0,1,2,3]:
        alt=Window(lo,hi)
        alt.latch=i
        alt.bicycle()
        y=base+alt.buses['gear']
        print('version',i,loudness(y))
        versions.extend([env(y,.08,.08),np.zeros((15000,2),dtype='float32')])
    menu=np.concatenate(versions)
    # One common gain because only the tiny ratchet sound changes.
    sf.write(OUT/'latches.wav',signal.resample_poly(level_for_audition(menu).mean(axis=1),1,2),24000)
def skyline():
    board('ride.overture',[1656,1657,1661,1665,1668,1669,1670,1674,1677,1678,1683,1694],
        'pickup',480,3)
def ratchet():
    lo,hi=546,683
    menu=[]
    ref=Window(lo,hi)
    y=ref.mix()-ref.buses['gear']
    print('bed',loudness(y))
    for k in (None,-26.,-20.5):
        e=Window(lo,hi)
        e.twist=k;e.bicycle()
        voice=e.buses['gear']
        take=y+voice
        print('turn',k,'voice',loudness(voice),'total',loudness(take))
        menu.extend([env(take,.04,.10),np.zeros((14000,2),dtype='float32')])
    seq=level_for_audition(np.concatenate(menu))
    sf.write(OUT/'ratchet.wav',signal.resample_poly(seq.mean(axis=1),1,2),24000)
if __name__=='__main__':
    if 'turn' in sys.argv:ratchet()
    else:latch();skyline()
