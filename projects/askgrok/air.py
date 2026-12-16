"""Shape wide, quiet transitions with a steady center for small speakers."""
from voices import *

def wind(before,after,frequencies,shape,pan,seed,spread=.58,breadth=.94):
    n=duration(before+after)
    anchor=duration(before)
    t=(np.arange(n)-anchor)/R
    generator=np.random.default_rng(seed)
    pressure=generator.standard_normal((n,1))
    stereo=generator.standard_normal((n,2))
    clean=np.asarray(pressure+.95*stereo,dtype='float32')
    location=trajectory(t,pan)
    contour=trajectory(t,shape)
    center=trajectory(t,frequencies)
    x=traveling_spectrum(clean,center,breadth)
    return Sound.of(x*contour[:,None],anchor).pan(location).narrow(spread).taper(.018,.021).to(0.)

def voiced(before,after,pitch,shape,seed=30,broad=.50):
    n=duration(before+after)
    anchor=duration(before)
    t=(np.arange(n)-anchor)/R
    amount=trajectory(t,shape)
    f0=trajectory(t,pitch)
    gen=np.random.default_rng(seed)
    out=np.zeros((n,2),'float64')
    for j in range(23):
        ratio=2.**gen.normal(.18,broad)
        pitchbend=gen.uniform(.55,4.)
        base=f0*ratio*(1.+.037*np.cos(PI2*pitchbend*t+gen.uniform(0.,PI2)))
        q=np.cumsum(base,dtype='float64')*PI2/R
        s=np.sin(q+gen.normal(0.,PI2))
        modulation=.9+.3*np.sin(PI2*(10.+6.*gen.random())*t+gen.normal(0.,PI2))
        out+=(s*modulation)[:,None]*norm_pan(gen.uniform(-.57,.57))
    return Sound.of(out*amount[:,None],anchor).band(107.,4900.).taper(.021,.025).to(0.)

@functools.lru_cache(maxsize=2)
def split():
    trough=wind(.749,.192,
          ((-.749,316.),(-.41,610.),(-.14,1460.),(-.051,3730.),(.12,651.)),
          ((-.749,0.),(-.52,.11),(-.31,.48),(-.16,.84),(-.076,1.),(-.04,.64),(.017,.07),(.192,0.)),
          ((-.749,.16),(-.48,-.29),(-.11,-.52),(.18,.18)),89,.81,1.10)
    lift=wind(.551,.158,
          ((-.551,245.),(-.367,331.),(-.118,871.),(.034,1230.)),
          ((-.551,0.),(-.347,.21),(-.214,.47),(-.064,1.),(.017,.12),(.132,0.)),
          ((-.551,-.21),(-.21,.52),(.0,.24),(.15,-.09)),545,.92,1.16)
    note=voiced(.636,.19,
          ((-.636,126.),(-.365,187.),(-.13,251.),(-.014,302.),(.151,439.)),
          ((-.636,0.),(-.45,.32),(-.184,.69),(-.044,1.),(.008,.44),(.161,0.)),32,.6)
    return layers(trough.level(-1.3),lift.level(-3.1),note.level(-4.2),call_rush().level(-15.)).to(0.)

@functools.lru_cache(maxsize=2)
def connect():
    slip=wind(.065,.48,
            ((-.065,5200.),(.006,2530.),(.12,628.),(.35,351.)),
            ((-.065,0.),(0.,1.),(.065,.43),(.23,.22),(.47,0.)),
            ((-.065,.19),(.03,-.39),(.25,-.26),(.46,.19)),334,.71,.99)
    note=voiced(.071,.45,
            ((-.071,370.),(0.,261.),(.15,164.),(.28,135.)),
            ((-.071,0.),(-.01,.71),(.045,1.),(.19,.28),(.44,0.)),164,.77)
    return layers(slip,note.level(-2.2),nudge(163.).level(-4.4)).to(0.)

@functools.lru_cache(maxsize=2)
def line_pass():
    blur=wind(.016,.365,
           ((-.016,3800.),(.164,2100.),(.347,1280.)),
           ((-.016,0.),(.028,1.),(.117,.44),(.36,0.)),
           ((-.016,-.68),(.114,.23),(.33,.51)),38,.83,.66)
    return layers(blur,thread_line().level(-13.),soft_key(19,.43).offset(.0017).level(-4.4)).to(0.)

def audition():
    z=np.zeros((duration(6.7),2),'float32')
    line_pass().to(-7.).place(z,duration(.15))
    split().to(-6.).place(z,duration(1.7))
    connect().to(-6.).place(z,duration(2.15))
    split().to(-7.).place(z,duration(4.21))
    address('b',69.,8,True,.078,5,-18.).to(-8.).place(z,duration(4.21))
    connect().to(-9.).place(z,duration(4.66))
    address('d',62.,5,True,.088,7,-15.).to(-7.).place(z,duration(5.35))
    address('c',74.,17,False,.091,-5,-16.).to(-7.).place(z,duration(6.07))
    sf.write(AUD/'air.wav',z,R,'PCM_24')
if __name__=='__main__':audition()
