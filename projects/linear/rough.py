"""Early visual proofs, separate from the timed master."""
from intake import *
import time

def draw(c,idx):
    if idx==0:
        lens(c,-239,12,4.35,yaw=7,pitch=-3,roll=-1.05)
        workspace(c,cursorpos=(-184,17),amount=1,selected=1,show_media=False)
    if idx==1:
        lens(c,292,169,2.38,yaw=-4,pitch=-1.9,roll=.1)
        workspace(c,train=-36,t=2,show_list=False)
    if idx==2:
        lens(c,237,85,3.8,yaw=3.5,pitch=2,roll=.47)
        workspace(c,ti=1,hover=1,train=218,show_list=False,cursorpos=(150,109))
    if idx==3:
        lens(c,265,231,3.55,yaw=-5.4,pitch=2.8,roll=-.83)
        workspace(c,ti=1,explain=1,hover=1,train=218,cursorpos=(337,342),show_list=False,btn=1)
    if idx==4:
        lens(c,648,153,2.39,yaw=12,pitch=-6,roll=1.1)
        workspace(c,ti=1,accepted=1,cursorpos=(719,321),show_list=False,train=218,propbug=1,propprj=1)
    if idx==5:
        lens(c,0,8,2.98,yaw=0,pitch=5,roll=0)
        bay.mapview(c,4,1,-82,0,0,0)
def main():
    guard.budget(P,10)
    t0=time.perf_counter()
    for i in range(6):
        def shot(c):
            with save(c):
                draw(c,i)
            finish(c,.33,.043)
        still(shot,f'study{i}',1440)
        print(i,round(time.perf_counter()-t0,2),flush=True)
if __name__=='__main__':main()

