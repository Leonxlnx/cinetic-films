"""Give each of the 285 exposed columns one quiet tap on the real wind-up recording.

The aperture and the travelling highlight use the exact positions in gl/inset.frag.
One run is seen across the code. A corresponding sound exists in the same time.
"""
from acoustics import *
from engrave import interior
from files import BEFORE
from artwork import Atlas
from functools import lru_cache

START=677
CELLS=285
FIRST_X=240.+Atlas().text(BEFORE[11],'mono',420,0.,82).metrics(46.)[4]

@lru_cache(maxsize=3)
def passages(start_x=FIRST_X):
    cid=np.arange(CELLS)
    x=(cid+.5)*2060./CELLS-90.
    u=.056+.86*(cid+.5)/CELLS
    data=readjson('wave/record.json')
    # GL linear sampling at texel centres, for both signed sides of each column.
    peaks=np.array(data['peaks'])
    signal=np.column_stack([np.interp(u*len(peaks)-.5,np.arange(len(peaks)),v) for v in peaks.T])
    carrier=.5*signal.sum(axis=1)
    polarity=signal[:,0]-signal[:,1]
    frames=np.arange(START,746.,1./96.)
    motions=np.asarray([interior(t,46.,start_x)['uSweep'] for t in frames])
    strike,reach,spread,lit=motions.T
    mask=(x>start_x)&(x<1674.)
    columns=np.interp(np.abs(x-start_x)+88.,reach,frames)
    glint=np.interp(x,strike,frames)
    return x,carrier,polarity,columns,glint,mask,frames,lit

def pair_position(x):
    pan=(x-950.)*(.72/1030.)
    theta=(pan+1.)*np.pi/4.
    return np.stack((np.cos(theta),np.sin(theta)),axis=-1)

def pulse(field,bins,amount):
    floor=np.int32(bins)
    blend=bins-floor
    for i,w in [(0,1.-blend),(1,blend)]:
        np.add.at(field,floor+i,amount*w[:,None])

def impulses(path='opening'):
    x,carrier,phase,columns,glint,mask,frames,light=passages()
    times=columns if path=='opening' else glint
    glow=np.interp(times,frames,light)
    amp=carrier*glow
    if path!='opening':amp*=mask
    # The broad level excites both modes. Keep the signed difference as a
    # little fine texture so a perfectly periodic train cannot whistle.
    gain=.21+.57*np.tanh(4.6*phase)+.22*np.sign(phase)
    points=(times-START)*SPF
    y=np.zeros((SPF*74,2),dtype=np.float32)
    y2=np.zeros_like(y)
    payload=amp[:,None]*pair_position(x)
    pulse(y,points,payload*gain[:,None])
    pulse(y2,points,payload)
    return y,y2

def convolution(y,kernel):
    if kernel.ndim==1:kernel=kernel[:,None]
    return sg.fftconvolve(y,kernel,axes=0).astype('f')

def shine(F,direction='opening',force=.36):
    base,body=impulses(direction)
    # The same field recording heard in the full-size impact. Use the first
    # few milliseconds only. Here its facing is given by the reflected level.
    z=F.piece('2668',1814 if direction=='opening' else 1128,before=1.3,after=11.7,
               speed=.91 if direction=='opening' else 1.12,hi=810.,lo=6560.,shape=1.17)
    key=mono(z.data)
    scratch=convolution(base,key)
    scratch=bus(bus(scratch,540.,'high',3),5590.,'low',3)
    # Two short coupled resonances. The changing density already moves pitch.
    impulse=modal(739.99 if direction=='opening' else 493.88,.111,.007,.63,.36)
    singing=convolution(body,impulse)
    singing=bus(bus(singing,428.,'high',3),4400.,'low',3)
    scratch=normalize(scratch,0.)
    ringing=normalize(singing,0.)
    n=max(len(scratch),len(ringing))
    y=np.zeros((n,2),dtype='f')
    y[:len(scratch)]+=scratch
    y[:len(ringing)]+=ringing*force
    return fades(y,.031,.087)

def rill(F,source='2668'):
    # Alternate the cut and phase of the impulses. The smooth reflection
    # should never sing the near-regular repetition rate of its own grid.
    x,carrier,phase,columns,glint,mask,frames,light=passages()
    rng=np.random.default_rng(945)
    positions=np.array([280.,366.,508.,944.,999.,1128.,1669.,1733.,1814.,1889.,1983.,2255.,2314.,2379.])
    bank=mono(F.load(source))
    out=np.zeros((SPF*74,2),dtype='f')
    post=np.stack((np.sin(x/79.),np.cos(x/78.)),axis=-1)
    pan=pair_position(x)+.106*post
    raw=bus(bus(bank,920.,'high',3),5720.,'low',2)
    if source=='1106':
        positions=np.array([320.,401.,890.,1102.,1632.,1730.,1844.,2178.,2760.,3557.,4697.,5300.])
    for cid in np.where(mask)[0]:
        t=glint[cid]
        dur=ms(5.+rng.random()*12.)
        src=max(0,ms(rng.choice(positions)+rng.uniform(-1.45,.42)))
        pos=round((t-START)*SPF)
        if t<688. or t>739. or src+dur>=len(raw):continue
        atom=fades(raw[src:src+dur].copy(),.00053,.004)
        amp=(carrier[cid]+.12*abs(phase[cid]))*np.interp(t,frames,light)
        atom=normalize(atom,-3.)*rng.choice((-1.,1.))*amp
        idx=pos-ms(.58)
        out[idx:idx+dur]+=atom[:,None]*pan[cid]
    return fades(out,.013,.047)

def score_slit(F,choice):
    def go(path,db,force,send=.126):
        x=shine(F,path,force)
        F.lay(START,x,db,pan=.0,width=.97,verb=send,name='285 columns from winder 2668, '+path)
    if choice=='rise':
        go('opening',-22.9,.45)
        F.note(736,246.94,-23.4,.19,.218,.221,.66,.54,verb=.18)
    elif choice=='strike':
        go('glint',-22.6,.72,.24)
        F.air(713,366,(154,178),.93,-26.8,(-.52,.46),tag='2668',high=474.,low=5600.,verb=.17)
    elif choice=='both':
        go('opening',-24.8,.29)
        go('glint',-23.9,.58,.21)
        F.note(736,246.94,-25.1,.19,.175,.11,.62,.44,verb=.15)
    elif choice=='thin':
        go('opening',-27.,.28)
        go('glint',-25.3,.19)
    elif choice=='grain':
        go('opening',-24.8,.22)
        F.lay(START,rill(F),-24.1,pan=.0,width=.97,verb=.134,name='285 columns from winder 2668, glint')
        F.note(736,246.94,-23.8,.19,.218,.221,.66,.54,verb=.18)
    elif choice=='held':
        go('opening',-25.3,.38)
        F.lay(START,rill(F),-22.9,pan=.0,width=.92,verb=.149,name='285 columns from winder 2668, glint')
        F.air(715,366,(154,178),.93,-26.1,(-.52,.46),tag='2668',high=474.,low=5600.,verb=.17)
        F.note(736,246.94,-22.3,.19,.218,.221,.66,.54,verb=.18)
    elif choice=='grain-wood':
        go('opening',-25.1,.38)
        F.lay(START,rill(F,'1106'),-23.6,pan=.0,width=.93,verb=.161,name='285 columns from brush 1106, glint')
        F.note(736,246.94,-22.5,.19,.218,.221,.66,.54,verb=.18)
    elif choice=='weighted':
        go('opening',-25.8,.27)
        F.lay(START,rill(F),-25.1,pan=.0,width=.96,verb=.136,name='285 columns from winder 2668, glint')
        F.air(715,366,(154,178),.93,-25.7,(-.52,.46),tag='2668',high=474.,low=5600.,verb=.17)
        F.note(736,246.94,-22.3,.19,.218,.221,.66,.54,verb=.18)
    else:raise KeyError(choice)

def compare():
    from gesture import edit
    from groove import private
    guard.budget(ROOT,10)
    read=lambda p:sf.read(p,dtype='float32')[0]
    m=read('music.wav');fx=read('effects.wav')
    focus='phase' in sys.argv
    labels=('legacy','rise','grain','held','grain-wood') if focus else ('legacy','rise','strike','both','thin')
    quiet=[]
    loud=[]
    output={}
    a,b=SPF*671,SPF*765
    c,d=SPF*657,SPF*782
    print('insertion',FIRST_X,BEFORE[11])
    for key in labels:
        f=Foley()
        edit(f,key)
        new=f.finish()
        if key=='legacy':
            gain=np.sum(fx[a:b]*new[a:b])/np.sum(new[a:b]**2)
            print('production gain',decibels(gain),'subtract error',decibels(mag(fx[a:b]-new[a:b]*gain)))
        take=new*gain
        z=m+take
        gap=np.zeros((ms(96),2))
        quiet.extend((fades(take[a:b].copy(),.012,.045),gap))
        loud.extend((fades(z[c:d].copy(),.026,.041),gap))
        snap=measure(take[a:b])
        output[key]=snap
        print(key,snap)
        guard.budget(ROOT,10)
    label='phase' if focus else 'insert'
    private(label+'-edits',np.concatenate(quiet),True)
    private(label+'-mix',np.concatenate(loud),False)
    exportjson('test/aperture-'+label+'.json',output)

def measure(x):
    y=mono(x)
    rms=np.sqrt(np.mean(y*y))
    air=bus(y,4000.,'high')
    airratio=decibels(np.sqrt(np.mean(air*air))/rms)
    return dict(front=round(decibels(rms),2),bite=round(float(airratio),2))

if __name__=='__main__':compare()
