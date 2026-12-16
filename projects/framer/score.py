"""Scott Buckley score edit, synchronized field recordings and foley."""
from pathlib import Path
import sys,json,subprocess as sp
from argparse import ArgumentParser
import re
from timing import *
here=Path(__file__).resolve().parent
root=here if here.name!='sealed' else here.parents[2]
sys.path.insert(0,str(root.parent))
import guard
guard.gentle()
import numpy as np
from scipy import signal,ndimage
from functools import lru_cache
import soundfile as sf
D=root/'private'
S=root/'scratch'
RATE=48000
FIRST=145.23
PREVIEW=ISSUE
END_OFFSET=73.2
JOIN_AT=39.867
JOIN_FOR=.246
LAST_SNARE=259.300-FIRST-END_OFFSET
def at(seconds):return round(float(seconds)*RATE)
def db(value):return 10.**(np.asarray(value)/20)
def rms(y):return float(np.sqrt(max(np.mean(np.square(y)),1e-10)))
def sined(x):return np.sin(np.clip(x,0.,1.)*np.pi/2.)**2
def envelope(n,fade_in,fade_out):
    t=np.arange(n,dtype='f')/RATE
    return (sined(t/max(fade_in,.00002))*sined(t[::-1]/max(fade_out,.00002)))[:,None]
def decode(path,begin=0.,time=None):
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','1','-ss',str(begin)]
    if time:cmd.extend(['-t',str(time)])
    cmd.extend(['-i',str(path),'-vn','-sn','-filter_threads','1','-ar',str(RATE),'-ac','2','-c:a','pcm_f32le','-threads','1','-f','f32le','pipe:1'])
    return np.frombuffer(sp.check_output(cmd),np.float32).reshape((-1,2))
@lru_cache(28)
def load(k):
    if k.startswith('ui/'):return decode(root.parent/'assets'/'kenney-interface'/(k[3:]+'.ogg'))
    return decode(D/(k+'.mp3'))
def sample(recording,trim,attack,speed,rms_db,pan,passband,taper,reverse):
    i,j=map(at,trim)
    original=load(recording)[i:j]
    excerpt=original[::-1].copy() if reverse else original.copy()
    p=at(attack)-i if not reverse else j-at(attack)-1
    if not (0<=p<len(excerpt)):raise ValueError((recording,trim,attack))
    if speed!=1.:
        from fractions import Fraction
        ratio=Fraction(1./speed).limit_denominator(240)
        excerpt=signal.resample_poly(excerpt,ratio.numerator,ratio.denominator,axis=0)
        p=round(p*float(ratio))
    filt=signal.butter(2,passband,'bandpass',fs=RATE,output='sos')
    x=signal.sosfilt(filt,excerpt,axis=0).astype('f')
    x*=db(rms_db)/rms(x)
    x*=np.sqrt(np.array([[1.-pan,1.+pan]],'f'))
    x*=envelope(len(x),*taper)
    return x,p
class Mix:
    def __init__(self,length,start):
        self.length=length;self.start=start
        self.n=at(length)
        self.times=np.arange(self.n,dtype='f')/RATE+start
        self.fx=np.zeros((self.n,2),np.float32)
        self.cues=[]
    def place(self,t,action,key,before,after,attack,rms_db=-28,speed=1.,pan=0.,passband=(48.,17500.),taper=(.018,.085),reverse=False):
        guard.budget(root)
        row=dict(recording=key,trim=[before,after],attack=attack,speed=speed,rms_db=rms_db,pan=pan,passband=passband,taper=taper,reverse=reverse)
        x,p=sample(**row)
        delay=at(t-self.start)
        i=delay-p
        a=max(0,i);b=min(self.n,i+len(x))
        if a>=b:return
        self.fx[a:b]+=x[a-i:b-i]
        meta=dict(frame=round((t-self.start)*FPS),action=action,attack_sample=delay,start_sample=i,**row)
        self.cues.append(meta)
    def studio(self):
        hit=self.place
        # The copper ring travels progressively further from the lens.
        for j,(t,name,pan,speed,spl) in enumerate([
            (TAP[0],'I',-.11,.754,-23.7),(TAP[1],'came',.25,1.04,-26.4),(TAP[2],'here',.1,.889,-24.4)]):
            hit(t,name+' on the bed','stamp',.014,.266,.0565,spl,speed,pan,passband=(29,11400),taper=(.005,.047))
            hit(t+.004,name+' paper weight','paper',.937,1.21,1.031,spl-2.67,[.501,.592,.466][j],.65*pan,passband=(33,631),taper=(.031,.15))
            hit(t+.002,name+' metal resonance','metal',.655,1.253,.684,spl-12.6,speed*.87,pan*.73,passband=(128,9300),taper=(.011,.324))
        hit(.146,'Leading edge','paper',26.644,27.031,26.915,-33,.845,-.21,reverse=True)
        hit(.48,'First slug lifts','stamp',.365,.627,.493,-33,.705,-.48)
        hit(.853,'Second form descends','paper',24.26,24.669,24.548,-34,.914,.38)
        hit(1.48,'Plate releases','paper',39.822,40.324,39.967,-32,.975,.36)
        hit(2.511,'Bed becomes canvas','paper',23.229,23.812,23.449,-34,1.11,-.16,reverse=True)
        letters=''.join(v for _,v in TYPE_KEYS)
        for i,(t,pitch,spl) in enumerate(zip(
            [k for k,_ in TYPE_KEYS],
            [1.01,1.16,.89,1.04,1.13,1.22,1.08,1.16,.90],
            [-30,-32,-32,-31.3,-32,-33,-32,-32.7,-30.6])):
            space=i in (2,8)
            hit(t,'Type '+(letters[i] if not i==2 else 'space'),'space' if space else 'key',.046 if space else .002,
                .294 if space else .20,.0834 if space else .0132,spl,pitch,(i-4.)*.073,taper=(.0028,.034))
        click=dict(passband=(98,14300),taper=(.00023,.022))
        hit(SELECT,'Select the text','ui/click_001',0.,.093,.0011,-27,.915,.28,**click)
        hit(4.601,'Zoom back','paper',44.411,44.972,44.652,-34,1.68,-.12)
        hit(5.451,'Cross to inspector','paper',20.91,21.69,21.037,-36.5,.922,.47,reverse=True)
        hit(OPEN,'Font menu','ui/switch_002',0.,.263,.00137,-31,1.3,.46,**click)
        hit(SWAP,'Choose Instrument Serif','ui/select_001',0.,.04,.0018,-23.5,.81,.04,taper=(.00024,.008))
        hit(7.355,'Lift the blue row','paper',25.732,26.042,25.788,-32.8,.798,-.04)
        hit(7.741,'Galley turns','paper',18.10,19.886,18.835,-32,1.654,.13,taper=(.14,.58))
        hit(8.049,'Moving weight','grind',5.51,6.795,6.115,-34,1.725,-.08,passband=(49,970),taper=(.118,.21))
        for j,t in enumerate((7.582,7.815,7.956,8.084,8.246)):
            hit(t,'Galley tooth '+str(j+1),'ui/tick_001',0.,.043,.0008,-30.5-.8*j,1.08-.072*j,.30-.15*j,taper=(.00014,.014))
        hit(8.489,'Set the proof','stamp',.013,.29,.0564,-26.5,.91,-.045,passband=(52,8100))
        hit(8.87,'Snap to selection','ui/click_001',0.,.093,.0011,-33,1.17,.23,**click)
        hit(9.537,'Lift out of article','paper',11.573,12.188,11.744,-35.7,1.31,.10)
        hit(11.029,'Up to toolbar','paper',38.68,39.346,39.134,-35,.92,.35,taper=(.1,.15))
        hit(PRESENT,'Publish','ui/switch_002',0.,.274,.00139,-29.,1.15,.42,**click)
        hit(12.116,'Panel opens','key',.123,.206,.156,-33,.774,.27)
        hit(13.71,'Find Update','paper',3.573,4.223,3.959,-36,.98,.17,reverse=True)
        hit(COMMIT,'Update','stamp',.011,.245,.056,-26.4,.899,.15)
        hit(COMMIT+.003,'Update contact','ui/click_001',0.,.093,.0011,-27.,.691,.24,**click)
        hit(14.734,'Crease climbs','paper',26.641,27.331,26.914,-32,1.04,.23,taper=(.089,.154))
        hit(15.137,'Fold catches the address','paper',20.326,20.795,20.544,-35,1.32,-.27)
        hit(APPLIED-.006,'Changes applied','ui/tick_001',0.,.042,.0007,-30,1.14,-.098,taper=(.00024,.011))
        hit(GO,'Open site','ui/select_001',0.,.04,.0018,-25.5,.668,.25,taper=(.00023,.01))
        hit(15.717,'Lace opens','paper',24.86,25.512,25.05,-31.7,1.033,.14)
        hit(16.165,'Pleats unfold','paper',18.733,20.445,19.99,-29.,1.807,-.21,taper=(.053,.118))
        hit(16.338,'Leaves hit tension','paper',6.049,6.626,6.236,-29.,.816,-.073)
    def valley(self):
        def hit(t,*args,**kwargs):self.place(t+PREVIEW,*args,**kwargs)
        hit(.36,'Paper settles','paper',26.78,27.28,26.915,-33,.97,-.15)
        hit(.69,'Edge pull','sand',.26,1.435,1.09,-36,1.23,.42,taper=(.26,.096))
        hit(1.256,'Spine catches','paper',42.74,43.81,43.525,-33,1.22,-.18)
        hit(2.40,'Pages release','paper',14.064,16.33,15.2,-26,1.94,.04,taper=(.056,.115))
        hit(2.414,'Hardback contact','paper',.88,1.55,1.03,-26,.663,.04,passband=(39,6400))
        hit(2.655,'Falling grit','sand',.065,3.54,1.47,-33,1.44,-.58,taper=(.17,.77))
        hit(2.71,'Rock splits','grind',.018,2.38,.355,-29,1.18,.27,passband=(41,8100),taper=(.17,.92))
        hit(3.43,'Canyon air','wind',.053,6.17,1.05,-32,1.21,.07,passband=(86,11000),taper=(.94,.69))
        hit(4.79,'Abrasion on the turn','sand',1.737,3.79,2.545,-36,1.05,-.56,taper=(.48,.65))
        hit(5.545,'Under the arch','grind',1.998,3.58,2.64,-30,1.1,-.04,passband=(32,1180),taper=(.21,.31),reverse=True)
        hit(5.80,'Type meets the page','paper',28.43,29.24,29.0,-32,1.55,-.36)
        hit(6.11,'Dot locks','paper',41.83,42.355,42.135,-34,1.13,.37)
        hit(6.685,'Image turns to ink','paper',3.055,3.721,3.46,-34,1.46,-.32)
        hit(7.315,'Page turn','paper',44.07,45.149,44.865,-31,1.69,.13)
    def gather(self):
        hit=self.place
        hit(25.211,'Lower rule rolls away','paper',19.324,20.334,19.640,-31.,1.54,.18,taper=(.134,.275))
        hit(25.739,'Fore-edge rises','paper',13.964,15.683,14.928,-28.,1.483,-.25,taper=(.18,.19))
        hit(26.091,'Signatures spring','grind',5.51,7.656,6.118,-32.,2.15,.28,passband=(74,2410),taper=(.128,.391))
        hit(26.487,'Gilt catches','paper',24.84,25.523,25.049,-29.,1.011,.23)
        hit(26.988,'Paint spreads','paper',26.733,27.357,26.912,-33.5,.861,-.29)
        hit(27.655,'Stack settles','paper',38.862,39.513,39.129,-31.,.74,-.08,passband=(32,2846))
        hit(28.514,'Edges flare again','paper',23.19,24.793,23.446,-27.,1.973,.26)
        hit(28.784,'Lifting the cover','grind',5.625,7.835,6.318,-31.6,1.226,-.185,passband=(29,3157),taper=(.25,.693))
        hit(29.019,'Terraces crest','sand',.381,2.875,1.473,-33.7,1.38,-.27,taper=(.316,.438))
        hit(29.663,'Top edges land','paper',26.788,27.381,26.913,-31.,1.16,.11)
        hit(30.028,'Tributary','stream',.247,3.8,.743,-32.6,1.146,-.56,taper=(.492,.85))
        hit(31.387,'First wave over the type','stream',4.643,7.486,5.776,-29.3,1.23,.326,taper=(.87,.67))
        hit(31.755,'Foam under the lens','splash',.128,1.736,.58,-31,.983,-.164,taper=(.289,.48))
        hit(31.975,'Stroke catches the sun','metal',.661,1.336,.695,-35.4,.903,.08,taper=(.031,.15),reverse=True)
        hit(32.458,'First water contact','splash',0.,.782,.001,-26.8,1.24,-.31,taper=(.0003,.25))
        hit(STAMP_KEYS[0],'I returns','stamp',.023,.319,.0561,-24.8,.727,-.12,passband=(30,4710),taper=(.009,.12))
        hit(32.483,'Ring above water','metal',.658,1.28,.685,-34.9,.749,-.27,passband=(174,6810),taper=(.018,.238))
        hit(33.093,'Water breaks around did','splash',.672,1.875,.789,-27.1,1.32,.137,taper=(.046,.347))
        hit(STAMP_KEYS[1]+.001,'Second impression','stamp',.022,.302,.056,-25.1,.859,.1,passband=(42,5310))
        hit(33.613,'Final full stop','splash',1.117,1.74,1.192,-29.4,1.77,.429,taper=(.014,.141))
        hit(STAMP_KEYS[2],'Full stop rings','stamp',.046,.174,.056,-25.2,1.232,.38,taper=(.003,.044))
        hit(33.881,'Paper absorbs water','stream',6.429,7.757,6.886,-33.5,1.327,.054,taper=(.23,.427))
        hit(34.254,'Ink dries','paper',26.644,27.031,26.915,-34.4,1.025,-.143,reverse=True)
        hit(34.894,'Out from the period','paper',26.644,27.28,26.915,-33,.847,.29,reverse=True)
        hit(35.516,'Complete sentence','paper',24.34,24.793,24.55,-32,1.114,-.143)
        hit(36.816,'Browser bar','paper',44.088,45.149,44.865,-35,1.504,-.286)
        hit(37.306,'Narrow the window','ui/tick_001',0.,.04,.0007,-30.4,.777,.418,taper=(.00023,.009))
        hit(37.693,'Reading column moves','paper',3.755,4.313,3.959,-32,1.012,.415)
        hit(38.036,'Picture drops in','paper',19.403,20.143,19.99,-34.,1.628,-.37)
        hit(38.411,'Portrait settles','stamp',.037,.238,.056,-29,.783,.0,taper=(.007,.064))
        hit(39.521,'Film lifts','paper',26.667,27.534,26.915,-32.7,.74,-.45)
        hit(39.71,'Copper backing turns','metal',.661,1.632,.693,-39.,.62,-.146,passband=(142,5721),taper=(.021,.56))
        hit(40.057,'Rolling the proof','paper',38.941,40.272,39.967,-30.7,1.284,.247,taper=(.124,.13),reverse=True)
        hit(40.594,'Last corner lets go','paper',.853,1.583,1.033,-30.,.893,.381,passband=(52,8400),taper=(.026,.146))
    def mix(self):
        source=D/'resonance.mp3'
        y=decode(source,FIRST+self.start,self.length+.015)[:self.n]
        if len(y)!=self.n:raise ValueError(len(y))
        # One musical edit. The original recording ends with two drum hits
        # and a snare that rings away into the room. Keep that real decay.
        if self.start+self.length>JOIN_AT:
            gate=sined((self.times-JOIN_AT)/JOIN_FOR)
            first=max(0,at(JOIN_AT-self.start)-at(.118))
            cut=decode(source,FIRST+END_OFFSET+self.start+first/RATE,(self.n-first)/RATE+.016)[:self.n-first]
            fade=gate[first:,None]
            y=y.copy()
            y[first:]=y[first:]*(1.-fade)+cut*fade
        t=self.times-PREVIEW
        control=np.interp(t,[0.,1.2,1.87,2.33,2.41,2.98,3.8,4.7,5.47,5.78,6.0,7.28,7.67,8.4],
                       [1.,1.,.6,-2.9,-2.2,-2.7,-2.6,-2.,-5.,-4.,-2.7,-3.3,-1.7,-1.2])
        lead=np.interp(self.times,
            [0.,.129,.345,.821,1.22,1.60,2.27,2.75,3.56,3.87,4.54,5.93,6.52,7.19,7.59,8.24,8.77,9.30,10.03,11.14,12.04,12.75,13.23,13.82,14.427,14.63,15.148,15.58,16.14,16.8],
            [-1.,-2.,-.8,1.1,-.45,1.55,2.46,.25,.16,2.07,2.23,2.17,2.38,1.19,.67,.7,.96,2.46,2.51,2.13,1.04,1.03,1.95,2.14,-.67,-.31,1.7,.64,.22,1.])
        control=np.where(t<0.,lead,control)
        control=np.where(self.times<25.2,control,np.interp(self.times,[25.2,26.132,26.8,27.5,28.59,29.24,30.18,30.89,31.67,32.01],[-1.2,-2.14,-2.23,-1.47,-2.67,-2.12,-1.7,-1.91,-3.04,-1.86]))
        control=np.where(self.times<32.,control,np.interp(self.times,
                    [32.,32.407,32.552,32.93,33.103,33.48,33.675,34.09,34.9],
                    [-1.86,-3.24,-3.21,-2.61,-2.99,-2.74,-3.13,-2.41,-2.]))
        control=np.where(self.times<34.9,control,np.interp(self.times,
            [34.9,35.81,37.147,37.69,38.4,39.44,40.11,40.731,41.53,42.083,42.37,42.79,43.2],
            [-2.,-1.6,-1.34,-2.14,-1.96,-2.15,-2.5,-1.48,-1.2,-1.15,-1.2,-1.21,-1.3]))
        y=(y*db(control)[:,None]+self.fx)*db(-.526)
        y*=envelope(len(y),.03,.185)
        peak=ndimage.maximum_filter1d(np.max(np.abs(y),axis=1),size=at(.017),mode='nearest')
        amp=np.minimum(1.,.751/(peak+1.e-6))
        smooth=ndimage.uniform_filter1d(amp,size=at(.009))
        y*=smooth[:,None]
        return y.astype('f')
    def print_mix(self,pcm,cues):
        if pcm.exists() or cues.exists():raise FileExistsError('Use fresh sound destinations.')
        sf.write(pcm,self.mix(),RATE,subtype='PCM_24')
        cues.write_text(json.dumps(self.cues,indent=2),encoding='utf-8')
    def bake(self,picture,out):
        if out.exists():raise FileExistsError(out)
        pcm=out.with_suffix('.wav')
        self.print_mix(pcm,out.with_suffix('.json'))
        sp.run(['ffmpeg','-v','error','-n','-i',str(picture),'-i',str(pcm),'-map','0:v:0','-map','1:a:0',
                '-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',str(out)],check=True)
        report=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','1','-i',str(out),'-vn','-sn',
                '-filter_threads','1','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
        print(report.stderr.decode(errors='ignore').split('Summary:')[-1])
def complete():
    score=Mix(LENGTH,0.)
    score.studio()
    score.valley()
    score.gather()
    return score
if __name__=='__main__':
    a=ArgumentParser(description='Mix the full 43.20 s programme with the local recordings.')
    a.add_argument('output',type=Path,help='Fresh PCM .wav file, or .mp4 with --picture')
    a.add_argument('--picture',type=Path,help='Existing silent picture')
    p=a.parse_args()
    if p.picture:
        if p.output.suffix.lower()!='.mp4':a.error('Supply a .mp4 destination.')
        complete().bake(p.picture,p.output)
    else:
        if p.output.suffix.lower()!='.wav':a.error('Supply a .wav destination.')
        complete().print_mix(p.output,p.output.with_suffix('.json'))
