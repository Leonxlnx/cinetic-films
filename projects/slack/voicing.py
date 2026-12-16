"""A pair of struck voices and a third made from the other two.

Each voice has a way of touching the page, a pitch contour and a series
of short sympathetic vibrations. Mae and Ravi share a fifth. Kit briefly
completes their major triad when the two waves reach the empty seat.
"""
from foley import *
NOTES=('C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B')
def Hz(m):return 440.*2**((m-69.)/12.)
def midi(hz):return 69.+12.*math.log2(hz/440.)
def note(hz):
    n=round(midi(hz));return NOTES[n%12]+str(n//12-1)
def pitch(f,t):
    hz=np.asarray(f)
    if hz.ndim:return 2.*np.pi*np.cumsum(hz)/SR
    return 2.*np.pi*hz*t
def ring(m,freq,damping,ratio=1.,time_s=.32,soft=.85,bend=.0,asp=.0):
    t=trace(time(time_s))
    f0=freq*ratio
    # Tighter, brighter attack giving way to a slower moving pitch.
    freq=f0*(1.+bend*np.exp(-t*36.)+asp*np.exp(-t*113.))
    angle=pitch(freq,t)+.25*m
    gain=1.-np.exp(-t*(880.+239.*m)*soft)
    body=gain*np.exp(-t*damping*(1.+.117*m))
    return np.sin(angle)*body

def tongue(id=0,take=0,m=None,voice=1.,mute=1.):
    if m is None:m=[57.,64.,61.][id]
    if take==1:m-=5
    h=Hz(m)
    dur=(.36,.41,.42)[id]*mute
    t=trace(time(dur))
    rows=((1.,.51,.19,.075,.092,.043,.018),(.92,.44,.155,.16,.078,.042,.022),(.95,.50,.23,.09,.08,.04,.021))
    # Modal ties differ by touch. The bright reed deliberately varies from
    # exact harmonics at the start; the relaxed body returns to the note.
    ratios=((1.,2.,3.012,4.027,5.074,6.12,8.35),(1.,2.016,3.027,4.025,5.064,7.144,9.21),
            (1.,2.,3.02,4.02,5.09,6.11,7.29))
    bends=(.28,.13,.171)
    out=np.zeros_like(t)
    for k,(ratio,a) in enumerate(zip(ratios[id],rows[id])):
        spacing=(ratio**1.012 if take==1 else ratio)
        if take==2 and k>0:spacing*=1.08+(.024 if k%2 else -.013)
        dam=(21.,16.,18.)[id]/mute
        soft=(.76,1.,.8)[id]
        if take==1:dam*=.78;soft=.66
        if take==2:dam*=1.21;soft=1.27
        out+=a*ring(k,h,dam,spacing,dur,soft,bends[id]*(.25 if take==2 else .8),.264*voice)
    # The formant sits across harmonics of both notes.
    body=[682.,1017.,839.][id]
    out+=.223*ring(2,body,51.,1.,dur,1.67,-.089,.09)
    out+=.12*ring(3,body*2.7,79.,1.,dur,1.67,.039,.08)
    out=np.tanh(out*1.04)
    out=fades(filt(out,(75.,5600.)),.75,28.)
    comp=dict(source='original',model='tongue',member=id,take=take,midi=m,strike=voice,damping=mute)
    return Sound(pan(out),[comp])

def speak(id,take=0,mode='small',shift=0):
    # The timing corresponds to each pressure front on screen. Play 2–3
    # syllables for a full response; one partial for a passing interjection.
    p=(.48 if id else -.43) if id!=2 else .07
    strike=('switch_007','pluck_001','click_001')[id]
    speed=(.745,.432,.89)[id]*(1.11 if take==2 else 1.)
    touch=clip(strike,0.,45.,rate=speed,band=(148.,6300.),head=.27,tail=17.)
    root=(57.,64.,61.)[id]+shift
    first=tongue(id,take,root)
    parts=[(0.,0.,first.balance(-15.).place(p)),
           (.37,(-7.,-10.,-9.)[id],touch.balance(-15.).place(p*.93))]
    if mode=='long':
        # The second syllable of Blue switches pitch without crossing the bass.
        alt=(61.,69.)[id]+shift
        parts.extend([(151.,-3.85,tongue(id,take,alt,.72,.74).balance(-15.).place(p*.54)),
                      (283.,-9.47,tongue(id,take,root,.44,.53).balance(-15.).place(p*.22))])
    return assemble(*parts)

def look():
    bed,_=track(1)
    guard.budget(D,10)
    dbs=[]
    for f in (0,2,34,44,52,118,154,170,235,249,350,386,456,490,544,600,632,647,689,708,795,810,884,964,1020,1086,1136,1196,1208,1230,1260,1340,1380,1467,1500,1543,1629,1738,1844,1873,1950,2090,2116,2166,2208,2263,2333,2385,2430,2484,2548,2567):
        a=max(0,f*STEP-1440)
        x=bed[a:a+10080]
        rms=np.sqrt((x*x).mean())
        m=mono(x)
        v=np.abs(np.fft.rfft(m*np.hanning(len(m)),n=32768))
        peaks=signal.find_peaks(v,distance=14)[0]
        ranked=peaks[np.argsort(-v[peaks])]
        freq=ranked*SR/32768
        names=' '.join(f'{note(h)}' for h in freq if h>40. and h<770.)
        dbs.append(dict(frame=f,rms=fstr(db_amp(rms)),peak=fstr(db_amp(abs(m).max())),
                        notes=names.split(' ')[:4],pitch_hz=np.round(freq[:5],2).tolist()))
    print(' '.join(f"{e['frame']}:{e['rms']:.0f} "+'/'.join(e['notes'][:2]) for e in dbs))
    (D/'cache/timbre.json').write_text(json.dumps(dbs,indent=2))
    n=round(2.072*SR)
    for moment,start in enumerate((185,1187)):
        shots=[]
        for take in range(3):
            shot=Timeline()
            if moment==0:
                shot.spot(232,'Mae',speak(0,take),-17.,room=.21)
                shot.spot(246,'Ravi',speak(1,take),-17.,room=.23)
            else:
                shot.spot(1228,'Ravi',speak(1,take,'long'),-17.,room=.31)
                shot.spot(1258,'Mae',speak(0,take,'long'),-17.,room=.30)
            x=(bed*.61+shot.sum())[start*STEP:start*STEP+n]
            shots.append(fades(x,24,51))
        sf.write(D/'cache'/f'voice-{moment}.wav',np.vstack(shots),SR)
if __name__=='__main__':look()
