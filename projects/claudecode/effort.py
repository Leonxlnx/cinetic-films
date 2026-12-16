"""Follow the tip of the pointer, then the same patch of paper round the axis."""
from mathcut import *
from turn import Ease
import turn
import numpy as np

CURVES=(Ease(0.,0.,0.,0.),Ease(2.4,1.5,2.,1.4),Ease(5.,3.,3.5,2.9),
       Ease(7.,4.7,5.5,4.4),Ease(10.,7.1,8.,6.))
RATE=16
FR=np.arange(370.,422.+1./RATE,1./RATE)

def derivatives(values):
    def peak(v):
        return round(float(np.max(np.linalg.norm(v,axis=-1))),3)
    v=np.diff(values,axis=0)*RATE
    a=np.diff(v,axis=0)*RATE
    j=np.diff(a,axis=0)*RATE
    table=values[::RATE]
    digital=np.diff(table,axis=0,n=2)
    return dict(speed=peak(v),acceleration=peak(a),jerk=peak(j),display=peak(digital))

def sample(travel):
    saved=turn.EASE
    try:
        turn.EASE=travel
        measurements=[]
        for t in FR:
            pl=turn.player_pose(t)
            cursor=pl(*turn.hover_xy(t))
            axis=pl(turn.MARK,turn.CY)
            # Sample an actual point in a bar with negative and positive levels.
            fibre=pl(turn.MARK-55.,turn.CY+64.)
            measurements.append((*cursor,*axis,*fibre,turn.zoom(t),turn.rotation(t)))
        d=np.asarray(measurements)
        pointer=d[FR<=398.,0:2]
        pivot=d[(FR>=398.)&(FR<=414.),2:4]
        block=d[FR>=399.,4:6]
        glass=d[(FR>=396.)&(FR<=421.),6:8]
        assert np.min(np.diff(glass[:,0]))>-1.e-5
        assert np.min(np.diff(glass[:,1]))>-1.e-5
        x,y=turn.cursor_xy(397)
        u,v=turn.player_pose(397)(turn.MARK,turn.CY)
        speed=np.diff(d[:,7])*RATE
        return dict(travel=travel,pointer=derivatives(pointer),pivot=derivatives(pivot),
            block=derivatives(block),roll_deg_per_frame=round(float(speed.max()),3),
            pin_error=math.hypot(u-x,v-y)),d
    finally:
        turn.EASE=saved

def study(tag):
    rows=[]
    tables=[]
    for curve in CURVES:
        info,p=sample(curve)
        if tables:
            d=p-tables[0]
            info['deviations']=[round(float(abs(d[:,i:i+2]).max()),4) for i in range(0,8,2)]
            info['handoff_error']=round(float(abs(d[FR>=421.]).max()),6)
        assert info['pin_error']<.01
        rows.append(info)
        tables.append(p)
        print(curve,'pointer',list(info['pointer'].values()),'pivot',list(info['pivot'].values()),
              'bar',list(info['block'].values()),'rot',info['roll_deg_per_frame'],
              'deviation',info.get('deviations',''),info.get('handoff_error',''))
    np.savez_compressed('test/'+tag+'.npz',positions=FR,values=np.stack(tables))
    exportjson('test/'+tag+'.json',rows)

if __name__=='__main__':study(sys.argv[1])
