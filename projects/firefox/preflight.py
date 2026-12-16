from render import *
from screen import proof
import enigma,mix,verify_audio,film
import traceback
def check(t):
    try:
        paint_frame(film.act,t,608,342,True)
        return True
    except Exception as e:
        print('ERROR',t,repr(e),flush=True);return False
def go():
    enigma.make()
    dry=mix.audition('mix-B')
    try:verify_audio.examine(dry)
    except Exception:traceback.print_exc()
    proof('film',[211,217,218,237,254,279,297,298,333,343,376,380,381,382,383,384,385,386,387,388,389,390,391,392,393,394,395,400],336,4,'focus-B',672)
    proof('film',[1047,1052,1058,1069,1097,1131,1140,1148,1154,1171,1264,1291,1300,1349,1368,1393],336,4,'translate-B',672)
    proof('film',[2091,2113,2114,2129,2158,2180,2204,2208,2222,2241,2265,2276,2294,2307,2323,2355,2361,2366,2367,2381,2406,2425,2448,2476,2484,2498,2536,2581],384,4,'capture-B',768)
    proof('film',[218,279,1067,1312,2158,2361,2367,2545],544,2,'large-B',1920,True)
    p=sorted(set(list(range(0,2700,13))+[384,573,782,828,1262,1429,1627,1722,1830,1883,2114,2158,2367,2406,2582]))
    failures=[]
    for i,t in enumerate(p):
        if i%12==0:guard.budget(ROOT,10)
        if not check(t):failures.append(t)
    print('Sparse exposures',len(p),'issues',failures,flush=True)
if __name__=='__main__':go()

