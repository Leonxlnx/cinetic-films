"""Open Court · private editorial accompaniment for the rendered picture."""
from common import *
import json, hashlib, subprocess
from scipy import signal,ndimage
import soundfile as sf
import pyloudnorm as pyln

SR=48000
N=round(SR*LENGTH)
F=ROOT.parents[1]/'film'
SOURCE=json.loads((ROOT/'recordings.json').read_text(encoding='utf-8'))
USED={}
CUES=[]
CLOCK=np.arange(N,dtype=np.float32)/SR/B
FIRST=.0295
def at(seconds):return round(SR*seconds)
def amp(db):return 10.**(db*.05)
def dbfs(level):return 20*np.log10(1.e-10+level)
def envelope(keys):return np.interp(CLOCK,*zip(*keys)).astype('f')
def tone(x,hz,kind='lowpass'):
    return signal.sosfilt(signal.butter(2,hz,kind,fs=SR,output='sos'),x,axis=0).astype('f')

def filename(id):
    return str(id)+('.mp3' if isinstance(id,str) or id==160 else '.wav')

@lru_cache(40)
def read(id):
    key=filename(id)
    candidates=[D/key,A/key,F/'sound'/key]
    path=next((p for p in candidates if p.exists()),None)
    if path is None:raise FileNotFoundError(key)
    expected=SOURCE[key]
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected['sha256']:raise ValueError(path.name)
    USED[key]=expected
    x,sample_rate=sf.read(path,dtype='float32',always_2d=True)
    if x.shape[1]==1:x=np.repeat(x,2,axis=1)
    if sample_rate!=SR:x=signal.resample_poly(x,SR,sample_rate,axis=0)
    return x

def put(dst,x,index):
    ia=max(0,index);ib=min(len(dst),len(x)+index)
    if ia<ib:dst[ia:ib]+=x[ia-index:ib-index]

def taper(x,start,end):
    a=min(len(x),at(start));z=min(len(x),at(end))
    if a:x[:a]*=np.sin(np.linspace(0,pi*.5,a))[:,None]**2
    if z:x[-z:]*=np.cos(np.linspace(0,pi*.5,z))[:,None]**2
    return x

def bed():
    x=read(160)
    m=np.zeros((N,2),'f')
    # Preserve the record's four-beat break before the first full drop and
    # jump to the composer's complete ending on a sixteen-beat boundary.
    for beat,source_beat,count in [(0,16,80),(80,240,16)]:
        src=at(FIRST+source_beat*B)
        length=at(B*count)
        fade=.024 if beat else .002
        pre=at(fade) if beat else 0
        y=x[src-pre:src+length].copy()
        put(m,taper(y,fade,.024),at(beat*B)-pre)
        CUES.append(dict(recording='160.mp3',role='Music',placeBeat=beat,frame=round(beat*B*FPS),sourceSeconds=src/SR,durationBeats=count))
    # First hear the court itself, then let the record in with the first click.
    gain=envelope([(0,-26),(2,-20),(2.65,-19),(3.8,-13),(4,-2),(7,-.5),(11,-1),(15,-2),(20,-1),(23,-2),(26,-3),(30,-2.5),(36,-2),(38,-3),(40,-4),(42,-5),(44,-1),(47,-2),(48,-1.7),(55,-2.4),(58,-1.7),(68,-1.8),(71,-3.6),(72.4,-6),(74,-1.5),(78,-2),(79.8,-1),(80,0),(88,0),(92,0),(96,-5.)])
    for beat,lead,release,amount in [(.14,.55,.72,5.),(2,.31,.29,5.),(4,.33,.13,7.),(11.16,.19,.3,2.),(15,.11,.14,3.),(18.44,.2,.29,4.),(27,.29,.17,4.),(30,.48,.19,7.),(34.24,.14,.08,4.),(38,.53,.2,6.),(42,.65,.16,9.),(46.12,.4,.32,5.),(48,.62,.16,5.5),(54,.52,.21,9.),(58,.21,.23,4.),(61,.21,.28,4.),(64.9,.16,.3,3.),(72.31,.53,.23,11.),(78.38,.26,.23,4.),(83.51,.19,.23,4.)]:
        gain-=amount*np.exp(-((CLOCK-beat)/np.where(CLOCK<beat,lead,release))**2*1.7)
    closed=envelope([(0,.8),(2,.4),(4,.16),(6,0),(12,.15),(24,.27),(28,.39),(30,.48),(32,.32),(38,.18),(44,.32),(47.65,.85),(48,.0),(51,.13),(53.98,.59),(54.35,.03),(58,0),(68,.15),(72.2,.89),(72.5,.04),(78,.08),(80,.43),(85.63,.222),(86.78,.65),(87.1,.52),(88.5,.1)])
    gain-=4.*np.exp(-((CLOCK-81.62)/.28)**2)
    # Give the dry click and its physical answer time to resolve. The windows
    # bridge their transients, then open back into the existing bass phrase.
    gain-=envelope([(0,0.),(37.74,0.),(37.98,3.8),(38.24,3.8),(38.59,0.),
                    (41.81,0.),(42.,4.7),(42.17,4.7),(42.58,0.),
                    (57.76,0.),(57.96,2.9),(58.12,2.9),(58.37,.0),
                    (60.79,.0),(60.98,3.5),(61.10,3.5),(61.35,0.),
                    (64.48,0.),(64.83,4.2),(65.01,4.2),(65.34,0.),
                    (85.81,0.),(86.31,2.4),(86.74,5.1),(87.03,5.8),(87.54,2.1),(88.65,0.),(96.,0.)])
    m+=(tone(m,1850)-m)*closed[:,None]
    return taper(m*amp(gain)[:,None],.004,.43)
FX=np.zeros((N,2),'f')

def take(id,beat,role,hit,start,stop,rms=-24,pan=0.,speed=1.,low=None,reverse=False,attack=.005,release=.05):
    x=read(id)[at(start):at(stop)].copy()
    if reverse:x=x[::-1]
    if speed!=1.:x=signal.resample_poly(x,100,round(speed*100),axis=0)
    y=tone(x,42,'highpass')
    if low:y=tone(y,low)
    y=taper(y,attack,release)
    y*=np.sqrt(np.array([1-pan,1+pan]))
    power=ndimage.uniform_filter1d((y*y).mean(axis=1),min(len(y),at(.042)))
    y*=amp(rms-dbfs(np.sqrt(power.max())))
    index=at(beat*B-(stop-hit if reverse else hit-start)/speed)
    put(FX,y,index)
    CUES.append(dict(recording=filename(id),role=role,hitBeat=beat,frame=round(beat*B*FPS),inSample=index,sourceRange=[start,stop],sourceAttack=hit,speed=speed,pan=pan,lowpassHz=low,reverse=reverse,rms=rms,attack=attack,release=release))
def ball(beat,hit,role,rms,pan,speed=1.):
    take('tennis',beat,role,hit,hit-.045,hit+.39,rms,pan,speed,9600,release=.116)
def click(beat,role,hit=.025,pan=.1,rms=-23,speed=1.):
    take(1111,beat,role,hit,max(0.,hit-.019),hit+.083,rms+1.5,pan,speed,8600,attack=.002,release=.018)
def spot():
    take(2111,.63,'Far stand',.29,0,3.8,-27,-.17,.92,3400,attack=.069,release=1.64)
    take(1471,.66,'Ball rolls into focus',.43,0,1.12,-23,-.33,1.14,4700)
    take('dribble',2.045,'Near baseline',.224,.158,.496,-19,-.12,.89,11000,release=.095)
    ball(2.03,1.157,'Baseline contact',-18,-.14,.91)
    take(2083,2.05,'Court body',.25,.148,.75,-25,-.08,.72,780)
    click(4.,'Select ball',.025,.18,-20,.9)
    take('catch',4.01,'Freeze frame',1.554,1.489,1.806,-24,.16,1.29,6500,release=.079)
    take(1530,5.33,'Pull back to poster',.356,.12,.58,-26,-.16,.8,5800)
    take(1461,9.98,'Inspector push',.16,0,.49,-29,.32,.82,2700)
    click(11.16,'Prototype tab',.147,.24,-19,1.13)
    take(2073,13.26,'Connection point',.006,0,.24,-29,.13,1.61,4200,attack=.001)
    click(15.,'Drag starts',.274,.12,-24,.89)
    take(1471,16.9,'Draw wire',.43,.04,1.12,-33,.12,.91,2300)
    take(2077,18.42,'Snap destination',.028,0,.53,-24,.29,1.52,6500)
    click(18.45,'Release destination',.399,.31,-26,1.12)
    take(1530,19.65,'Poster pair',.356,.12,.59,-25,-.13,.91,6600,True)
    take(1461,22.64,'Interaction inspector',.16,0,.44,-28,.24,.8,3700)
    click(27.,'Open animation picker',.025,.15,-21,1.01)
    take(3124,27.76,'Dissolve row',.013,0,.08,-30,.16,.81,5600,attack=.001,release=.012)
    take(3124,28.27,'Smart animate row',.013,0,.08,-27,.16,1.13,5600,attack=.001,release=.012)
    click(30.,'Smart animate',.149,.13,-20,.89)
    take('catch',30.01,'Transition catch',2.236,2.171,2.539,-26,.13,1.12,5800,release=.089)
    take(2073,30.05,'Transition engages',.006,0,.22,-26,.21,1.19,4100,attack=.001)
    click(32.64,'Select duration',.274,.05,-23,1.09)
    for i,beat in enumerate([33.14,33.43,33.64,34.24]):
        a=[.011,.221,.442,.011][i]
        take(2534,beat,'Duration key',a,max(0.,a-.009),a+.132,-25 if i<3 else -22,.12,.98+.03*i,8600,attack=.001,release=.03)
    take(1461,36.64,'Pan to play',.16,.0,.55,-24,.35,.76,4100)
    click(38.,'Present',.022,.14,-16.5,.83)
    take(2384,38.24,'Presentation cut',.106,.02,.28,-21,.18,1.03,6500)
    click(42.,'Trigger hotspot',.396,.32,-17.5,1.04)
    take('smash',42.027,'First serve',.002,0,.47,-15.5,.22,1.12,9800,attack=.0003,release=.114)
    ball(42.06,2.431,'Ball changes ends',-23,.22,1.23)
    take(1471,42.66,'Follow Smart animate',.43,.05,1.16,-24,-.24,1.22,4600)
    take(2077,43.84,'Ace lands',.028,0,.51,-22,-.32,1.13,3800)
    take(2111,45.46,'First cheer',.98,.05,4.52,-28,.1,.84,4300,attack=.58,release=1.04)
    take(1482,47.78,'Cut through felt',.96,.21,1.6,-21,-.07,1.05,4300,True,release=.55)
    take(1486,48.56,'Ride over net',1.04,.23,4.88,-25,.16,1.21,6900,release=1.07)
    take(1461,50.57,'Tape passes below lens',.16,.01,.46,-23,-.24,1.16,3900)
    take(2384,52.55,'Sideline cut',.106,.02,.32,-28,.26,.78,4100)
    ball(54.02,3.761,'Line call',-16,.03,.77)
    take('smash',54.047,'Felt under pressure',.002,0,.71,-17,.02,.71,8400,attack=.0003,release=.16)
    take(2082,54.05,'Low court impact',.181,.05,.79,-22,.09,.75,780,release=.26)
    take(354,54.63,'Match applause',1.185,.41,4.74,-30,.07,1.12,3200,attack=.41,release=.65)
    for i,(b,h,p) in enumerate([(58.03,1.739,.34),(61.04,3.115,-.34),(64.88,1.157,.32)]):
        sample=[.744,1.234,1.694][i]
        take('dribble',b+.008,'Hard court',sample,sample-.056,sample+.332,-20.3-.17*i,p,.82+.09*i,8800,release=.108)
        ball(b,h,['Game','Set','Match'][i],[-17.7,-17.2,-16.2][i],p,.91+.11*i)
        take(2083,b+.013,'Print flex',.25,.181,.69,-26,p,.79+i*.11,790)
    take(1530,59.68,'Game turns',.356,.17,.59,-27,-.11,.94,5100)
    take(1530,63.55,'Set turns',.356,.17,.59,-26,.11,1.16,5100)
    take(1471,67.48,'Pull out to the print',.43,.0,1.12,-27,.17,.98,3100)
    take(1461,70.99,'Cursor racquet',.16,.0,.48,-25,.37,.74,3700)
    ball(72.33,5.036,'Return volley',-17,.12,.77)
    take('smash',72.36,'String bed',.002,0,.71,-14,.12,.88,12400,attack=.0003,release=.16)
    take(2082,72.35,'Strings tighten',.181,.07,.87,-21,.08,1.12,4100)
    take(462,73.84,'Crowd breaks',1.35,.46,5.85,-27,-.05,1.08,3700,attack=.46,release=1.37)
    take(1482,74.62,'Full stop',.96,.0,1.9,-25,.17,1.4,4700,release=.38)
    for i,(b,h) in enumerate([(78.38,1.157),(79.7,1.739),(80.43,2.431)]):
        ball(b,h,'Dot bounce',-19-2*i,.29,1.04+.11*i)
    click(81.62,'Final prototype click',.274,.36,-21,1.16)
    take('catch',81.64,'Catch the dot',1.554,1.489,1.806,-22,.31,1.05,7100,release=.079)
    take(1530,82.19,'Rally slides in',.356,.14,.56,-29,.22,1.12,5900)
    click(83.52,'Punctuation settles',.399,.25,-27,.93)
    take(1530,86.64,'Period arc',.356,.08,.59,-27.,-.11,.83,4100,True)
    take('catch',86.925,'Signature',2.236,2.171,2.539,-21.,.0,.90,7700,release=.089)

def main():
    guard.budget(ROOT)
    music=bed();spot()
    meter=pyln.Meter(SR)
    loud=meter.integrated_loudness
    print('Music',loud(music),'FX',loud(FX))
    # Linked lookahead entirely precedes the final AAC encoder.
    y=tone(music+FX,27,'highpass')
    for _ in range(2):
        y*=amp(-14.18-loud(y))
        env=ndimage.maximum_filter1d(abs(y).max(axis=1),at(.043))
        red=np.maximum(0.,dbfs(env)+2.25)
        gain=ndimage.uniform_filter1d(ndimage.uniform_filter1d(red,at(.018)),at(.012))
        y*=amp(-gain)[:,None]
    tp=dbfs(np.max(abs(signal.resample_poly(y,4,1,axis=0))))
    if tp>-1.9:y*=amp(-1.9-tp)
    print('Mix',loud(y),'True peak',min(-1.9,tp))
    scratch=S/'new-master.wav'
    sf.write(scratch,y,SR,subtype='PCM_24')
    scratch.replace(S/'master.wav')
    for cue in CUES:
        cue['action']=cue['role']
    (ROOT/'cues.json').write_text(json.dumps(sorted(CUES,key=lambda x:x['frame']),indent=2),encoding='utf-8')
    (ROOT/'recordings.json').write_text(json.dumps(USED,indent=2),encoding='utf-8')
if __name__=='__main__':main()
