from choices import *
def study():
    folder=C/'choices'
    old=C/'master/score.wav'
    if (C/'before-pointer/score.wav').exists():old=C/'before-pointer/score.wav'
    data,rate=sf.read(old,dtype='float32')
    assert rate==RATE
    trials=[
        ('locked',[]),
        ('slate',[('tick_002',0.,.132),('click_001',.042,.084)]),
        ('crisp',[('click_001',0.,.092),('tick_002',.042,.093)]),
        ('bright',[('click_001',.00145,.103),('tick_002',.042,.079)]),
        ('key',[('tick_001',0.,.121),('click_005',.042,.089)]),
        ('quiet',[('tick_002',0.,.105),('click_001',.042,.072)]),
    ]
    all=[]
    for name,pairs in trials:
        takes=[];sonics=[]
        for i,(beat,speed,pan) in enumerate(POINTER):
            at=round((.041+beat*60/85)*RATE)
            patch=data[at-14400:at+20160].copy()
            tmp=patch.copy()
            for clip,after,gain in pairs:
                ix=14400+round(RATE*after)
                add=xfx(clip,speed,pan if after<.01 else -.43*pan,gain)
                patch[ix:ix+len(add)]+=add
            delta=patch-tmp
            patch[:480]*=np.linspace(0.,1.,480)[:,None]
            patch[-480:]*=np.linspace(1.,0.,480)[:,None]
            t=patch[14400:14400+7200]
            levels=[20*np.log10(abs(t).max()),20*np.log10(abs(resample_poly(t,4,1)).max()),20*np.log10(max(1.e-10,np.std(delta[14400:14400+720])))]
            sonics.append([round(float(v),1) for v in levels])
            takes.extend([patch,np.zeros((int(.088*RATE),2))])
        print(name,sonics)
        all.append(np.vstack(takes))
    stacked=np.vstack([np.vstack([u[i:i+38784] for u in all]) for i in [0,2*38784]])
    sf.write(folder/'pointers.wav',stacked,RATE)
    sf.write(folder/'pair-a.wav',np.vstack(all[:3]),RATE)
    sf.write(folder/'pair-b.wav',np.vstack(all[3:]),RATE)
if __name__=='__main__':study()

