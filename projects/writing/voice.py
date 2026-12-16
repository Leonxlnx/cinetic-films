"""Tuned physical punctuation. Pitch and damping follow the 80 BPM bass phrase."""
from sound import *
def write(name,a):
    y=np.asarray(a,dtype='float32')
    y=y/max(np.max(abs(y)),1.e-6)*.8
    sf.write(S/(name+'.wav'),y,R,subtype='PCM_24')
def make_dot(n,midi,level):
    # The impulse raises the pitch during the first few milliseconds of contact.
    f=440*2**((midi-69)/12.)
    t=np.arange(int(R*.715))/R
    phi=t+.36*.012*(1.-np.exp(-t/.012))+.31*.0015*(1.-np.exp(-t/.0015))
    a=1.-np.exp(-t/.00084)
    body=np.zeros_like(t)
    rng=np.random.default_rng(1161+n)
    for k,damp,l in [(1,.064,1.),(2.003,.042,.28),(2.72,.026,.13),(4.13,.015,.07),(7.9,.007,.023)]:
        body+=np.sin(2*pi*f*k*phi)*np.exp(-t/(damp*level))*l*a
    tick=rolloff(rng.normal(size=len(t)),1400,8500)*np.exp(-t/.0026)*.31*a
    tone=body+tick+np.sin(2*pi*f*.25*phi)*np.exp(-t/.038)*a*.23
    y=np.stack((tone,tone),axis=1)
    for j,dt in enumerate([.027,.041,.067,.082,.135,.205]):
        lag=round(R*dt)
        y[lag:,j%2]+=tone[:-lag]*.12*np.exp(-dt/.119)*(-1 if j in [1,2]else 1)
    write(f'dot{n}',y)
def button():
    # The 80 BPM track subdivides into 4500-sample thirty-second notes.
    # Three tiny contacts are pressed out of the same pitches as the ellipsis.
    rng=np.random.default_rng(87322)
    t=np.arange(int(1.69*R))/R
    hiss=rolloff(rng.normal(size=len(t)),140,3900)
    signal=np.zeros((len(t),2))
    for j,key in enumerate((63,70,73)):
        hz=440.*2**((key-69)/12.)
        where=.438+j*.09375
        dt=t-where
        pitch=dt+.0017*(1.-np.exp(-np.maximum(.0,dt)/.015))
        sine=2.*pi*hz*pitch
        onset=1./(1.+np.exp(-dt/.0018))
        damp=np.exp(-np.maximum(.0,dt)/.078)
        voice=np.zeros_like(t)
        for i,(multiple,amount) in enumerate([(1.,1.),(2.01,.324),(2.719,.219),(4.132,.073)]):
            n=np.sin(multiple*sine)
            v=((.36*damp+.64)*n+.074*rolloff(hiss,720,3800))
            voice+=amount*v*onset*damp**(1.+.51*i)
        ahead=np.exp(-np.power(np.minimum(dt,.0)/.021,2.))
        after=np.exp(-np.maximum(dt,.0)/.027)
        voice+=rolloff(hiss,360,2810)*.44*(ahead*after)
        pan=(j-1.)*.384+.247*np.tanh((dt-.02)*16.)
        signal[:,0]+=voice*np.sqrt(1.-pan)
        signal[:,1]+=voice*np.sqrt(1.+pan)
    tone=rolloff(signal,157,6900)
    tone*=.8/np.max(np.abs(tone))
    sf.write(source('triplet.wav'),tone,R,subtype='PCM_24')

def voice():
    button()
    for i,midi in enumerate([63,70,73,75]):make_dot(i,midi,1.3 if i==3 else .96)
    rng=np.random.default_rng(8262)
    t=np.arange(int(R*1.6))/R
    # Tension released along a line. Each neighboring mode arrives 12 ms after the last.
    mix=np.zeros((len(t),2))
    for j in range(34):
        lag=.29+j*.012
        off=t-lag
        f=311.12*[.5,1,1.5,2,3,4,6][j%7]
        phase=off+.021*(1.-np.exp(-np.maximum(off,0.)/.1))+.03*off**2
        y=np.sin(2*pi*f*phase)*np.exp(-(off/.092)**2)*(.91**(j%7))
        y+=.79*rolloff(rng.normal(size=len(t)),280,2900)*np.exp(-(off/.078)**2)
        pan=.8*(j/33.-.5)
        mix+=y[:,None]*np.sqrt((1.-pan,1.+pan))
    write('ink',mix)
    # The raised edge has a short air pressure impulse beneath the pitched dot.
    t=np.arange(int(R*1.06))/R
    ph=t+.089*(1.-np.exp(-t/.095))
    solid=np.sin(2*pi*77.78*ph)*np.exp(-t/.112)*(1.-np.exp(-t/.013))
    solid+=.18*rolloff(rng.normal(size=len(t)),230,1500)*np.exp(-t/.069)
    write('press',solid)
if __name__=='__main__':voice()
