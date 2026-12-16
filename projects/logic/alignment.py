"""Private release comparisons for the tuned partial and moving bicycle.
Run through projects/queue_run.py. Nothing is written outside this project.
"""
from draw import D,OUT,CACHE,guard
from geometry import *
from level import Window,env,signal,sf,loudness,SPF,SR,normalize,levels,np
import json
import sleeve,city,portrait,rider,sprocket as sp
def write(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def registration():
    guard.budget(D,10)
    ground=[];pedal=[];spokes=[];crest=[];gaze=[];tooth=[];limbs=[]
    for f in range(DROP,2440):
        m=rider.motion(f)
        for leg in m.legs:
            limbs.extend([abs(dist(leg.hip,leg.knee)-435.),abs(dist(leg.knee,leg.ankle)-437.)])
        for arm in m.arms:
            limbs.extend([abs(dist(arm.shoulder,arm.elbow)-314.),abs(dist(arm.elbow,arm.wrist)-306.)])
        dr=roll(f+.5)-roll(f-.5)
        dp=phase(f+.5)-phase(f-.5)
        if f<2150:
            # Compare a fixed pavement joint at the tire plane to the change
            # in actual wheel phase. Keep the crank insert's scale distinct.
            a,b=[dict(city.wayside(t,city.GROUND,578,207,600))for t in (f-.5,f+.5)]
            i=min(a.keys()&b.keys(),key=lambda i:abs(a[i]-960.))
            z=1.49 if 1847<=f<1942 else BIKE_Z
            ground.append(abs((a[i]-b[i])*z/BIKE_Z-z*TIRE*dr))
        else:
            d=sleeve.crest(f+.5)[2]-sleeve.crest(f-.5)[2]
            # In world coordinates each wheel turns with the body in addition
            # to its free rotation in the frame. Check no-slip at the contact.
            crest.append(abs((sleeve.BR+sleeve.TYRE_Z)*d-sleeve.TYRE_Z*(d+dr)))
        if 2001<=f<2150:
            ix,iy=portrait.gaze(f,m)
            gaze.append(degrees(atan2(iy,ix))+m.look-5.)
        if 1847<=f<1942:
            spokes.append(degrees(dr));pedal.append(degrees(dp))
            for j in range(sp.LINK_N):
                u=(j*PITCH+phase(f)*sp.FRONT_R)%sp.LENGTH
                if sp.L1<u<sp.L1+sp.L2:
                    n=GEARS[0]
                    theta=direction(CRANK,sp.chainpoint(u))-phase(f)-sp.TOOTH_PHASE[n]
                elif u>sp.L1+sp.L2+sp.L3:
                    n=GEARS[1]
                    theta=direction(LEFT,sp.chainpoint(u))-roll(f)-sp.TOOTH_PHASE[n]
                else:continue
                tooth.append(PITCH*abs((theta*n/tau)%1.-.5))
    def bounds(a):return [min(a),max(a)]
    result=dict(crank_location_mm=CRANK,link_count=LINKS,pitch_mm=PITCH,
        loop_error_mm=abs(sp.LENGTH-LINKS*PITCH),max_roller_phase_error_mm=max(tooth),
        max_limb_error_mm=max(limbs),max_road_slip_px_per_frame=max(ground),
        max_bridge_slip_px_per_frame=max(crest),crank_deg_per_frame=bounds(pedal),
        spokes_deg_per_frame=bounds(spokes),gaze_deg_below_road_horizon=bounds(gaze),
        crank_rpm=sum(pedal)/len(pedal)*FPS/6.)
    print('Bicycle '+json.dumps(result,indent=2),flush=True)
    write('alignment.json',result)
    assert max(max(ground),max(crest),max(tooth),max(limbs))<.0001
    assert min(gaze)>0. and max(gaze)<3.15
    assert max(spokes)<180./16 and max(pedal)<180./36
def bands(x,f,lo):
    i=(f-lo)*SPF
    y=x[i+round(.029*SR):i+round(.182*SR)].mean(axis=1)
    n=65536
    a=np.abs(np.fft.rfft(y*np.hanning(len(y)),n))
    peaks=np.where((a>np.roll(a,1))&(a>np.roll(a,-1)))[0]
    return [[round(float(q*SR/n),2),round(float(20*np.log10(4*a[q]/len(y))),2)]for q in sorted(peaks,key=lambda q:-a[q])[:6]]
def sound():
    out=[];rows=[]
    lo,hi=204,649
    for v in (0.,1.,.61):
        guard.budget(D,10)
        w=Window(lo,hi);w.felt=v
        x=env(w.mix(),.008,.062)
        x,m=normalize(x,target=-17.5)
        tracks={f:bands(x,f,lo)for f in (217,255,293,331,388,426,483,540)}
        rows.append(dict(felt=v,level=m,components_hz_db=tracks))
        print('Tuning',v,tracks[217],m['integrated_lufs'],flush=True)
        out.append(signal.resample_poly(x.mean(axis=1),1,2))
        out.append(np.zeros(8640,dtype='float32'))
    sf.write(OUT/'feltABC.wav',np.concatenate(out),24000)
    write('feltABC.json',rows)
def details():
    import contacts
    contacts.angles()
    rows=[(52,1515,654),(558,1344,456),(590,865,590),(1089,1115,365),
          (388,935,533),(1890,1000,612),(1891,1000,612),(1892,1000,612),
          (1893,1000,612),(1956,1150,210),(1988,1062,448),(1999,1102,157),
          (2033,1102,157),(2055,1102,157),(2119,1102,157),(2150,673,912)]
    contacts.cropgrid('precise',rows)
if __name__=='__main__':
    sound()
    registration()
    details()
