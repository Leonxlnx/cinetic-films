"""One continuous first photograph, from the shutter into its RGB profile."""
from device import *
from rush import render
from leadscore import camera,masking,prism,Mix,meter
from bench import Bench,DOT_ON
from contact import Contact,ENTRY,MAIN
from lift import Lift
from emulsion import Emulsion,sort_time
from register import SEED_TIME
import argparse
RETURN=MAIN+SEED_TIME
EXIT=24.5
def contact_sound(m):
    cue=m.sound
    cue('switch_007',13.49,'Carry the selected sky upward',-14.14,speed=.716,pan=.155)
    cue('scratch_002',14.221,'Magnify the mask',-14.21,speed=.438,pan=.0,reverse=True,band=(310,8500))
    cue('switch_006',14.604,'Engage the contact print',-10.82,speed=.792)
    cue('park_ambience_wind.wav',14.926,'Air between the three masks',-17.92,trim=27.252,length=1.86,speed=1.359,pan=-.08,reverse=True,pin=.527,fade=(.43,.57),band=(226,11500))
    for j in range(3):
        cue('scratch_005',14.911+j*.093,'Lift sky layer '+str(j+1),-18.2+.65*j,speed=1.19-.167*j,pan=.55-.486*j,band=(508,8850))
        cue('glass_006',15.+j*.093,'First light in layer '+str(j+1),-19.71+.133*j,speed=.819+.15*j,pan=.53-.478*j)
    cue('bong_001',15.491,'Lift the negative',-13.25,speed=.381)
    cue('switch_002',15.682,'First leading edge of SKY',-13.1,speed=.857,pan=-.41)
    m.hold(14.525,.56,-2.61,.105)
    m.hold(15.439,.222,-1.92,.116)
def track(duration=EXIT):
    m=Mix(duration);m.music(186.)
    camera(m);masking(m)
    contact_sound(m)
    prism(m,MAIN)
    return m
def samples_at(t,n):
    if t<MAIN:
        if t<.861 or 2.362<t<3.72 or DOT_ON<t<6.57 or 13.819<t<14.586 or 14.779<t<15.992:return n
        if .861<=t<1.084 or 3.72<=t<3.99:return 2
        if 6.57<=t<7.21 or 7.23<t<7.77 or 8.05<t<9.01 or 9.765<t<10.64 or 10.798<t<11.61 or 11.99<t<13.45 or 13.45<=t<13.819:return max(2,n-1)
        return 1
    t-=MAIN
    if t<.84 or 2.2<t<3.52:return n
    if 3.52<=t<4.22 or 5.005<t<5.96 or 6.24<t<7.38:return max(2,n-1)
    return 1
class Through:
    def __init__(self,width=960,lens=None):
        self.lens=lens if lens is not None else Device(width)
        self.wb=Bench(self.lens)
        self.lift=Lift(self.lens)
        self.contact=Contact(self.lens,self.wb,self.lift)
        self.color=Emulsion(self.lens,peaks=True)
    def expose(self,t,tm):
        if t<ENTRY:self.wb.expose(t,tm)
        elif t<MAIN:self.contact.expose(t,tm)
        elif t<RETURN:self.lift.open(t-MAIN,tm,design=3)
        else:
            local=t-RETURN
            self.color.expose(sort_time(local),tm,live=local)
    def frame(self,k,samples=4):
        t=k/60.
        return self.lens.output(self.expose,t,samples_at(t,samples),.492 if t<MAIN else .52)
def build(a):
    if not a.picture_only:
        m=track()
        print('sfx',meter(m.sfx),'mus',meter(m.song))
        m.write(a.name)
        del m
    scene=Through(a.width)
    render(scene,a.name,a.name+'.wav',a.first,a.stop,a.samples,a.crf)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--stop',type=int,default=1470)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--name',default='through-a')
    p.add_argument('--picture-only',action='store_true')
    build(p.parse_args())
