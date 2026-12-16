from machine import *
def patch(path,changes):
    p=P/path
    x=p.read_text(encoding="utf-8-sig")
    for a,b in changes:
        if a not in x:raise ValueError((path,a))
        x=x.replace(a,b)
    p.write_text(x,encoding="utf-8")
patch("spray.py",[("HOLD=2588.","HOLD=2584.\nTAPER=2588."),("end=smooth(f,HOLD-1.,LAST+4.)","end=smooth(f,TAPER-1.,LAST+4.)")])
patch("finale.py",[
    ("'pop':min(1.,travel),'style':4,","'pop':travel,'style':4,"),
    ("""    f=s.f
    if f>=LOCK:
        c=s.start(COAL)
        symbol(c)
        return
    register(s)""","""    # Keep one registered alpha mask through the entire reveal and hold.
    # Swapping to a second type surface here changes anti-aliasing by a
    # level. At LOCK the last liquid event is gone and the image is fixed.
    f=min(s.f,LOCK)
    register(s)"""),
    ("if f>spray.FIRST:","if spray.FIRST<f<LOCK:")])
patch("guide.py",[("'uncover',2588,2640)","'uncover',int(finale.LOCK),2640)")])
patch("film.py",[("2588,2700","int(finale.LOCK),2700")])
patch("monitor.py",[("POSTER=24","from spray import HOLD\nLOCK=int(HOLD)\nPOSTER=24"),("2588","LOCK")])
