"""Audio for the rain, porcelain and light. The source sync points are in seconds."""
from pathlib import Path
import math,sys,subprocess as sp, functools,json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
from scipy import signal,ndimage
import soundfile as sf
import pyloudnorm as pyln
FPS=60
FS=48000
T=FS//FPS
def db(x):return np.power(10.,np.asarray(x)*.05)
def level(x):return 20*np.log10(np.maximum(1.e-10,x))
def samples(s):return round(s*FS)
def load(p):
    try:
        x,hz=sf.read(p,dtype='float32',always_2d=True)
        if x.shape[1]==1:x=np.repeat(x,2,axis=1)
        if hz!=FS:x=signal.resample_poly(x,FS,hz,axis=0)
        return x
    except sf.LibsndfileError:
        raw=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(p),'-map','0:a:0','-ar',str(FS),'-ac','2','-f','f32le','-'])
        return np.frombuffer(raw,'<f4').reshape(-1,2)
@functools.lru_cache(maxsize=12)
def asset(name):return load(D/'audio'/name)
def gain(x,target):
    n=min(len(x),samples(.047))
    power=ndimage.uniform_filter1d(np.mean(x*x,axis=-1),n,mode='constant')
    return target-float(level(np.sqrt(power.max())))
def shape(x,hz,kind):
    if hz<=0:return x
    f=signal.butter(2,hz,btype=kind,fs=FS,output='sos').astype('f4')
    return signal.sosfilt(f,x,axis=0)
def fade(x,fi=.002,fo=.022):
    for t,q in [(fi,x),(fo,x[::-1])]:
        n=min(samples(t),len(x))
        if n:q[:n]*=np.sin(np.linspace(0,np.pi/2,n,dtype='f4'))[:,None]**2
    return x
def add(bus,piece,start,g=1.):
    left,right=max(start,0),min(start+len(piece),len(bus))
    if right>left:bus[left:right]+=piece[left-start:right-start]*g
def bed_piece(begin,duration):
    raw=sp.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(begin),'-t',str(duration),'-i',str(D/'audio/neon.mp3'),
            '-vn','-ar',str(FS),'-ac','2','-c:a','pcm_f32le','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2).copy()
class Score:
    def __init__(self,length=6.):
        self.n=samples(length)
        self.effects=np.zeros((self.n,2),dtype='f4')
        self.room=np.zeros_like(self.effects)
        self.music=np.zeros_like(self.effects)
        self.cues=[]
        self.arrangement=[]
    def music_at(self,from_s,offset,duration,level_map,fi=.006,fo=.24):
        self.arrangement.append(dict(file='neon.mp3',start=offset,duration=duration,
            source=from_s,fade_in=fi,fade_out=fo,gain=level_map))
        x=bed_piece(from_s,duration)
        t=np.arange(len(x),dtype='f4')/FS
        a,b=zip(*level_map)
        x*=db(np.interp(t,a,b).astype('f4'))[:,None]
        add(self.music,fade(x,fi,fo),samples(offset))
    def take(self,name,sec,action,target,hit=.001,start=0,end=None,rate=1.,pan=0,hp=60,lp=0,fi=.0002,fo=.017,reverse=False,room=-18.):
        file=name+'.ogg'
        x=asset(file)
        end=min(end if end is not None else len(x)/FS,len(x)/FS)
        assert start<=hit<=end,(file,sec,start,hit,end)
        y=x[samples(start):samples(end)].copy()
        if reverse:y=y[::-1].copy()
        if rate!=1.:y=signal.resample_poly(y,100,round(rate*100),axis=0)
        y=shape(shape(y,hp,'highpass'),lp,'lowpass')
        fade(y,fi,fo)
        y*=np.sqrt(np.asarray([1.-pan,1.+pan],dtype='f4'))
        adjust=gain(y,target)
        y*=float(db(adjust))
        frame=round(sec*FPS)
        offset=samples((end-hit if reverse else hit-start)/rate)
        index=frame*T-offset
        add(self.effects,y,index)
        if room>-60.:
            add(self.room,y[:,::-1],index,float(db(room)))
        self.cues.append(dict(action=action,frame=frame,seconds=round(frame/FPS,6),file=file,
              source_trim_s=[start,round(end,6)],source_sync_s=hit,rate=rate,pan=pan,highpass_hz=hp,lowpass_hz=lp,reverse=reverse,
              attack_s=fi,release_s=fo,target_rms_db=target,gain_db=round(adjust,4),room_db=room))
    def night(self):
        hit=self.take
        hit('rain',.32,'Under the lip of the lamp',-34.6,2.14,1.82,7.63,1.03,-.31,244,2400,.18,.84,room=-61.)
        hit('rain',1.87,'Night rain comes into focus',-31.5,5.48,4.96,9.98,.86,.27,1680,13300,.57,.44,room=-61.)
        hit('impactGlass_medium_003',.01,'First bead of light',-29.1,.005,rate=.54,pan=.19,hp=270,lp=4100,room=-14.)
        hit('water8',.22,'Tension along the edge',-28.6,12.79,12.65,13.04,.56,.14,176,4100,.126,.11,reverse=True)
        hit('water1',.5,'The drop pulls free',-20.9,.322,.283,.58,.77,-.03,81,13200,.013,.105,room=-11.4)
        hit('water8',1.026,'The world turns',-24.8,7.27,7.04,7.63,.65,-.07,42,2550,.21,.23,reverse=True)
        hit('water6',1.067,'An image forms',-24.7,.161,.071,.8,.67,-.03,58,7600,.056,.29,room=-16.)
        hit('cloth3',1.398,'Into the city',-26.1,.164,.015,.39,.61,.09,61,3400,.14,.12,reverse=True)
        hit('impactGlass_light_003',1.498,'Tokyo · crossbar',-29.1,.003,rate=.79,pan=-.48,hp=412,lp=8200,room=-19.)
        hit('engineCircular_001',1.764,'The line runs hot',-31.4,.527,.273,1.322,1.11,-.15,190,3600,.16,.29)
        hit('water8',1.792,'Tokyo · downstroke',-28.4,8.52,8.21,8.85,1.36,-.37,780,11700,.15,.13)
        hit('impactGlass_light_002',2.098,'Tokyo · return',-29.9,.001,rate=1.09,pan=.05,hp=321,lp=8300)
        hit('water6',2.398,'Tokyo · last loop reflected',-26.9,.182,.098,.53,1.22,.49,311,8000,.048,.12)
        hit('impactGlass_medium_001',2.478,'Tokyo · the terminal',-30.3,.005,rate=.88,pan=.48,hp=410,lp=6800)
        hit('water1',2.945,'Drop in the puddle',-29.2,1.692,1.538,2.144,.99,-.35,658,12500,.15,.107)
    def lamps(self):
        hit=self.take
        hit('water8',3.467,'A light appears in the counter',-27.,15.17,14.93,15.46,.57,.53,166,5200,.22,.33,True)
        hit('cloth2',3.612,'Through the o',-24.8,.114,.019,.36,.55,.27,61,4200,.082,.14,True,room=-19.)
        hit('clothBelt2',3.738,'Paper and wire quite close',-32.8,.111,.072,.46,.88,.13,877,13860,.016,.27)
        hit('impactPlate_light_003',3.793,'Lamp hook takes the load',-33.,.003,rate=.73,pan=-.08,hp=639,lp=5100)
        hit('rain',4.25,'Along the eaves',-34.4,1.59,1.13,5.23,.9,-.08,151,7620,.37,.69,room=-61.)
        hit('cloth4',4.181,'First paper shade turns',-26.9,.091,.022,.337,.72,-.16,235,7110,.029,.21)
        hit('impactWood_light_003',4.439,'I came · the ring stops',-28.2,.001,rate=.67,pan=-.19,hp=189,lp=8600)
        hit('cloth3',5.091,'Wind through the hangers',-26.7,.169,.034,.459,.76,.38,165,6340,.068,.14)
        hit('clothBelt2',5.239,'The second paper shade catches',-33.8,.107,.079,.335,1.07,.59,1586,13100,.018,.11)
        hit('impactWood_light_004',5.333,'for the · second ring stops',-28.3,.001,rate=.84,pan=.42,hp=214,lp=8400)
        hit('rain',5.824,'Rain seen from the lower tier',-35.,6.19,5.868,9.757,1.26,.48,1975,10200,.31,.53,room=-61.)
        hit('spaceEngineLow_003',6.067,'Cables begin to sing',-31.4,1.76,1.2,3.54,.871,.03,39,730,.58,.96,room=-32.)
        hit('water8',6.729,'Altitude',-26.5,10.97,10.61,11.63,.689,-.11,82,4330,.529,.381,True)
        hit('cloth1',6.838,'A hundred shades',-27.2,.131,.053,.541,.84,-.36,88,4140,.076,.25,True)
        hit('impactPlate_heavy_004',6.902,'Main contactor',-26.1,.001,rate=.49,pan=.04,hp=83,lp=2300,room=-13.6)
        for i,k in enumerate([7.119,7.166,7.244,7.35,7.437,7.526,7.635]):
            hit('glitch_003' if i%2 else 'glitch_002',k,'Letters take current '+str(i+1),-33.+.46*i,.001,
                rate=.67+.09*i,pan=-.67+.224*i,hp=341,lp=12800,room=-16.)
            if i%2==0:
                hit('impactGlass_light_002',k,'Singing wire '+str(1+i//2),-31.+.35*i,.002,
                    rate=.741*2**([0.,4.,7.,12.][i//2]/12),pan=-.55+.193*i,hp=464,lp=7900,room=-12.)
        hit('impactBell_heavy_002',7.668,'The period comes on',-24.65,.001,rate=.544,pan=.57,hp=133,lp=4624,room=-10.7)
        hit('switch_006',7.668,'Period · brass switch',-26.7,.003,0.,.179,.84,.42,271,13910,.0002,.098,room=-17.5)
        hit('rain',8.329,'Preparing to duck under the awning',-35.3,8.36,8.07,9.792,.728,-.56,670,14700,.35,.74,room=-61.)
    def sign(self,t=0.,var=0):
        def hit(name,k,*args,**kw):self.take(name,t+k,*args,**kw)
        # Eaves high above. Rain on the street below and a transformer underneath.
        hit('rain',.28,'Rain sweeps across the roof',-34.4,1.39,1.08,7.44,1.,-.12,142,7900,.25,.68,room=-61.)
        hit('rain',3.65,'Drops behind the English sign',-37.1,7.41,4.83,9.95,.89,.41,243,4900,.54,.27,room=-61.)
        hit('spaceEngineLow_001',1.22,'Transformer under the sign',-29.,1.44,.32,4.3,.81,.11,49,538,.13,.69,room=-31)
        hit('water8',.36,'Through the rain',-29.1,7.33,6.99,7.77,.71,-.36,95,3600,.17,.41,room=-26.)
        hit('impactPlate_light_001',.76,'Rail hums',-31.3,.001,rate=.54,pan=.15,hp=139,lp=4320)
        # The disappearing strokes pull the high end away.
        hit('engineCircular_001',1.37,'Power runs down the top stroke',-28.6,.48,.26,.88,.68,-.52,174,4380,.11,.41)
        for k,r in enumerate([.69,.85,.77]):
            hit('glitch_003',1.26+k*.195,'Lamp contact '+str(k+1),-26.-k*.48,.001,rate=r,pan=-.55+.33*k,hp=344,lp=11100)
        hit('impactMetal_medium_001',1.55,'Glass lifts from the rail',-25.3,.003,rate=.54,pan=-.48,hp=183,lp=5700,room=-13)
        hit('water8',2.24,'Glass in flight',-24.8,13.43,13.31,13.91,.54,.03,67,4600,.31,.16,True)
        hit('impactGlass_heavy_001',2.39,'Tension at the first return',-29.8,.005,rate=.44,pan=-.11,hp=65,lp=2200,reverse=True,room=-12.)
        if var!=1:
            hit('water1',2.36,'First copper tip touches the puddle',-21.7,.32,.238,.91,.91,-.17,83,11200,.019,.19,room=-13.)
            hit('water6',2.405,'Rain kicks upward',-23.7,.165,.075,.75,1.29,-.13,77,6300,.007,.16)
            hit('water1',2.62,'Droplets land in the wake',-28.4,1.73,1.55,2.38,1.45,.14,630,13800,.11,.23)
        hit('engineCircular_001',2.94,'Current finds a way back',-31.4,.51,.28,1.44,1.18,.29,219,4300,.14,.51)
        for k,(time,r) in enumerate([(3.025,.63),(3.235,.79),(3.43,.93),(3.66,1.26)]):
            hit('impactGlass_light_002',time,'Return contact '+str(k+1),-30.+k*.74,.001,rate=r,pan=-.41+.28*k,hp=420,lp=8370,room=-14.)
        hit('impactBell_heavy_001',3.775,'Ramen lands',-26.8,.002,0,.49,.42,.02,79,1800,.0001,.34,room=-12.)
        hit('impactMetal_medium_001',3.81,'Top bracket settles',-27.,.002,rate=.98,pan=.48,hp=135,lp=8310)
        hit('rain',4.31,'Rain over the rail',-31.6,6.74,5.92,8.52,1.18,-.21,1325,13600,.44,.53)
        hit('water6',5.81 if var==0 else 5.37,'Diving into the last stroke',-26.3,.17,.085,.818,.74,.53,87,6910,.36,.15,True)
        if var>=2:
            hit('cloth3',2.24,'Down to the waterline',-27.,.169,.016,.401,.68,-.06,54,4800,.019,.09)
            hit('water1',2.7,'Ripples brush the bracket',-31.4,1.64,1.48,1.97,1.04,.28,310,9100,.05,.11)
            hit('cloth2',2.83,'Back to the rising letters',-27.4,.114,.02,.375,1.07,-.04,59,5400,.012,.08,True)
            hit('impactPlate_light_001',5.41,'Hot ceramic comes into focus',-35.,.002,rate=1.36,pan=-.08,hp=530,lp=8300)
            hit('water8',5.49,'Steam hisses',-32.,16.8,16.58,20.2,1.04,.03,2840,12000,.27,.68)
            hit('cloth2',5.98,'The whole noodle',-27.2,.114,.01,.36,.81,-.15,61,4600,.023,.24)
            hit('impactWood_light_001',6.15,'Bamboo touches bamboo',-25.4,.001,rate=1.15,pan=-.43,hp=314,lp=7400)
            hit('water6',6.78,'The first ripple in the bowl',-29.4,.3,.22,.59,.78,-.01,134,8100,.035,.15)
            hit('water6',7.46,'A second ripple',-30.8,.26,.154,.66,1.33,-.1,164,9600,.014,.15)
            hit('impactWood_medium_002',7.68,'The chopsticks stop',-26.2,.002,rate=1.25,pan=-.24,hp=110,lp=7800)
    def finish(self):
        # Three early wall returns. Longer tail diffused in the opposite channel.
        r=shape(self.room,6400,'lowpass')
        for d,g in [(.031,.79),(.067,.58),(.118,.32),(.162,.16)]:
            add(self.effects,r,samples(d),g)
        y=self.effects+self.music
        fade(y,.018,.21)
        meter=pyln.Meter(FS)
        initial=meter.integrated_loudness(y)
        y*=float(db(-14.18-initial))
        peak=ndimage.maximum_filter1d(np.max(np.abs(y),axis=1),samples(.013),mode='nearest')
        draw=np.maximum(0.,level(peak)+1.85)
        h=ndimage.uniform_filter1d(draw,samples(.004),mode='nearest')
        decay=signal.lfilter(np.array([.00031],dtype='f4'),np.array([1.,-.99969],dtype='f4'),h)
        y*=db(-np.maximum(h,decay))[:,None]
        print('LUFS',round(float(meter.integrated_loudness(y)),2),'reduction',round(float(np.max(h)),3),len(self.cues),'contacts',flush=True)
        self.cues.sort(key=lambda c:c['frame'])
        return y

def proof(name,var=0):
    length=6. if var<2 else 8.75
    s=Score(length)
    span=[(0,-5.7),(.86,-4.1),(1.21,-4.8),(1.7,-5.62),(2.21,-6.),(2.36,-10.7),
          (2.66,-7.2),(3.34,-5.4),(3.81,-7.1),(4.05,-4.3)]
    span.extend([(5.4,-3.9),(5.96,-6.)] if var<2 else
                [(4.68,-3.8),(5.15,-4.7),(5.4,-8.6),(5.83,-7.),(6.11,-4.7),
                 (6.86,-3.76),(7.5,-4.3),(8.33,-3.9),(length,-6.)])
    s.music_at(176.486,0.,length,span)
    s.sign(var=var)
    y=s.finish()
    sf.write(D/'out'/f'{name}.wav',y,FS,subtype='PCM_24')
    (D/'prev'/f'{name}-cues.json').write_text(json.dumps(s.cues,indent=2),'utf8')
    sp.run(['ffmpeg','-v','error','-y','-threads','1','-i',str(D/'cache'/f'{name}.mp4'),
            '-i',str(D/'out'/f'{name}.wav'),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',
            '-ar','48000','-threads','2',str(D/'prev'/f'{name}.mp4')],check=True)
if __name__=='__main__':proof(*sys.argv[1:2],var=int(sys.argv[2]) if len(sys.argv)>2 else 0)

