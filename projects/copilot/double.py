"""Paired motion comparisons at identical times and sound levels."""
from export import encoder
from guard import report
from saddle import Waves,playback
from endfold import Seam,show
import argparse
from device import *

def episode(tag,st,paint,first,stop,right,temporal):
    path=ROOT/'research'/(tag+'.mp4')
    w,h=st.viewport
    proc=encoder((w*2,h),path,first,stop,mix='draft-a.wav',crf=13)
    start=time.monotonic()
    try:
        for i,k in enumerate(range(first,stop)):
            budget(ROOT)
            row=[]
            for col in (0,right):
                screen=st.lens.output(lambda t,tm:paint(st,t*60.,col),k/60.,temporal,.51)
                row.append(screen)
            proc.stdin.write(np.hstack(row))
            if i%60==0:print(tag,k,'of',stop,round((i+1)/(time.monotonic()-start),1),'fps',report(ROOT),flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():raise ValueError('Encode failed')
    print(path,round(time.monotonic()-start,1),'sec',flush=True)
def panels():
    import register_test,saddle,endfold
    register_test.panels([48,52,55,58,61,65,68],(0,2,3))
    saddle.panels([302,312,326,337,345,359,375],(0,2,3))
    endfold.panels([2328,2357,2392,2425,2452,2468,2484])

def both():
    lens=Device(640,1.5)
    st=Waves(lens)
    episode('contact-ab',st,playback,1550,1718,2,3)
    episode('saddle-ab',st,playback,1812,1991,2,3)
    final=Seam(lens)
    episode('finishing-ab',final,show,2290,2530,1,2)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--panels',action='store_true')
    a=p.parse_args()
    if a.panels:panels()
    else:both()
