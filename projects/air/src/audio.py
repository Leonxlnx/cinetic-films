"""Sample-accurate picture lock, recorded Foley and measure-before-trim stereo mix."""
from score import *
from scipy import ndimage as ndi
from scipy.io.wavfile import read
import warnings,re
from collections import namedtuple
import subprocess as sp
def db(x):return 10.**(x/20.)
def dbfs(y):return 20*log10(max(1.e-12,float(np.abs(y).max())))
def norm(y):
 return y/(max(1.e-8,float(np.abs(y).max())))
def slice48(path):
 return np.frombuffer(sp.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(path),'-vn','-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
@lru_cache(None)
def source(i):return slice48(private/(str(i)+'.wav')).mean(1)
def rms(y):return np.sqrt(max(.0000001,np.mean(y*y)))
def envelope(y,a=.001,b=.007):
 t=np.arange(len(y))/SR
 return (np.minimum(1.,t/a)*np.minimum(1.,(len(y)/SR-t)/b)).astype('f4')*y
# Recording, contact neighborhood, pre- and post-roll.
MAP={
 'latch':(1727,.0938,.014,.078),
 'soft':(1727,.762,.012,.065),
 'F4':(1727,1.091,.033,.077),
 'A':(1727,1.659,.024,.072),
 'B':(1727,2.447,.022,.074),
 'C':(1727,2.814,.028,.074),
 'D':(1727,3.535,.022,.067),
 'E':(1727,5.239,.028,.091),
 'F':(1727,6.91,.021,.073),
 'Space':(1727,7.687,.034,.086),
 'pad':(1738,.129,.011,.043),
 'click':(1738,.129,.011,.158),
 'release':(1738,.245,.013,.036),
 'silk':(2891,.475,.11,.061),
 'swish':(2891,.634,.093,.092),
 'beat':(2891,1.081,.072,.077),
 'tail':(2891,1.243,.105,.38),
}
@lru_cache(120)
def strike(name,speed=1.,low=143.,high=11600.,reverse=False):
 i,t,pr,post=MAP[name]
 y=source(i)
 s=int(round(SR*t))
 b=s-round(pr*SR)
 e=s+round(post*SR)
 out=signal.sosfilt(signal.butter(2,[low,high],btype='bandpass',fs=SR,output='sos'),y[b:e]).astype('f4')
 out=envelope(out,.003,min(.025,post*.56))
 if reverse:out=out[::-1].copy()
 out=signal.resample_poly(out,1000,round(speed*1000),window=('kaiser',7.9)).astype('f4')
 peak=round((post if reverse else pr)*SR/speed)
 q0=max(0,peak-round(.012*SR/speed));q1=min(len(out),peak+round(.012*SR/speed))
 index=int(np.argmax(np.abs(out[q0:q1])))+q0
 return norm(out),index
def breath(dur=.34,tone=0.,seed=77):
 # A close, short, unpitched air displacement. The textured attack is real wing Foley.
 rng=np.random.default_rng(seed)
 n=round(dur*SR)
 y=rng.normal(size=n)
 a=signal.sosfilt(signal.butter(3,[116.+30.*tone,447.+81.*tone],btype='bandpass',fs=SR,output='sos'),y)
 b=signal.sosfilt(signal.butter(2,[1624.+430.*tone,8210.+640.*tone],btype='bandpass',fs=SR,output='sos'),y)
 c=signal.sosfilt(signal.butter(2,[63.,99.],btype='bandpass',fs=SR,output='sos'),y)
 u=np.arange(n)/n
 air=norm(a)*.59+.42*norm(c)+.119*norm(b)
 env=np.exp(-np.power((u-.59)/(.31-.164*u),2))*np.sin(pi*u)
 return norm(air*env).astype('f4'),round(.57*n)
def stereo(y,pan):
 return y[:,None]*V(sqrt(1.-pan),sqrt(1.+pan))[None,:]
def mount(dst,y,b):
 s=max(0,-b);e=min(len(y),len(dst)-b)
 if e>s:dst[s+b:e+b]+=y[s:e]
def direct(frame,action,name,gain=-13.,speed=1.,pan=0.,sub=0.,low=143.,high=11600.,reverse=False):
 return dict(frame=frame,action=action,name=name,gain=gain,speed=speed,pan=pan,sub=sub,low=low,high=high,reverse=reverse)
def session():
 cues=[
  direct(36,'Hinge begins to open','silk',-24.,.82,-.21,low=193.,high=6510.,reverse=True),
  direct(77,'The forewings spread','tail',-22.,1.16,.14,low=244.,high=6590.),
  direct(149,'Spotlight key makes contact','F4',-9.8,1.095,-.044,sub=.28,low=194.,high=12850.),
  direct(155,'Spotlight key rebounds','release',-22.1,1.19,-.038),
  *[direct(f,'Type “'+k+'” in Spotlight',n,-14.5-db0,rate,-.27+.02*i,sub=.18,high=9221.) for i,(f,k,n,rate,db0) in enumerate(zip([205,213,220,228,237,245],'Morpho','ABCDEF',[1.21,1.09,1.165,1.10,1.16,1.14],[0.,1.3,1.,1.9,.4,.7]))],
  direct(281,'Press the Morpho search result','click',-15.,1.0,-.17),
  direct(291,'Second press opens the folder','click',-13.8,1.081,-.17),
  direct(356,'Select Pearl in Gallery','click',-13.72,.918,-.18),
  direct(383,'Preview Detail in Gallery','click',-16.5,.987,.0),
  direct(411,'Select Azure in Gallery','click',-13.8,1.107,.11),
  direct(451,'Press Space to start Quick Look','Space',-11.8,1.015,.104,sub=.11,high=11600.),
  direct(460,'Quick Look opens the movie','release',-21.,1.09,.11),
  direct(562,'Choose Trim in Quick Look','click',-15.,1.062,.116,high=11897.),
  direct(600,'Take the leading handle','pad',-15.5,.963,-.27,sub=.19,high=8230.),
  direct(654,'Release at 1 second','release',-16.8,1.125,-.17),
  direct(712,'Take the trailing handle','pad',-15.52,1.014,.24,sub=.11,high=8590.),
  direct(769,'Release at 6 seconds','release',-16.48,1.063,.17),
  direct(824,'Choose Done','click',-13.84,.981,.18,sub=.074),
  direct(908,'Pick up the trimmed movie','pad',-15.7,1.10,-.01),
  direct(939,'Hold Command','B',-12.31,.943,-.108,sub=.21,high=10440.),
  direct(961,'Press Tab','A',-11.84,.99,-.176,sub=.08,high=10648.),
  direct(1034,'Snap Azure to the end of Detail','release',-13.48,.9,-.08),
  direct(1110,'Set the playhead for Amber','click',-17.16,.981,-.07),
  direct(1137,'Drag the Amber range','pad',-15.86,1.112,-.17,sub=.13),
  direct(1175,'Finish the range','release',-19.33,1.112,.15),
  direct(1199,'Press Q to connect Amber','C',-10.74,1.019,-.026,sub=.167,high=12441.),
  direct(1256,'Set the next connection point','click',-14.27,.882,.042),
  direct(1321,'Pick up Pearl in the browser','pad',-15.29,.94,-.118,sub=.084),
  direct(1387,'Release Pearl above Amber','release',-13.74,1.081,-.03),
  direct(1442,'Stop the playhead on the composite','click',-16.53,1.013,.09),
  direct(1485,'Select Amber','click',-15.12,.984,.019),
  direct(1510,'Hold Command','B',-12.53,1.036,-.1,sub=.033),
  direct(1527,'Press 6 to open the Color inspector','F',-11.31,1.089,.061,sub=.13),
  direct(1575,'Take the saturation slider','pad',-15.68,.972,.082),
  direct(1650,'Release the saturation slider','release',-16.47,1.042,.206),
  direct(1730,'Set the playhead at the start','click',-15.42,1.025,-.278),
  direct(1796,'Choose Play Full Screen','pad',-12.86,1.095,.187,sub=.12),
  direct(1875,'Azure opens into view','beat',-22.08,1.33,-.03,low=215.,high=7420.),
  direct(1936,'Amber crosses the right frame edge','swish',-22.35,1.078,.34,low=225.,high=6938.),
  direct(1988,'Pearl crosses the left frame edge','silk',-22.06,1.18,-.34,low=238.,high=7445.),
  direct(2130,'The display comes back into view','tail',-24.65,.91,.174,low=138.,high=5678.)]
 winds=[(17,.31,-27.,-.24,.34),(54,.52,-21.,-.14,.8),(157,.31,-24.,.21,1.9),(299,.252,-26.,-.11,.47),
        (423,.37,-26.,.067,.17),(464,.321,-28.,.147,.9),(569,.27,-28.,.123,1.1),(687,.44,-28.,-.04,1.64),
        (946,.28,-27.,-.11,.52),(965,.21,-26.,.05,1.25),(1031,.38,-26.,-.06,-.2),
        (1202,.28,-24.,-.07,.82),(1357,.383,-26.,.14,1.24),(1534,.283,-26.,.16,1.4),
        (1682,.54,-27.,-.1,.84),(1799,.51,-22.37,.031,.18),(1931,.471,-26.,.284,1.17),
        (1985,.32,-26.,-.288,.83),(2086,.61,-28.,.02,-.16),(2175,.46,-26.,.17,.82),(2358,.55,-28.,-.16,.16)]
 return cues,winds
def take(cue):
 y,index=strike(cue['name'],cue['speed'],cue['low'],cue['high'],cue['reverse'])
 dry=stereo(y,cue['pan'])*db(cue['gain'])
 p=round((cue['frame']+cue['sub'])*800)
 return dry,p-index,p
def normalize_peaks(y,ceiling=-1.85):
 v=np.max(np.abs(y),axis=1)
 peak=ndi.maximum_filter1d(v,size=1441,mode='nearest')
 g=np.minimum(1.,db(ceiling)/np.maximum(.00001,peak))
 rr=ndi.uniform_filter1d(g,size=1181,mode='nearest')
 return y*rr[:,None]
def meter(path):
 result=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','2','-i',str(path),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,encoding='utf-8',errors='replace')
 info=result.stderr.split('Summary:')[-1]
 integrated=float(re.search(r'\bI:\s+(-?\d+\.?\d*) LUFS',info).group(1))
 tp=float(re.search(r'Peak:\s+(-?\d+\.?\d*) dBFS',info).group(1))
 return integrated,tp
def print_stereo(y,name):
 print(name,'peak',round(dbfs(y),2),'average',round(20*log10(rms(y)),2),'mono corr',round(np.corrcoef(y.T)[0,1],4),flush=True)
def duck_profile():
 duck=np.ones(N,dtype='f4')
 for f,amount in [(147,.145),(292,.083),(451,.135),(961,.094),(1199,.113),(1527,.103),(1796,.084)]:
  x=np.arange(-6500,8500)/4460
  duck[f*800-6500:f*800+8500]-=np.exp(-x*x)*amount
 return duck
def mix_session(print_stems=False):
 guard.budget(proj)
 cues,wind_specs=session()
 bed=edit(decode(),0)
 write(private/'edit-reference.wav',SR,np.int16(np.clip(bed*.59,-1,1)*32766))
 fx=np.zeros_like(bed)
 for c in cues:
  dry,b,_=take(c);mount(fx,dry,b)
 air=np.zeros_like(bed)
 for i,(f,dur,gain,pan,tone) in enumerate(wind_specs):
  y,offset=breath(dur,tone,77+i)
  mount(air,stereo(y,pan)*db(gain),round(f*800-offset))
 duck=duck_profile()
 # Very short studio reflections keep the transients in the same acoustic as the guitar.
 room=np.zeros_like(bed)
 for a,v in [(.012,.091),(.022,.074),(.049,.031),(.068,.028)]:
  mount(room,fx[:,::-1]*v,round(a*SR))
 y=bed*duck[:,None]+fx+room+air
 print_stereo(bed,'master music');print_stereo(fx,'contacts');print_stereo(air,'wind')
 if print_stems:
  excerpt('quiet-string',bed[:int(2.5*SR)]*.67)
  excerpt('naked-out',bed[int(40.*SR):]*.66)
  excerpt('foley',(fx+air+room)[:int(8.*SR)])
 temp=private/'balance-temp.wav'
 write(temp,SR,y)
 i,tp=meter(temp)
 print('Pre trim',i,tp)
 master=normalize_peaks(y*db(-14.65-i))
 write(private/'mix.wav',SR,master.astype('f4'))
 print('Premux',meter(private/'mix.wav'))
 print_stereo(master,'picture mix')
 if print_stems:
  excerpt('mix-test',master[:int(10.*SR)])
  for j in range(3):
   section=slice(j*15*SR,(j+1)*15*SR)
   excerpt(f'mix{j}',master[section])
   excerpt(f'fx{j}',(fx+room+air)[section])
  print('No production effects on the last chord',round(float(np.max(np.abs((fx+room+air)[40*SR:]))),8))
 (private/'audio-map.json').write_text(json.dumps(dict(cues=cues,wind=wind_specs),indent=2,ensure_ascii=False),encoding='utf-8')
 return master
if __name__=='__main__':mix_session(True)
