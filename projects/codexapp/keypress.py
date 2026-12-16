"""A short comparison of key texture against the busy second phrase."""
from gestures import *
from cuecheck import *
def fingertip(press,rate=1.,length=.067,warmth=.76):
    real=mic('keys',press,rate,length,lo=201.,hi=11440.,overdrive=1.43)
    raw=real.data
    low=band(raw,254.,2867.,order=2)
    mid=band(raw,710.,3660.,order=2)
    bottom=band(raw,307.,974.,order=2)
    sharp=band(raw,2974.,7103.,order=2)
    y=.34*raw+(.26+.81*warmth)*low+.379*mid+.531*bottom+sharp*.223
    z=unit(y,1.08)
    return real.reshape(unit(np.tanh(z),1.))
def key_phrase(style):
    group=Layers()
    if style==1:
        row=[
          (0,6832,.964,-.93),(2,6937,.926,-4.71),
          (6,6214,.784,-.32),(9,6315,.931,-6.8),(11,7351,.891,-3.04),
          (15,17056,.912,-1.59),(18,17171,.818,-4.3),(22,12654,.904,-1.18)]
    elif style==2:
        row=[
          (0,6832,1.023,-.46),(3,6937,1.143,-4.67),
          (6,7351,1.094,-.83),(10,7501,1.194,-6.3),
          (14,11890,.883,-.38),(17,12027,.993,-3.89),(22,12654,1.041,-1.73)]
    elif style==3:
        row=[
          (0,21530,.794,-.31),(3,6937,.794,-4.87),
          (6,6214,.674,-1.92),(11,7351,.712,-3.1),
          (14,17056,.806,-.48),(19,17171,.713,-4.12),(22,12654,.831,-1.47)]
    else:return keys_dry(2)
    for i,(frame,ms,rate,db0) in enumerate(row):
        t=frame/60.
        p=-.132+.228*i/(len(row)-1)
        tap=fingertip(ms,rate,.093 if i%2==0 else .058,.78)
        group.add(tap,db0,t,p)
        if i%2==0:
            body=palm([12932,12734,9149,1817][(i//2)%4],1.61,.043)
            group.add(body,db0-10.67,t+.00073,p*.65)
    return scatter(group.print(clip=.96),0,-20.)
def study():
    folder=CACHE/'desk-b'
    metadata=load(folder/'levels.json')
    gain=np.load(folder/'gain.npy')
    b,_=sf.read(folder/'mix.wav',dtype='float32')
    cue=next(q for q in metadata if q['ident']=='tapmsg')
    f=cue['frame']
    ref=np.load(FX/'tapmsg.npy')
    start=cue['start']
    amp=ratio(cue['mix_level'])
    b[start:start+len(ref)]-=ref*amp*gain[start:start+len(ref)]
    labels=[]
    phone=[]
    extra=[]
    for k in range(4):
        room()
        word=key_phrase(k)
        mark=tick(f)-word.anchor
        vol=[.0,-.7,-.36,-.61][k]
        x=b.copy()
        contrib=word.data*amp*gain[mark:mark+word.length]*ratio(vol)
        x[mark:mark+word.length]+=contrib
        c=x[tick(1400):tick(1537)]
        labels.extend([trim(as_mono(c)),np.zeros(sec(.234),'f4')])
        phone.extend([trim(smallspeaker(c)),np.zeros(sec(.234),'f4')])
        extra.extend([trim(as_mono(contrib)),np.zeros(sec(.42),'f4')])
        print(k,'peak',round(db(peak(c)),1),'input rms',round(db(rms(contrib)),2),'strength',round(db(peak(contrib)),2))
    sample('distinguish',np.concatenate(labels))
    sample('distinguish-phone',np.concatenate(phone))
    sample('distinguish-only',np.concatenate(extra))
if __name__=='__main__':study()
