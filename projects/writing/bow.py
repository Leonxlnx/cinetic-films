"""Bow the three pitches with one pressure gesture. Compare using the exact master cue trims."""
from sound import *

def ribbon(t,lag,wave,hold):
    q=t-lag
    # Approach as the pitch settles. An abrupt release shortens the upper modes.
    ahead=np.exp(-np.power(np.minimum(q,.0)/wave,2.))
    after=np.exp(-np.maximum(q,.0)/hold)
    return ahead*after

def instrument(take):
    rng=np.random.default_rng(87322)
    t=np.arange(int(1.69*R))/R
    hiss=rolloff(rng.normal(size=len(t)),140,3900)
    signal=np.zeros((len(t),2))
    for j,key in enumerate((63,70,73)):
        hz=440.*2**((key-69)/12.)
        where=(.354 if take==1 else .432)+.042*j
        dt=t-where
        q=np.minimum(.0,dt)
        phase=dt+.28*(np.sqrt(q*q+.008)-sqrt(.008))
        phase+=.042*dt*np.exp(-(dt/.14)**2)
        voice=np.zeros_like(t)
        if take==1:
            for i,(multiple,amount) in enumerate([(1.,1.),(1.997,.39),(2.51,.19),(3.19,.18),(4.05,.177),(5.73,.086)]):
                contact=where+.0035*i
                v=np.cos(2.*pi*hz*multiple*phase+1.689*i)
                breath=rolloff(hiss,hz*multiple*.77,hz*multiple*1.25)
                gesture=v*.291+breath*1.77
                voice+=amount*gesture*ribbon(t,contact,.13-.012*i,.093-.006*i)
            voice+=rolloff(hiss,720,3264)*.69*ribbon(t,where,.163,.076)
        elif take==2:
            for i,(multiple,amount) in enumerate([(.5,.62),(1.,1.),(2.,.317),(4.032,.121),(6.419,.066)]):
                bowed=rolloff(hiss,hz*multiple*.841,hz*multiple*1.13)
                period=hz*multiple*phase
                shade=np.sin(2.*pi*(period+.06*np.sin(2.*pi*period*.18)))
                body=.47*shade+2.67*bowed
                voice+=amount*body*ribbon(t,where-.053+i*.011,.142-i*.012,.113-.011*i)
            voice+=rolloff(hiss,240,3110)*.56*ribbon(t,where,.074,.129)
        elif take==3:
            where=.429+j*.067
            dt=t-where
            pitch=dt+.015*(1.-np.exp(-np.maximum(.0,dt)/.048))
            sine=2.*pi*hz*pitch
            onset=1./(1.+np.exp(-dt/.007))
            damp=np.exp(-np.maximum(.0,dt)/.072)
            for i,(multiple,amount) in enumerate([(1.,1.),(2.007,.31),(3.36,.104),(5.09,.068)]):
                n=np.sin(multiple*sine)
                v=((.36*damp+.64)*n+.27*rolloff(hiss,440,2800))
                voice+=amount*v*onset*damp**(1.+.31*i)
            voice+=rolloff(hiss,240,1810)*.94*ribbon(t,where,.092,.057)
            voice+=.17*np.sin(2.*pi*hz*phase*.5)*ribbon(t,where,.159,.103)
        else:
            where=.438+j*.09375
            dt=t-where
            pitch=dt+.0017*(1.-np.exp(-np.maximum(.0,dt)/.015))
            sine=2.*pi*hz*pitch
            onset=1./(1.+np.exp(-dt/.0018))
            damp=np.exp(-np.maximum(.0,dt)/.078)
            for i,(multiple,amount) in enumerate([(1.,1.),(2.01,.324),(2.719,.219),(4.132,.073)]):
                n=np.sin(multiple*sine)
                v=((.36*damp+.64)*n+.074*rolloff(hiss,720,3800))
                voice+=amount*v*onset*damp**(1.+.51*i)
            voice+=rolloff(hiss,360,2810)*.44*ribbon(t,where,.021,.027)
        # Each pitch glides across the field with the corresponding point.
        pan=(j-1.)*.384+.247*np.tanh((dt-.02)*16.)
        signal[:,0]+=voice*np.sqrt(1.-pan)
        signal[:,1]+=voice*np.sqrt(1.+pan)
    tone=rolloff(signal,157,6900)
    tone*=.8/np.max(np.abs(tone))
    sf.write(source('bow'+str(take)+'.wav'),tone,R,subtype='PCM_24')

def variant(e,take):
    if e['source']!='ink.wav' or take==0:return e
    label=e['action']
    names={
        'A mark takes over':(1.01,-16.72,.013),
        'Flattening back into type':(.766,-22.1,.035),
        'Triplet expansion':(1.004,-20.4,.046),
        'A last optical pass':(.973,-19.23,.018),
    }
    if label not in names:return e
    out=dict(e)
    rate,gain,delta=names[label]
    out['source']='bow'+str(take)+'.wav'
    out['rate']=rate
    out['peak_db']=gain
    out['duration_s']=.96
    out['source_s']=.0
    center=.405 if take==1 else .437 if take==2 else .512
    offset=(.96-center if e['reverse'] else center)-delta
    out['source_sync_s']=offset
    out['timeline_sample']=out['frame']*(R//FPS)-round(offset*R/rate)
    if take==4 and label=='A mark takes over':
        out.update(frame=917,rate=1.,source_sync_s=.53175,timeline_sample=917*800-round(.53175*R),
                   peak_db=-15.82,pan=(.094,-.177),hp=175,lp=8050)
    return out

def proof(original,start,end,key,takes=(0,1,2)):
    a,b=round(start*R),round(end*R)
    pieces=[]
    for take in takes:
        data=np.zeros((b-a,2),'float32')
        for q in original:
            spec=variant(q,take)
            at=spec['timeline_sample']
            last=at+ceil(spec['duration_s']*R/spec['rate'])+5
            if at>=b or last<=a:continue
            y=make(spec)
            u=max(a,at)
            w=min(b,at+len(y))
            if u<w:data[u-a:w-a]+=y[u-at:w-at]
        pieces.append(trim(data,.022,.104))
    peak=max(np.max(np.abs(p)) for p in pieces)
    sf.write(C/f'ear-{key}.wav',np.concatenate(pieces)*(.89/peak),R,subtype='PCM_24')
if __name__=='__main__':
    data=json.loads((V/'a2-cues.json').read_text('utf8'))
    for i in [4]:instrument(i)
    tests={'picked':(14.168,18.127)}
    for key,(a,b)in tests.items():
        budget(ROOT)
        proof(data,a,b,key+'-bow',takes=(0,4))
        print(key,round((b-a)*3.,2))

