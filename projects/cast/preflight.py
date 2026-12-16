"""Interaction and lettering checks. These tests read geometry only."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,math
from commands import MAIL,LEFT,halfword
from again import same,second_script,rewind_x
from counter import contact
from editor import editor_content
from message import out_text,nkeys,when,key_run
from desk import values,listing_lines
from ray import ui_run,SNIPPET,BAND
from memory import HISTORY,once_text,save_text,docks
from inkbeats import first_join,reprise,arc_location,distance_table
from positions import KEYS
from ink import bounds,original,shape,TITLE,UI,words
from exposure import resting,STEPS


def copy_check():
    a,b,keyword,active=editor_content(1437)
    assert a==SNIPPET and b==BAND=="Gig invite"
    assert keyword=="ggg" and active=="keyword"
    assert editor_content(1416)[2]==""
    assert [editor_content(t)[2] for t in KEYS[0]]==["g","gg","ggg"]
    history=[]
    for second in (False,True):
        time,place=values(second)
        for event in listing_lines(second):history.insert(0,event.text)
        assert history[:2]==[place,time]
        output=a.replace("{clipboard}",history[0]).replace("{clipboard offset=1}",history[1])
        real=out_text(second)
        assert "\n".join(q.text for q in real)==output
        assert min(q.box[0] for q in real)>200
        assert nkeys(when(second)-1,second)==2
        letters=key_run(nkeys(when(second),second))
        assert letters.text==keyword
        assert tuple(q for q,r,l,z in contact(second))==tuple(letters.letters())
        assert "".join(r.text for q,r,l,z in contact(second))=="oaa"
        print(keyword,"=>",repr(output))


def logos():
    red,white=original("raycast-wordmark-dark.svg")
    l,t,r,d=bounds(red)
    l2,t2,r2,d2=bounds(white)
    assert t<=t2 and d>=d2 and l<l2 and r2>r
    assert abs(r2-l-578.89)<.04 and abs(d-t-150)<.04
    assert resting(2589) is None
    assert resting(2590)==2590 and resting(2699)==2590
    print("signature from SVG",round(r2-l,4),round(d-t,4),"profile",2590,2699)


def registration():
    # Keep one full selection and exclude the top of the following icon.
    lower=LEFT.point(0,126)[1]
    next_row=LEFT.point(0,145-11)[1]
    assert lower<1080<next_row
    half=halfword().moved(0,-149)
    assert half.part("half").box[2]<960<half.part("the").box[0]
    assert half.box[3]<LEFT.y-58
    cue=LEFT.type(ui_run("Left Half",13.83,50,107))
    assert cue.size>57
    print("Left Half",round(cue.size,3),"px   lower margin",round(1080-lower,3),"px")
    edge=rewind_x()
    assert edge-out_text()[0].box[2]>=18
    assert edge-second_script().part("new").box[2]>10
    assert second_script().part("time").box[0]-edge>10
    venue,newest,date,previous=docks()
    assert venue.text==newest.text and date.text==previous.text
    assert newest.center[1]<previous.center[1]
    # The moving type switches size but retains exactly the terminal style.
    assert venue.run.style.toward(newest.run.style,1)==newest.run.style
    assert date.run.style.toward(previous.run.style,1)==previous.run.style


def handoff():
    take=once_text().part("invite").part("it")
    give=save_text().part("it")
    p,dy,sx,sy=first_join(1164)
    arrived=take.toward(give,p).moved(0,dy)
    assert sx==sy==1 and math.dist(arrived.center,give.center)<.01
    start=second_script(1).part("new").part("e")
    finish=same().part("Same").part("e")
    def location(t):
        return arc_location(*start.center,*finish.center,reprise(t))
    trajectory=[location(i) for i in range(2241,2267)]
    travel=[math.dist(a,b) for a,b in zip(trajectory,trajectory[1:])]
    assert math.dist(trajectory[-1],finish.center)<.01
    assert travel[-1]>1. and max(travel)<67.
    print("e",round(distance_table()[-1],3),"px   peak travel",round(max(travel),3),
          "px   last step",round(travel[-1],3),"px")
    for f in (1164,2266):assert f in STEPS


def clocks():
    contacts=json.loads((ROOT/"build"/"score-H"/"report.json").read_text("utf8"))["contacts"]
    source={k["frame"] for k in contacts}
    timed=[f for group in KEYS for f in group]
    for f in timed+[102,112,122,163,405,588,648,729,850,972,1012,1164,
                    1295,1498,1670,1679,1720,1882,1943,2064,2145,2226,2266,2388,2509,2590]:
        assert f in source,f
    print(len(source),"isolated contacts")
    from recent import passage,contour
    _,_,fi,last=passage()
    assert fi.text==last.text=="fi"
    assert abs(fi.w-last.w)<.001 and abs(fi.h-last.h)<.001
    assert math.dist(contour(1653)[:2],fi.center)<.01
    assert math.dist(contour(1672)[:2],last.center)<.01
    edit=json.loads((ROOT/"edit.json").read_text("utf8"))
    assert edit[0]["frame"]==0 and edit[-1]["readable"]==2590
    assert all(0<=a["frame"]<b["frame"]<2700 for a,b in zip(edit,edit[1:]))
    probes=json.loads((ROOT/"details.json").read_text("utf8"))
    assert len(probes)==15 and probes==sorted(probes)
    assert all(0<=f<2700 and 0<=x<1920 and 0<=y<1080 for f,x,y in probes)


if __name__=="__main__":
    copy_check()
    registration()
    handoff()
    logos()
    clocks()
