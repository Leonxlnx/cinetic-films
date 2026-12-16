from paths import *
import subprocess as sp,soundfile as sf,json
from scipy import signal,ndimage
from fractions import Fraction
from math import *
BANK=PROJECTS/'assets'/'kenney-interface'
LEAD=.024
CHANGE=LEAD+212*BEAT
def read(file,first,count):
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','1','-filter_threads','1','-ss',str(first),'-i',str(file),'-vn',
         '-ar',str(RATE),'-ac','2','-frames:a',str(count),'-f','f32le','-']
    cmd[cmd.index('-frames:a')]='-t';cmd[cmd.index(str(count))]=str(count/RATE)
    buf=sp.check_output(cmd)
    data=np.frombuffer(buf,'f').reshape(-1,2).copy()
    if len(data)<count:data=np.pad(data,[(0,count-len(data)),(0,0)])
    return data[:count]
def shore(first,count):
    # A crossing swell, bass roar and foamy hiss with independent tails.
    # The low-passed lanes are driven continuously, avoiding a looping seam.
    rng=np.random.default_rng(32870+round(first*1000.))
    t=first+np.arange(count,dtype='f')/RATE
    banks=rng.standard_normal(size=(count,3),dtype='f')
    white=banks[:,:2]
    swell=.63+.223*np.sin(t*1.697+.63*np.sin(t*.38))
    swell+=.093*np.sin(t*3.189+1.33)+.052*np.sin(t*7.26-2.24)
    wave=signal.lfilter(np.array([.0293],'f'),np.array([1.,-.9954],'f'),banks[:,2])
    noise=signal.lfilter(np.array([.744],'f'),np.array([1.,-.941],'f'),white,axis=0)
    scatter=signal.lfilter(np.array([.0274],'f'),np.array([1.,-.987],'f'),white,axis=0)
    rise=(wave*.24+swell)[:,None]
    return (noise*.417+white*(.117+.22*rise))*rise*(1.+scatter)*.23
def db(v):return 10.**(v/20.)
def window(t,x,y):
    z=np.clip((t-x)/(y-x),0,1)
    return z*z*(3.-2.*z)
def dial(t,on,peak,off):return window(t,on,peak)*window(t,off,peak)
def band(x,lo,hi):
    return signal.sosfilt(signal.butter(2,[lo,hi],'bandpass',fs=RATE,output='sos'),x,axis=0)
def playback(x,ratio):
    r=Fraction(ratio).limit_denominator(250)
    return signal.resample_poly(x,r.denominator,r.numerator,axis=0)
class Score:
    def __init__(self,length,first):
        self.num=length*800;self.first=first
        self.t=first+np.arange(self.num,dtype='d')/(BEAT*RATE)
        self.x=np.zeros((self.num,2))
        self.ledger=[]
    def place(self,event,source,start,vol,pan=0.,speed=1.,delay=.028,room=.115,reverse=False):
        a,r=sf.read(BANK/(source+'.ogg'))
        if a.ndim==2:a=a.mean(axis=1)
        if reverse:a=a[::-1]
        a=playback(a,speed*r/RATE)
        a/=np.max(np.abs(a))
        p=(pan+1.)*pi/4.
        pair=a[:,None]*db(vol)*np.array([cos(p),sin(p)])
        i=round((start-self.first)*BEAT*RATE)
        if i>=self.num or i+len(pair)<0:return
        self.ledger.append(dict(action=event,source=source,sample=i,frame=round(i/800),
                     beat=round(float(start),5),speed=speed,pan=pan,level=vol,
                     reverse=bool(reverse),return_ms=1000.*delay,return_gain=room))
        for j,k in enumerate([i,i+round(delay*RATE),i+round(delay*1.72*RATE)]):
            b=max(k,0);e=min(k+len(pair),self.num)
            if b<e:self.x[b:e]+=pair[b-k:e-k,::(-1 if j==1 else 1)]*[1.,room,room*.68][j]
    def layer(self):
        for i in range(4):
            self.place('Ice rises','glass_00'+str([2,5,6,3][i]),-7.86+i*.29+.13,-18.3,-.6+.4*i,.68+i*.124,room=.286)
            self.place('Ice breaks the surface','scratch_003',-7.86+i*.29+.047,-26.,-.6+.38*i,.55+i*.068)
        self.place('Ice chord','glass_004',-3.,-17.5,0.,.56,delay=.053,room=.28)
        self.place('Ice body','bong_001',-3.,-18.,0.,.31)
        self.place('Lens clears ice','glass_004',-1.6,-25.,.07,.71)
        for i,p in enumerate([0.,.20,.46,.74]):
            self.place('Float breaks through','drop_00'+str([2,3,1,3][i]),p+.058,-17.,-.6+.4*i,.574+.113*i)
            self.place('Rebound','drop_004',p+1.219,-26.,-.5+.30*i,.86+.18*i)
        self.place('Four letters land','pluck_001',3.,-20.,-.11,.47)
        self.place('Buoyant release','drop_003',3.24,-20.,.19,.76)
        self.place('Last bounce','drop_002',5.,-20.,.24,.836)
    def spring(self):
        for i,items in enumerate([(5.46,7.24),(4.46,6.20),(4.77,6.46),(5.,6.98)]):
            for j,on in enumerate(items):
                self.place('Letter lands',('drop_001','drop_003','drop_001','drop_002')[i],on,-21.,
                    [-.52,-.23,.16,.53][i],.867+.087*i-.046*j,delay=.041,room=.124)
                self.place('Water patter','scratch_003',on+.065,-31.,.16*(i-1),.69+.043*i,delay=.022)
        self.place('Cracking','scratch_004',-2.95,-28.,-.32,.38)
        self.place('Cracking','scratch_003',-2.78,-29.,.22,.64)
        self.place('Air in the ice','glass_002',-1.60,-25.,-.40,.66)
        self.place('Air in the ice','glass_006',-1.39,-26.,.36,1.14)
    def bed(self):
        a=read(A/'Cold Funk.mp3',CHANGE+self.first*BEAT,self.num)
        t=self.t
        u=dial(t,-2.77,-.80,.056)
        distant=band(a,136.,1800.)
        gain=db(-2.-u*4.68)
        self.x+=(a*(1.-u[:,None]*.78)+distant*(u[:,None]*.74))*gain[:,None]
        surf=shore(25.,self.num)
        waves=band(surf,394.,9800.)
        waves/=max(np.sqrt(np.mean(waves**2)),1.e-6)
        wash=dial(t,-8.8,-7.42,-4.75)+1.08*dial(t,-2.63,-1.49,.18)+.78*dial(t,.12,1.9,3.8)+.33*dial(t,2.4,4.2,6.)
        self.x+=((waves[::-1] if t.max()<0. else np.where(t[:,None]<0.,waves[::-1],waves))*
                 (db(-29.5)*(.12+wash))[:,None])
    def finish(self,out):
        dry=self.x
        n=self.num
        ramp=np.minimum(window(np.arange(n),0,420),window(np.arange(n),n-1,n-9700))
        dry*=ramp[:,None]
        peak=np.max(np.abs(dry),axis=1)
        look=ndimage.maximum_filter1d(peak,2339)
        gain=np.minimum(1.,db(-1.78)/(look+1e-8))
        gain=ndimage.uniform_filter1d(gain,1273)
        y=dry*gain[:,None]
        print('mix',out,'peak',round(20.*log10(np.max(abs(y))),3),'rms',round(20.*log10(np.sqrt(np.mean(y**2))),3),flush=True)
        sf.write(out,y,RATE,subtype='PCM_24')
        out.with_suffix('.json').write_text(json.dumps(self.ledger,indent=2),encoding='utf8')
def excerpt(first=-8.,frames=514,out=C/'turn.wav',motion='pass_through'):
    score=Score(frames,first)
    score.bed();score.layer()
    if motion in ('storm','glazed'):score.spring()
    if motion=='glazed':
        from rhythm import SPRITZ
        for j,(beat,x,y,radius,speed) in enumerate(SPRITZ):
            score.place('Lens spray','drop_001',beat,-23.+3.*log(radius/.03),x*.68,1.28+.09*(j%3),room=.14)
            score.place('Lens spray tail','glass_002',beat+.017,-34.+2.*log(radius/.03),x*.57,1.23+.14*(j%2))
    score.x*=db(3.2)
    score.finish(out)
if __name__=='__main__':excerpt()

