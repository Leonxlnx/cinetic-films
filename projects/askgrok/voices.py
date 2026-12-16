"""Voice tests for the conversation and the two large editorial gestures."""
from transients import *
from scipy.interpolate import PchipInterpolator

def trajectory(t,knots):
    x,y=zip(*knots)
    return PchipInterpolator(x,y)(np.clip(t,x[0],x[-1])).astype('float32')

def excite(key,note,length=.185,decay=.037,bright=.36,leftover=.06):
    """
    Tuned digital filters excited by a single field transient.
    The pitch is controlled. The first millisecond retains a specific touch.
    """
    n=duration(length)
    a=np.pad(key.mono,(0,max(0,n-len(key))))[:n]
    modes=((1.,decay,1.),(2.012,decay*.62,bright),
           (3.213,decay*.43,bright*.65),(5.014,decay*.265,bright*.35))
    z=np.zeros((n,2),'float64')
    for j,(ratio,tau,amount) in enumerate(modes):
        hz=freq(note)*ratio
        r=math.exp(-1./(tau*R))
        coeff=[1.,-2.*r*math.cos(PI2*hz/R),r*r]
        value=signal.lfilter([1.],coeff,a)
        p=norm_pan(((-1)**j)*leftover*j)
        z+=unit(value)[:,None]*p*amount
    return Sound.of(z,key.attack).taper(.00075,.025).to(0.)

@functools.lru_cache(maxsize=64)
def gel(index,note,life=.032,soft=.00):
    x=move_key(index,.38+.035*(index%5),6600.)
    stroke=move_key(index+7,.65+.045*(index%5),7400.).offset(.0017)
    transient=layers(x.level(-2.8),stroke.level(-8.1))
    voice=excite(x,note,.218,life,.42,.046)
    s=nudge(freq(note-17.),.083,.005,1.9)
    return layers(transient,voice.level(-8.+1.2*soft),s.level(-8.9+soft)).to(0.)

def soft_key(index,speed=.54,note=None,wet=-16.,width=1.):
    first=move_key(index,speed,7800.).band(1600.,7300.).to(0.)
    tail=move_key(index+2,speed*.73,5600.).offset(.0051).level(-9.).pan(.06)
    voice=layers(first,tail)
    if note is not None:
        note_hit=excite(first,note,.16,.026,.29,.041)
        voice=layers(voice,note_hit.level(wet))
    return voice.narrow(width).to(0.)

def compact_voice(style,index,note,turn=1):
    if style=='a':
        return tactile(0,note,index,turn,.14*(index%5))
    if style=='b':
        return gel(index,note,.031)
    if style=='c':
        return soft_key(index,.417+.017*(index%7),note,-11.6)
    if style=='d':
        # A highly legible attack plus a short glassy tail.
        key=soft_key(index,.49+.045*(index%6),note-12,-12.1)
        low=nudge(freq(note-17),.081,.0065,1.36)
        air=overtone(note+7,.121,.023,-.1*turn,.0062,.05,glint=.19)
        return layers(key,low.level(-7.3),air.level(-12.2).offset(.003)).to(0.)
    raise KeyError(style)

def address(style='b',note=74.,number=5,rise=True,interval=.106,step=None,echo_db=-11.1):
    if step is None:step=7 if rise else -5
    start=compact_voice(style,number,note,1).pan(-.06)
    end=compact_voice(style,number+5,note+step,-1).pan(.11)
    # A quiet tuned reinforcement helps distinguish the Bot from an ordinary reply.
    ring=excite(end,note+step,.265,.059,.22,.11).level(echo_db)
    pair=layers(start,end.offset(interval).level(-1.9),ring.offset(interval+.004))
    return scatter(pair,[(.052,-21.,.19),(.113,-24.,-.18),(.181,-28.,.27)]).to(0.)

@functools.lru_cache(maxsize=48)
def grain(index):
    speed=(.22,.28,.32,.42,.51,.60,.69)[index%7]
    return move_key((index*5+3)%len(KEYS),speed,12000.).decay(.022)

def brush_cloud(n,seed,rate=315.):
    gen=np.random.default_rng(seed)
    y=np.zeros((n,2),'float32')
    for instant in gen.uniform(-.041,n/R+.041,size=round((.082+n/R)*rate)):
        item=grain(int(gen.integers(0,39)))
        if gen.random()>.58:item=item.mirror()
        volume=float(gen.normal()*.27)
        item.pan(gen.uniform(-.73,.73)).mul(volume).place(y,duration(instant))
    # Fill just the spaces between grains. Keep center texture in a mono fold.
    jitter=gen.standard_normal((n,1)).astype('float32')*.026
    jitter2=gen.standard_normal((n,2)).astype('float32')*.012
    return y+jitter+jitter2

def traveling_spectrum(y,path,sigma=.95):
    """
    Route the moving sound through overlapping octave filters.
    The gain follows the energy of the dry signal, never an instantaneous peak.
    """
    z=np.zeros_like(y)
    sum_sq=np.zeros(len(y),'float32')
    for center in (175.,340.,640.,1190.,2130.,3980.,7200.,12100.):
        b=band(y,center*.69,min(center*1.41,17000.),3)
        level=np.sqrt(np.mean(b*b,dtype='float64'))
        weight=np.exp(-.5*(np.log2(path/center)/sigma)**2).astype('float32')
        z+=weight[:,None]*b/np.float32(max(.0002,level))
        sum_sq+=weight**2
    z/=np.sqrt(np.maximum(.001,sum_sq))[:,None]
    return z.astype('float32')

def path_sound(before,after,notes,heights,pans,seed,sigma=.92,rate=320.,fold=.8):
    n=duration(before+after)
    i=duration(before)
    t=(np.arange(n)-i)/R
    movement=trajectory(t,notes)
    env=trajectory(t,heights)
    loc=trajectory(t,pans)
    dry=brush_cloud(n,seed,rate)
    wave=traveling_spectrum(dry,movement,sigma)
    out=Sound.of(wave*env[:,None],i).pan(loc).narrow(fold)
    return out.taper(.011,.013).to(0.)

@functools.lru_cache(maxsize=4)
def thread_line():
    return path_sound(.048,.48,
        ((-.048,7300.),(.085,4810.),(.42,2160.)),
        ((-.048,0.),(0.,1.),(.086,.46),(.241,.15),(.47,0.)),
        ((-.048,-.51),(.145,.26),(.46,.51)),38,.59,430.,.64)

@functools.lru_cache(maxsize=4)
def call_rush():
    # The upper and lower rows leave the name clear at the center.
    a=path_sound(.705,.27,
        ((-.705,325.),(-.5,655.),(-.16,2110.),(-.052,6520.),(.16,840.)),
        ((-.705,0.),(-.49,.16),(-.21,.56),(-.075,1.),(-.018,.43),(.09,.08),(.27,0.)),
        ((-.705,.075),(-.33,-.36),(-.04,-.61),(.27,.18)),153,.76,513.,.78)
    b=path_sound(.653,.28,
        ((-.653,520.),(-.34,940.),(-.1,1710.),(-.04,3110.),(.28,240.)),
        ((-.653,0.),(-.32,.42),(-.13,.91),(-.04,.78),(.022,.24),(.28,0.)),
        ((-.653,-.13),(-.286,.58),(-.04,.43),(.28,-.04)),163,.86,425.,.88)
    return layers(a,b.level(-.9)).to(0.)

@functools.lru_cache(maxsize=4)
def call_lock():
    a=path_sound(.042,.55,
        ((-.042,5800.),(0.,2840.),(.2,1100.),(.46,310.)),
        ((-.042,0.),(0.,1.),(.06,.68),(.19,.22),(.4,.1),(.55,0.)),
        ((-.042,.3),(.11,-.22),(.44,-.38),(.55,.02)),71,.86,412.,.8)
    return layers(a.level(-3.2),nudge(157.,.15,.016,1.72).level(-4.3)).to(0.)

def compare_voices():
    box=np.zeros((duration(12.),2),'float32')
    for i,style in enumerate('abcd'):
        at=duration(.12+2.92*i)
        address(style).to(-6.3).place(box,at)
        for k,(pause,n) in enumerate(zip((.784,1.27,1.79,2.216),(74,69,76,71))):
            compact_voice(style,9+k,n,1-2*(k%2)).to(-7.3).place(box,at+duration(pause))
    sf.write(AUD/'voices.wav',box,R,'PCM_24')

def compare_rushes():
    box=np.zeros((duration(5.2),2),'float32')
    thread_line().to(-9.).place(box,duration(.14))
    call_rush().to(-7.).place(box,duration(1.7))
    call_lock().to(-6.).place(box,duration(2.85))
    call_rush().to(-7.).place(box,duration(4.21))
    address().to(-7.).place(box,duration(4.195))
    sf.write(AUD/'voices-movement.wav',box,R,'PCM_24')
if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()
