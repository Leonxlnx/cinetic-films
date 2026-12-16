"""Trace contact in sample, waveform and camera coordinates without drawing."""
from mathcut import *
import turn,opening
from clocking import LENGTH,BEAT,stamp
import numpy as np

def old(t):
    return lerp(.578+(t-327.)/(60.*LENGTH*BEAT),turn.CENTER,wind(391.,402.,t))

def hermite(t):
    early=386.
    end=opening.PICK_UP
    start=old(early)
    span=end-early
    if t<=early:return old(t)
    if t>=end:return turn.CENTER
    z=(t-early)/span
    return (start+(turn.CENTER-start)*(10.*z**3-15.*z**4+6.*z**5)+
            span/(60.*LENGTH*BEAT)*(z-6.*z**3+8.*z**4-3.*z**5))

def measure(name,trajectory):
    saved=opening.fraction
    stop=opening.PICK_UP
    try:
        opening.fraction=trajectory
        def state(t):
            head=turn.frac(t)
            cursor=turn.cursor_xy(t)
            tip=turn.player_pose(t)(160.+1600.*head,turn.CY)
            error=math.dist(tip,cursor)
            angle=turn.rotation(t)
            return (t,head*1600.+160.,error,*tip,*cursor,angle)
        points=np.asarray([state(t) for t in np.arange(364.,404.,1./32.)])
        centre=points[int((stop-364)*32)]
        phase=points[:,1]
        speed=np.diff(phase)*32.
        jerk=np.diff(points[:,5],n=3)*32.**3
        error=points[:,2]
        get=lambda k:points[np.argmax(error<k),0]
        anchor=state(stop)
        close=points[(points[:,0]>=stop-1.)&(points[:,0]<=stop+1.)]
        passed=points[points[:,0]<=stop,1]
        gain=float(np.abs(phase-turn.MARK).min())
        end=trajectory(stop)
        return dict(name=name,entry_x=state(320.)[1],grip_x=anchor[1],grip_sample=end*320.,
            gap=round(anchor[2],4),first_near=float(get(1.)),clock=stamp(end*LENGTH*BEAT),
            speed=[round(float(t),4) for t in (speed.min(),speed.max())],
            acceleration=float(abs(np.diff(speed)*32.).max()),
            pointer_jerk=float(abs(jerk).max()),
            speed_ratio=round(float(speed.max()*(60.*LENGTH*BEAT)/1600.),5),
            retreat=float(np.sum(-np.minimum(0.,speed)/32.)),
            approach=round(float(close[0,2]),4),depart=round(float(close[-1,2]),4),
            min_separation=gain,before=float(np.max(passed)-turn.MARK)),points
    finally:
        opening.fraction=saved

def study(tag):
    choices=[('old',old),('quintic',hermite)]
    for aperture in (.8,1.3,1.8,2.4,3.2,4.6):
        choices.append((str(aperture),lambda t,v=aperture:opening.nominal(t,aperture=v)))
    values=[]
    readings={}
    for name,motion in choices:
        data,points=measure(name,motion)
        keys=('name','first_near','gap','grip_sample','retreat','speed_ratio','acceleration','pointer_jerk','approach','entry_x')
        print(*(round(data[k],4) if type(data[k]) is float else data[k] for k in keys))
        values.append(data)
        readings[name]=points
    np.savez_compressed('test/'+tag+'.npz',**readings)
    exportjson('test/'+tag+'.json',values)
    receipt,_=measure('current',opening.fraction)
    assert receipt['retreat']<1e-5
    assert receipt['gap']<1e-5
    assert abs(receipt['speed_ratio']-1.)<.0001
    assert abs(receipt['grip_sample']-(opening.KEY_BAR+.5))<1e-5

if __name__=='__main__':study(sys.argv[1])
