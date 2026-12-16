"""Numerical path tests. No frame or video rendering.

Measures pointer position in output coordinates and verifies the downstroke
and release are on the intended control in application coordinates. For the
drawn loop we check nib/line registration, speed, trim, and backdrop clearance.
"""
from pathlib import Path
import sys
import json
import math
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
import channel, room, sharedview as sv, sharing,callend,threadview
from studio import W,H
from proofword import CALL_CAMERA

def plot_data():
    h=channel.headphone(350)
    hp=(h[0]-15.,12.9,30.7,27.)
    status=(room.STATUS_LEFT,room.STATUS_TOP,room.STATUS_WIDTH,room.STATUS_HEIGHT)
    menu=(status[0],status[1]+room.STATUS_HEIGHT+13.25,192.,28.)
    confirm=(room.RW*.5-249.+401.,room.RH*.5-36.5+20.5,77.,32.)
    pencil=(sv.ARROW[0]-13.2,sv.ARROW[1]-13.2,26.4,26.4)
    leave=(callend.BUTTON[0]-34.,callend.BUTTON[1]-16.,68.,32.)
    attachments=threadview.ENTRY
    regions=(hp,status,menu,confirm,pencil,leave,attachments)
    moves=[(channel.FIRST_CLICK,'Headphones',0),(room.OFF,'Open notes',1),
          (room.CHOOSE,'Start AI notes',1),(room.START,'Start',1),
          (sv.ANNOTATE,'Pencil',2),(callend.LEAVE,'Leave',3),
          (threadview.START,'Open canvas',4)]
    def path(t,slot):
        if slot==0:
            world=channel.arrow_at(t)
            q=channel.view(t)
            return world,((world[0]-q.x)/q.z,(world[1]-q.y)/q.z)
        if slot==1:
            xy=room.point(t);return room.window(t).p(*xy),xy
        if slot==2:
            xy=sv.aim(t);return sharing.zoom(t).p(*xy),xy
        if slot==3:
            xy=callend.press_point(t);return callend.call_view(t,CALL_CAMERA).p(*xy),xy
        if slot==4:
            xy=threadview.cursor_pos(t);return threadview.thread_view(t).p(*xy),xy
        raise IndexError(slot)
    tests=[]
    for ((a,b),label,k),(rx,ry,rw,rh) in zip(moves,regions):
        p=[];m=[]
        for t in np.arange(a,b+.01,.125):
            at,local=path(t,k)
            x,y=local
            p.append(at)
            m.append(min(x-rx,rx+rw-x,y-ry,ry+rh-y))
        drift=np.asarray(p)-p[0]
        tests.append(dict(action=label,down=a,release=b,positions_px=np.round([p[0],p[-1]],2).tolist(),
              max_camera_drift=round(float(np.max(np.linalg.norm(drift,axis=-1))),3),
              inward_margin=round(float(min(m)),3)))
    movement=[]
    segments=[(321.,368.),(417.,551.),(981.,1185.),(1421.,1476.),(1901.,1956.)]
    for k,(a,b) in enumerate(segments):
        frames=np.arange(a,b+.01,.25)
        pts=np.asarray([path(t,k)[0] for t in frames])
        speed=np.linalg.norm(np.diff(pts,axis=0),axis=-1)*4.
        i=int(np.argmax(speed))
        low=pts.min(0);high=pts.max(0)
        movement.append(dict(start=a,stop=b,bounds_px=np.round([low,high],2).tolist(),
            peak=round(float(speed.max()),3),frame_at_peak=float(frames[i]),p95=round(float(np.percentile(speed,95)),3)))
    return tests,movement

def stroke():
    tx,ty,tw,th=sv.PORT
    x,y=sv.art_center(1)
    w=sv.PW
    h=w*sv.CH/sv.CW
    pts,dist=sv.samples()
    bounds=np.array([tx,ty,tx+tw,ty+th])
    pad=5.52*.5
    inner=np.stack((pts[:,0]-tx,pts[:,1]-ty,tx+tw-pts[:,0],ty+th-pts[:,1]),axis=1)-pad
    gap=np.maximum(0.,abs(pts-[x,y])-[w*.5,h*.5])
    clearance=np.linalg.norm(gap,axis=1)-pad
    a,b=sv.STROKE
    times=np.linspace(a,b,465)
    dots=np.array([sv.aim(t) for t in times])
    length=np.linalg.norm(np.diff(dots,axis=0),axis=1)
    first=np.linalg.norm(dots[0]-sv.GESTURE[0])
    last=np.linalg.norm(dots[-1]-sv.GESTURE[-1])
    width=5.52*sharing.zoom(1115.).z
    outcome=dict(port_margin=float(inner.min()),trim_margin=float(clearance.min()),
       first_tip_error=float(first),last_tip_error=float(last),max_speed=float(length.max()*8.),
       width_px=width,length=float(length.sum()))
    return {k:round(v,5) for k,v in outcome.items()}

def handoff():
    # Provenance of the pen change and its relationship to the neighbouring
    # expand control. Coordinates here are in desktop points before zoom.
    ts=np.linspace(1025.,1086.,6095)
    pts=np.asarray([sv.aim(t) for t in ts])
    i=np.searchsorted(np.maximum.accumulate(pts[:,1]),sv.PORT[1])
    start=ts[i]
    x,y=pts[i]
    # The upper-right corner of the maximum pencil footprint stays
    # below or left of the adjacent control's 16.3 pt icon.
    tail=pts[i:]+[28.75,-28.75]
    distance=np.maximum(687.-8.15-tail[:,0],tail[:,1]-(sv.ARROW[1]+8.15))
    top=sv.art_center(1)[1]-.5*sv.PW*sv.CH/sv.CW
    clearance=top-pts[:,1].max()
    assert 1032.<start<1033.
    assert distance.min()>4. and clearance>2.
    return {'switch':round(float(start),3),'position':[round(float(x),3),round(float(y),3)],
            'lower_bound_expand_clearance':round(float(distance.min()),3),
            'lower_bound_cover_clearance':round(float(clearance),3)}

def details(tests):
    import notespage as sheet
    import etch
    import registration as reg
    import proofword as pw
    import whatprint as wp
    import nextsteps as ns
    import signature as sig
    marks={g['down']:g['positions_px'][0] for g in tests}
    marks[1105]=sharing.zoom(1105.).p(*sv.aim(1105.))
    g=etch.WORD.pick('e')
    cx,cy,zx,zy,_=etch.block_position(1238.)
    marks[1238]=(cx+zx*(g.cx-etch.WORD.cx),cy+zy*(g.cy-etch.WORD.cy))
    x,y,z=pw.coordinates(1567.)
    g=pw.LATE[1]
    pressure=g.w*1.5*(reg.nip(1567.)-.5)
    marks[1567]=(x+z*(g.cx+pressure),y+z*(g.t-12.))
    marks[1755]=ns.counter(1755.)[:2]
    marks[2022]=sheet.view(2022.).p(sheet.EDGE+7.,sheet.RESULT+26.2)
    marks[2330]=wp.keyword(2330.)[:2]
    marks[2424]=(1192.,557.)
    marks[2567]=sig.location(2567.)[:2]
    result=[[int(f),int(round(x)),int(round(y))] for f,(x,y) in sorted(marks.items())]
    assert len(result)==15 and all(0<=f<2700 and 0<x<W and 0<y<H for f,x,y in result)
    (D/'details.json').write_text('[\n  '+',\n  '.join(json.dumps(q) for q in result)+'\n]\n',encoding='utf-8')
    return result

def main():
    guard.budget(D,10)
    tests,motion=plot_data()
    print('Gestures',tests,'Paths',motion,flush=True)
    stats=stroke()
    print('Stroke',stats,flush=True)
    info=dict(buttons=tests,motion=motion,stroke=stats,pen_change=handoff(),details=details(tests))
    print('Nib change',info['pen_change'],'Details',info['details'],flush=True)
    (D/'reports'/'gesture.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    assert all(t['inward_margin']>0 and t['max_camera_drift']<.1 for t in tests)
    assert stats['first_tip_error']<.01 and stats['last_tip_error']<.01
    assert min(stats['port_margin'],stats['trim_margin'])>.25
if __name__=='__main__':main()
