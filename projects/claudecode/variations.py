"""Listen to different articulations on exactly the same change of direction."""
from roomtone import image,level
from mix import *
import retime

def meter_clip(a,sr=SR):
    e=pyln.Meter(sr,block_size=.17)
    return float(e.integrated_loudness(a))

def measure(a):
    front=bus(a,4000.,'high',3)
    top=bus(a,12000.,'high',4)
    left,right=a[:,0],a[:,1]
    y=mono(a)
    s=(left-right)*.5
    def r(q):return round(float(10.*np.log10(np.mean(q**2)+1.e-16)),2)
    return dict(level=round(meter_clip(a),2),air=r(front),edge=r(top),mid=r(y),side=r(s),
                centre=round(float(np.corrcoef(left,right)[0,1]),2),peak=round(float(decibels(mag(a))),2))

def flanks(x):
    return [measure(chunk) for chunk in np.array_split(x,3)]

def around(m,fx):
    # The pause in the arrangement is elsewhere. Here the two narrow dips
    # already sculpted in the record describe the grip and its release.
    for f,span,dip in ((2100.,71.,.61),(2171.,62.,.52)):
        n=ms(span)
        k=round(f*SPF)
        env=np.sin(np.linspace(.0,np.pi,2*n))**2
        m[k-n:k+n]*=db(-env[:,None]*dip)
    a=round(33.64*SR)
    b=round(38.60*SR)
    loud=meter_clip(m[a:b])
    take=m[a:b]*db(-14.18-loud)
    return fades(take+fx[a:b],.018,.034),sample(PULL)-a,sample(LET_GO)-a

def trial():
    source=music()
    fx=sf.read('effects.wav',dtype='float32')[0]
    versions={}
    reports={}
    focus='stereo' in sys.argv
    for version in (('contact','sweep') if focus else ('legacy','direct','contact','sweep','narrow')):
        m=Music(source)
        m.pull(colour=.07,style=version)
        y,i,j=around(m.mix,fx)
        volumes=measure(y[i:j])
        reports[version]=dict(level=measure(y),turn=volumes,shape=flanks(y[i:j]))
        versions[version]=y
        print(version,volumes,flush=True)
        guard.budget(ROOT,10)
    if focus:
        pair=[]
        for master in versions.values():
            clip=fades(master[i-ms(239):j+ms(413)].copy(),.012,.025)
            pair.extend((clip,np.zeros((ms(88),2))))
        print('stereo comparison, 48 kHz, contact then sweep')
        sf.write('proof/pressure-stereo.wav',np.concatenate(pair),SR)
        return
    exportjson('test/reverse-variations.json',reports)
    def check(name,order,area='all',mode='mono'):
        clips=[]
        for key in order:
            master=versions[key]
            if mode=='phone':
                master=bus(bus(mono(master),212.,'high',3),6350.,'low',2)
            elif mode=='discrete':
                master=np.concatenate((master[i-ms(400):j+ms(400),0],master[i-ms(400):j+ms(400),1]))
            else:master=mono(master)
            if area=='turn':master=master[i-ms(429):j+ms(394)]
            master=fades(master.copy(),.02,.04)
            v=meter_clip(master)
            clips.extend((master*db(-16.5-v),np.zeros(ms(125))))
        x=np.concatenate(clips)
        print(name,order,area,mode,len(x)/SR,flush=True)
        private(name,x,False)
    check('retime-one',['legacy','direct'])
    check('retime-two',['contact','sweep'])
    check('retime-three',['legacy','narrow'])
    check('retime-phone',['legacy','direct','contact','sweep','narrow'],'turn','phone')
    size()

if __name__=='__main__':trial()
