"""Independent 128 BPM picture remix. Three production passes use the same downbeat.
Edit the dynamics and arrangement here. The original source file is read-only.
The rhythm group alternates recorded transients with an original syncopated drum track.
"""
from studio import A,D,P,Q,guard
import sys
sys.path[:0]=[str(P),str(Q)]
import numpy as np
from scipy import signal
from scipy.interpolate import PchipInterpolator
import time,os
from functools import lru_cache as memo
from sound import (Sound,R,N,T,band,recording,iridescent,layers,norm_pan,
       unit,gain,read,press_field,freq,move_key,put,ease,flick,silver,instrument,trim_env)
import soundfile as sf

def subkick(tune=43.6,snap=.061,roll=.124):
    t=np.arange(round(.378*R),dtype='float64')/R
    theta=(t*tune+.033*58*(1.-np.exp(-t/.033))+.0027*261.*(1.-np.exp(-t/.0027)))
    theta*=2*np.pi
    click=np.sin(theta*4.08+.33)*np.exp(-t/.0068)*.224
    y=np.sin(theta)*np.exp(-t/roll)+np.sin(theta*1.999)*.176*np.exp(-t/.078)
    y+=click+.041*np.sin(theta*6.831)*np.exp(-t/.064)
    y=np.tanh(y*1.222)*np.minimum(1,t/.0008)
    return Sound.of(y).band(29.,6600.).taper(.00051,.048).to(.0)

def rim(seed):
    a=iridescent(.136,seed,1300,13670,.0004,.026,.87).to(-2.2)
    short=a.speed(2.17).offset(.0039).level(-1.85)
    c=recording(3022,.5461,.004,.094,1.42,1640,12700).to(-6.9)
    t=np.arange(round(.168*R))/R
    y=np.sin(2*np.pi*(t*202.81+.0116*68.6*(1.-np.exp(-t/.0116))))
    bell=Sound.of(np.tanh(y*.91)*np.exp(-t/.0324)).band(74.,4316.).taper(.0007,.013)
    return layers(a,short,c,bell.to(-4.2).offset(.0017),press_field().speed(.72).to(-4.86)).to(0.)
def tick(seed):
    a=iridescent(.086,seed,5760,15010,.00053,.013,.93)
    k=recording(7,1.2606,.0023,.035,1.813,4400,13360).to(-6.3)
    p=recording(1250,1.819,.036,.115,1.917,6410,15800).to(-14.76)
    return layers(a,k,p).to(.0)
def rimnote(n,dur=.35):
    t=np.arange(round(R*dur))/R
    f=freq(n)
    phase=2.*np.pi*f*t
    struck=phase+.737*np.sin(phase*3.995)*np.exp(-t/.022)
    mono=np.sin(struck+.059)*np.exp(-t/.068)
    stereo=.098*np.sin(2.032*phase)*np.exp(-t/.047)
    mat=Sound.of(np.stack([mono+stereo,mono-stereo],axis=-1)).taper(.0018,.03)
    b=move_key(2,.61,5300.).to(-7.3)
    return layers(mat,b).to(.0)
def pad(upper,lower,beats=4.,on=.05,off=.73,drift=.42):
    # A quietly bowed pair of pitches, with an attack borrowed from the foil.
    duration=round(22500*beats)
    t=np.arange(duration)/R
    out=np.zeros((duration,2),'f')
    for j,key in enumerate((lower,lower+12,upper,upper+12,upper-12)):
        for phase in (-1,1):
            hz=freq(key)*2**(phase*.0034)
            x=2*np.pi*hz*t+phase*1.231*j
            z=x+drift*np.sin(.771*np.pi*t+phase*.6)
            amplitude=(.92,.432,.559,.179,.235)[j]
            y=np.sin(z)+.202*np.sin(1.9981*x-.41)+.117*np.sin(2.999*x)*np.exp(-t/1.53)
            out+=(y*amplitude)[:,None]*norm_pan(phase*.75)
    return Sound.of(out).taper(on,off).band(123.,3417.).to(0.)
def score_2step():
    mu=np.zeros((N,2),'f')
    def putnote(i,item,db,at=0):
        pos=round(22500*i)
        item.pan(at).to(db).place(mu,pos)
    k=subkick()
    small=subkick(52.,.064,.052)
    clap=[rim(783),rim(865)]
    rimset=[tick(541),tick(533),tick(74)]
    for j in range(24):
        # Keep the placid instrumental sections open on bars 1,16–18 and the end logo.
        if j in (0,15,17,23):continue
        if j==16:touched=(.0,)
        elif j in (1,3,7,10,11,12,13,14):touched=(.0,1.751,2.52) if j%2==0 else (.0,1.503,2.755)
        else:touched=(.0,2.025)
        db=-16. if j in (1,3,10,11,12,13,14) else -21.4
        if j in (4,6,9,21,22):db-=3.57
        for t in touched:
            putnote(4*j+t,k if t==.0 else small,db-(.0 if t==0. else 2.71))
        if j in (16,2,4,5,6,9,18,19,21):continue
        for i in [1,3]:
            level=-17.1 if j in (1,3,7,10,11,12,13) else -20.6
            putnote(4*j+i+.013,clap[i//2],level,.081*(i-2))
        if j==22:continue
        for i,v in enumerate((.52,.766,1.506,2.267,2.533,3.519,3.77)):
            vol=(-26.,-31.3,-24.4,-32.,-25.3,-24.3,-31.2)[i]
            putnote(j*4+v,rimset[i%3],vol+.88*np.sin(j),.25*np.sin(j*.52+i*1.627))
        if j in (1,8,11,13,14):
            putnote(4*j+.749,rimnote(55. if j==1 else 57.),-21.92,-.42)
            putnote(4*j+2.158,rimnote(59.),-23.4,.477)
    # Load-bearing air. Keep it away from both the first title and the approval pause.
    for beat,ohi,olo,db,n in [
            (-.66,71,52,-19.8,4.52),(1.19,74,55,-24.61,4.73),
            (24.1,69,50,-23.48,6.83),(31.21,71,50,-22.,5.72),
            (39.51,69,52,-24.89,6.52),(47.11,71,52,-21.92,5.83),
            (59.673,83,57,-25.15,5.83),(66.418,71,52,-24.3,4.618),
            (78.413,74,52,-21.62,5.83),(91.13,71,52,-23.02,4.77)]:
        putnote(beat,pad(ohi,olo,n,.516,.881),db)
    return mu
def filter0(x,f,p=2):
    return signal.sosfiltfilt(signal.butter(p,f,fs=R,btype='lowpass',output='sos'),x,axis=0).astype('f')
def ride(row,n=N):
    b,v=zip(*row)
    # Spline control points in the picture clock, then interpolate at the sample clock.
    return gain(np.interp(np.arange(n,dtype='float32')/T,np.arange(2701),PchipInterpolator(b,v)(np.arange(2701).clip(b[0],b[-1])))).astype('f')[:,None]
def add_space(body,accent):
    z=np.zeros_like(body)
    sends=[(0,.01,148), (607,.28,682), (849,.37,960),(1138,.23,1240),(1322,.18,1374),
           (1644,.31,1710),(1794,.22,1842),(2082,.2,2140),(2245,.28,2368),(2500,.23,2578)]
    p=band(accent,418,5465)
    for x,strength,y in sends:
        a,b=x*T,y*T
        sig=p[a:b].copy()
        n=len(sig)
        env=trim_env(n,round(n*.38),round(n*.241))
        for i,l in enumerate([.3241,.5303,.7715,1.042]):
            start=a+round(l*22500)
            k=strength*(.733**i)
            put(z,sig[:,::(-1 if i%2==0 else 1)]*env[:,None]*k,start)
    return body+z
def mix():
    st=time.perf_counter()
    if not (A/'stereo-split.wav').is_file():
        import harmonic;harmonic.prep()
    parts=read(A/'stereo-split.wav')
    assert parts.shape==(N,4)
    h,p=parts[:,:2],parts[:,2:]
    sub=filter0(h,126.)
    body=filter0(h,844.)
    high=filter0(h,3210.)
    beats=filter0(p,186.)
    low=ride([(0,-17.5),(19,-24),(50,-17),(84,-10.7),(109,-2.62),(129,-.523),
             (335,-.43),(362,-3.22),(402,-5.15),(436,-7.),(451,-.13),
             (620,-.15),(680,-.462),(696,-4.382),(713,-3.818),(735,-.33),
             (903,-.22),(1051,-.324),(1137,-.54),(1235,-5.78),(1319,-7.42),(1347,-1.11),
             (1499,-.24),(1557,-2.74),(1611,-5.42),(1683,-.74),
             (1788,.37),(1892,-.68),(2032,-.17),(2098,-.25),(2164,-1.7),(2184,-1.3),(2243,-2.921),(2256,.08),(2334,-.17),
             (2375,-.88),(2456,-.87),(2509,-1.17),(2588,.27)])
    hctl=ride([(0,-5.15),(20,-4.8),(75,-3.682),(109,-1.04),(151,-.11),(232,-.87),
               (320,-1.13),(363,-3.15),(433,-3.32),(483,-.22),
               (636,-.27),(697,-2.05),(755,-.224),(823,-1.741),(896,-2.56),(923,-1.096),
               (1002,-1.375),(1040,-2.676),(1117,-1.72),(1195,-3.68),(1301,-6.23),(1343,-4.163),(1385,-1.28),
               (1448,-1.203),(1512,-2.185),(1553,-3.164),(1598,-4.749),(1646,-5.14),
               (1683,-1.221),(1738,-1.35),(1780,-.967),(1857,-1.36),(1960,.29),(2025,-1.15),
               (2101,-1.863),(2178,-5.17),(2213,-3.631),(2251,-1.16),(2327,-.861),(2382,-1.821),
               (2418,-2.6),(2434,-1.15),(2527,-1.82),(2589,-.39),(2677,.41)])
    pctl=ride([(0,-15.8),(47,-15.5),(60,-7.23),(97,-5.12),(116,-.4),(201,-.1),
               (246,.31),(321,-.86),(350,-4.2),(401,-6.7),(413,-8.92),(428,-8.38),(451,-.34),(519,.311),
               (638,-1.156),(688,-5.83),(699,-8.73),(723,-5.5),(741,-.007),
               (830,-.12),(871,-1.092),(895,-3.817),(920,-.62),(1042,-1.238),
               (1116,-.422),(1174,-.247),(1243,-3.158),(1313,-3.27),(1351,-.897),
               (1510,-.64),(1557,-2.21),(1597,-4.54),(1612,-6.771),(1668,-1.86),
               (1699,-1.75),(1739,-.924),(1797,.308),(1843,-.3),(1860,-.511),
               (2025,.38),(2116,-.7),(2154,-3.41),(2189,-3.1),(2230,-.721),(2256,-.372),(2342,.099),
               (2374,-.34),(2407,-2.2),(2418,-1.421),(2445,-.611),(2541,.46)])
    air=ride([(0,-13.),(49,-4.85),(99,-3.312),(153,-.252),(291,-.23),
              (336,-1.74),(421,-6.51),(454,-.53),(644,.413),
              (807,-.61),(892,-3.227),(930,-1.627),(1044,-1.745),(1228,-3.916),(1320,-2.64),
              (1423,.161),(1500,-.78),(1581,-2.),(1617,-4.81),(1708,-1.31),(1744,.28),
              (1834,.131),(2029,-.57),(2102,-2.8),(2184,-3.237),(2253,-.96),(2353,.1),(2440,-1.25),(2550,-1.53),(2587,-.06)])
    song=sub*low+(body-sub)*hctl+(high-body)*hctl**1.25+(h-high)*air
    music=add_space(song+(p-beats)*pctl+beats*(.81*low+.13*pctl),p)
    mu=score_2step()
    # Maintain a strong mono anchor below 150 Hz and let the sky open a few dB further out.
    side=music-music.mean(axis=1,keepdims=True)
    band_side=filter0(side,149)
    music-=.7*band_side
    music+=.113*(side-band_side)
    for stem,x in [('kit',mu),('edit',music),('foil',music+mu)]:
        print(stem,np.max(abs(x)),20*np.log10((x*x).mean()**.5))
        sf.write(D/('bed-'+stem+'.wav'),x*trim_env(N,144,4123)[:,None],R,'FLOAT')
    print(guard.report(P),'elapsed',time.perf_counter()-st)
if __name__=='__main__':mix()
