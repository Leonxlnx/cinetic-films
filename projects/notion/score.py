"""Windy!  A frame-addressed stereo arrangement made only from the cited recordings.

Run from the root with .venv/Scripts/python.exe projects/notion/score.py.
The bed edit rejoins three phrase starts. All times in FX arguments refer to the
source file, so a change of playback speed never causes a cue to miss its frame.
"""
from pathlib import Path
import sys,math,json,functools,hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
from scipy import signal,ndimage
import soundfile as sf
import pyloudnorm as pyln

FS=48000
FPS=60
LEN=47.5
N=int(LEN*FS)
BEAT=60./105.
FIRST=.14
def db(x):return np.power(10.,np.asarray(x)*.05)
def todb(x):return 20.*np.log10(np.maximum(1.e-10,x))
def samples(seconds):return round(seconds*FS)
def sec(beat):return FIRST+BEAT*beat
def nearest(beat):return round(sec(beat)*FPS)/FPS
def interp(t,keys):
    a,b=zip(*keys)
    return np.interp(t,a,b).astype('f4')
def band(x,cut=0,mode='highpass',order=2):
    if cut<=0:return x
    sos=signal.butter(order,cut,mode,output='sos',fs=FS).astype('f4')
    return signal.sosfilt(sos,x,axis=0)
def fade(x,a=.004,b=.03):
    m=min(samples(a),len(x));n=min(samples(b),len(x))
    if m:x[:m]*=np.sin(np.linspace(0.,np.pi*.5,m,dtype='f4'))[:,None]**2
    if n:x[-n:]*=np.cos(np.linspace(0.,np.pi*.5,n,dtype='f4'))[:,None]**2
    return x
def add(bus,segment,start):
    a=max(0,start)
    b=min(N,start+len(segment))
    if b>a:bus[a:b]+=segment[a-start:b-start]
def stereo(seconds=LEN):return np.zeros((samples(seconds),2),dtype='f4')
def load(p):
    x,hz=sf.read(p,dtype='float32',always_2d=True)
    if x.shape[1]==1:x=np.tile(x,(1,2))
    if hz!=FS:x=signal.resample_poly(x,FS,hz,axis=0)
    return x
@functools.lru_cache(maxsize=15)
def fxfile(i):
    path=D/'audio'/f'fx-{i}.wav'
    if not path.exists():path=D.parent/'assets'/f'{i}.wav'
    return load(path)

def bed():
    track=load(D/'audio/music-1168.mp3')
    music=stereo()
    # Open on plucked notes. Dip into the quieter variation before the paper opens.
    # Return on the bright phrase and keep the original ending and final delay intact.
    for begin,end,skip in [(0,32,0),(32,48,80),(48,83,136)]:
        head=0 if begin==0 else samples(sec(begin)-.060)
        tail=min(N,samples(sec(end)-.014))
        offset=samples(skip*BEAT)
        cut=track[head+offset:tail+offset].copy()
        fade(cut,.046 if begin else .005,.046 if end<83 else .12)
        add(music,cut,head)
    del track
    b=(np.arange(N,dtype='f4')/FS-FIRST)/BEAT
    f=interp(b,[(-1,4.0),(2,5.4),(7.,5.2),(8.5,2.4),(15.,2.2),(15.85,-1.2),(16.,-.3),(18,0.3),
                (22,-.8),(25,-1.7),(27,-1.),(30,.15),(31.85,-.35),(32.,1.4),(36.,1.7),(40.,.15),
                (43.,.4),(46.,-1.),(47.73,-2.8),(48.,.45),(56.,.9),(59.,1.2),(62.,.6),
                (65.,.4),(68.,.05),(71.,0.),(74.,.7),(75.9,.6),(77.,1.),(82.,1.)])
    for beat,attack,release,dip in [
        (3.4,.15,.8,1.3),(5.85,.33,.32,1.8),(12.97,.2,.3,1.7),(15.81,.61,.09,7.),
        (25.5,.20,.31,2.2),(28.92,.36,.19,4.8),(31.95,.49,.33,1.5),
        (39.27,.21,.36,2.),(41.55,.56,.52,1.6),(44.18,.28,.22,2.9),(47.59,.66,.23,5.5),
        (51.87,.39,.24,1.7),(64.,.53,.61,4.9),(68.38,.49,.3,2.4),(73.13,.32,.27,2.1),(75.02,.21,.31,2.7)]:
        delta=b-beat
        f-=dip*np.exp(-1.65*(delta/np.where(delta<0,np.float32(attack),np.float32(release)))**2)
    inner=interp(b,[(0.,.08),(3.,.0),(5.9,.16),(7.,.02),(13.,.11),(15.82,.8),(16.08,.04),
                    (20.,.05),(25.34,.35),(26.,.10),(28.87,.49),(29.2,.03),(31.93,.16),(36.,.04),
                    (39.,.23),(42.,.28),(44.,.18),(47.7,.76),(47.99,.05),(50.,.05),(57.,.02),
                    (63.,0.),(64.,.51),(65.,.02),(68.38,.38),(68.92,.0),(74.,.06),(76.,0.)])
    music+=(band(music,1950,'lowpass')-music)*inner[:,None]
    music*=db(f)[:,None]
    return music

class Mix:
    def __init__(self):
        self.effects=stereo()
        self.cues=[]
    def sound(self,i,b,name,level,hit,start=0,end=None,rate=1.,pan=0,hp=90,lp=0,fi=.004,fo=.034,reverse=False):
        x=fxfile(i)
        end=min(end if end is not None else len(x)/FS,len(x)/FS)
        if not (start<=hit<=end):raise ValueError((i,name,start,hit,end))
        y=x[samples(start):samples(end)].copy()
        if reverse:y=y[::-1].copy()
        if rate!=1.:y=signal.resample_poly(y,100,round(rate*100),axis=0)
        y=band(band(y,hp),lp,'lowpass')
        fade(y,fi,fo)
        y*=np.sqrt(np.asarray([1.-pan,1.+pan],dtype='f4'))
        rms=ndimage.uniform_filter1d(np.mean(y*y,axis=-1),min(len(y),samples(.04)),mode='constant')
        gain=level-float(todb(np.sqrt(np.max(rms))))
        y*=float(db(gain))
        shift=(end-hit if reverse else hit-start)/rate
        mark=nearest(b)
        add(self.effects,y,samples(mark-shift))
        self.cues.append(dict(action=name,frame=round(mark*FPS),seconds=round(mark,6),beat=b,
                    file=f'fx-{i}.wav',source_trim_s=[start,round(end,6)],source_sync_s=hit,
                    rate=rate,pan=pan,highpass_hz=hp,lowpass_hz=lp,reverse=reverse,
                    attack_s=fi,release_s=fo,target_rms_db=level,gain_db=round(gain,4)))
    def arrange(self):
        take=self.sound
        # The red pencil, in three distinct movements, then the whole arm.
        for ix,(b,hit,a,z,rate) in enumerate([(-.158,.085,.011,.197,1.05),(.200,.998,.939,1.126,1.08),(.608,1.337,1.231,1.471,1.22)]):
            take(3194,b,f'Pencil flick {ix+1}',-24.8+ix*.6,hit,a,z,rate,-.16+ix*.13,114,10600,.004,.021)
        take(1530,1.83,'Pencil crosses the proof',-32.5,.355,.105,.65,.76,.14,70,4800)
        take(2384,2.66,'Letters press down',-30.,.104,.018,.27,.87,-.25,120,7000)
        take(1117,3.32,'Pencil point lands',-30.5,.13,.099,.241,.75,-.24,150,4700)
        take(2369,3.47,'Underline draw',-23.6,.165,.04,.72,1.10,-.27,119,8500,.018,.052)
        take(1461,5.69,'Yellow shaft fills the lens',-25.8,.164,.013,.86,.90,.08,120,5500)
        take(2380,6.09,'Stitched paper catches air',-26.7,.422,.06,.79,1.11,.26,204,9200)
        take(2427,8.,'Air behind the kite',-34.,3.31,1.92,5.51,1.08,.11,115,6900,.34,.46)
        take(67,7.41,'First bird',-32.,.225,.06,.93,1.19,-.24,480,9050,.04,.19)
        take(2368,8.65,'Underline fly',-28.,.322,.18,.61,.96,-.31,145,9200,.03,.046)
        take(2607,11.38,'Sail pulls away',-28.,.429,.04,.89,1.08,.28,113,3900,.08,.23)
        take(2384,11.87,'Ribbon trailing',-30.,.103,.04,.29,1.02,.37,230,8800)
        take(1104,12.41,'Blue time slip',-25.7,.147,.0,.39,.86,-.30,81,7500)
        take(2380,12.69,'Yellow time slip',-26.1,.328,.04,.59,1.18,.30,84,7900)
        take(1530,13.07,'Four meets four',-23.8,.357,.223,.62,.75,0,45,5100)
        take(1105,15.22,'Fold the slips flat',-28.4,.319,.07,.63,1.09,-.08,104,6600)
        take(2384,16.,'Day view resolves',-28.,.104,.033,.24,.87,0,115,6000)
        # Tight dry perspective with a hole for the decisive click.
        take(2605,19.82,'Dolly to Day',-33.,.272,.03,.83,1.23,.02,122,2900,.06,.18)
        take(1461,23.54,'Move in to task',-31.7,.166,.046,.73,1.14,-.08,126,3700)
        take(1117,25.50,'Press the Notion entry',-22.6,.128,.09,.26,1.03,-.06,110,10100,.003,.026)
        take(1530,26.86,'Move the task up the grid',-32.5,.355,.08,.71,.83,-.12,160,5900)
        take(1117,29.00,'Release at two',-21.1,.128,.084,.269,.87,-.11,65,11200,.003,.021)
        take(2384,29.31,'Slot closes',-30.7,.104,.04,.217,1.23,.03,170,6900)
        take(1530,30.09,'Follow to the Page panel',-33.,.355,.105,.619,1.07,.28,113,5100)
        take(1117,32.00,'Manage in Notion',-24.8,.128,.089,.222,1.16,.31,114,9400,.003,.022)
        take(1104,32.83,'Turn over to the database page',-25.7,.145,.00,.43,.73,.11,105,7900)
        take(1530,36.98,'Look into the attachment',-30.8,.352,.108,.681,.72,.01,87,6400)
        take(1105,38.18,'Back on the desk',-28.4,.312,.061,.55,.88,-.11,90,7500)
        take(2368,39.46,'Circle two',-25.2,.833,.64,1.316,1.09,-.41,125,9200,.017,.041)
        take(1105,40.93,'Turn the rough proof',-24.6,.322,.03,.775,.82,.22,91,8500,.014,.12)
        take(1101,41.81,'Jacket lands',-24.9,.469,.056,.80,.85,-.32,61,8100)
        take(2384,43.91,'Flick from two to four',-25.2,.105,.018,.32,.95,-.15,128,9250)
        take(1530,44.31,'Four strikes the desk',-23.8,.357,.11,.601,1.02,-.05,63,6400)
        take(1101,46.21,'Cover clears the spine',-23.6,2.052,1.763,2.508,.80,-.13,52,9200,.03,.14)
        take(1102,46.76,'The paper opens',-24.8,.211,.0,1.105,1.12,-.14,146,8100,.013,.132)
        take(2380,47.43,'Hills spring up',-26.,.421,.113,.71,1.18,.20,139,7100)
        take(1104,47.95,'Puppets stand',-24.,.147,.025,.351,.94,-.04,99,7900)
        # Open air. Several real takes at different distances keep the paw rhythm human.
        take(2427,55.,'Paper world into air',-33.8,5.68,1.77,13.96,.97,.04,114,9100,.65,.84)
        take(17,49.46,'Birds behind the ridge',-32.4,.984,.16,4.83,1.11,-.26,260,8500,.22,.79)
        take(2607,51.11,'Through the spread',-27.,.43,.017,1.31,1.03,-.13,94,5500,.041,.32)
        take(532,51.89,'Run through long grass',-29.1,1.04,.05,4.89,1.27,-.23,164,7300,.27,.51)
        # Each punctuation is on the first frame of a planted window in
        # the final gait. The unbroken interval at the apex has no footfalls.
        for j,b in enumerate([52.226,52.576,53.218,53.568,54.209,55.23,55.58,60.568,61.209,
                             62.084,62.813,63.105,64.622,65.030,65.672,66.022,66.693,67.043]):
            points=[(.136,.076,.187),(.216,.171,.312),(.384,.32,.445),(.491,.395,.551)]
            hit,a,z=points[j%4]
            take(1920,b,'Grass contact '+str(j+1),-33.8 if b>54 else -30.4,hit,a,z,.87+.11*(j%3),-.22,135,7200,.004,.019)
        take(2380,57.48,'Sail tugs the line',-29.4,.421,.072,.75,.91,.28,211,7200)
        take(67,58.56,'Small bird beyond the kite',-31.9,.222,.046,1.22,.92,.21,500,6800,.1,.33)
        take(1461,61.12,'Wide reveal',-30.4,.166,.04,.92,.78,.02,160,5200)
        take(2384,63.255,'Last push',-29.4,.105,.022,.28,.84,-.23,135,5100)
        for j,(hit,lo,hi) in enumerate([(.101,.044,.155),(1.101,1.045,1.145),(1.437,1.381,1.482)]):
            take(3194,63.48+j*.127,'Pencil returns '+str(j+1),-28.6+.6*j,hit,lo,hi,(1.28,1.38,1.49)[j],-.23+.065*j,216,9800,.004,.014)
        take(2605,64.27,'Hang in the air',-27.8,.334,.04,1.09,.92,.02,116,4300,.13,.27)
        take(532,64.65,'Grass brushes the paws',-27.,6.873,6.74,7.78,1.22,-.22,105,6900,.036,.16)
        take(1461,67.63,'Run out of the picture',-28.6,.156,.016,.79,.96,.25,87,7900)
        take(1104,68.39,'Taro pulls the next leaf',-24.8,.143,.0,.39,.77,-.04,71,8700)
        take(1530,69.79,'Set the answer',-30.4,.355,.19,.59,1.11,-.11,189,7200)
        take(2369,72.34,'The cord unspools',-28.2,.216,.0,.63,1.08,.14,192,8100,.016,.054)
        take(741,73.03,'Taro signs off',-24.7,.786,.64,1.092,.91,.32,244,7100,.012,.066)
        take(1530,73.91,'Ticket skates onto the table',-28.2,.357,.031,.74,.85,-.29,88,6700,.041,.086)
        take(1101,74.39,'Pass the lettering',-30.7,.469,.12,.721,.96,0,78,9500)
        take(3102,75.02,'Perforation opens',-25.8,1.394,1.345,1.792,1.40,.19,166,8290,.007,.048)
        take(2385,75.09,'Stiff paper tears',-29.7,.563,.44,.74,1.17,.13,283,10300,.013,.037)
        take(2384,75.91,'Turn the square over',-27.,.104,.016,.28,.88,.0,113,9300)
        take(1105,76.63,'Calendar lands',-27.3,.322,.232,.536,1.12,-.06,78,6700,.013,.052)
        take(1117,77.65,'Wordmark lands',-34.6,.128,.092,.218,.76,0,135,4600)
        self.cues.sort(key=lambda c:c['frame'])
def loudness(x):
    return float(pyln.Meter(FS).integrated_loudness(x))
def truepeak(x):
    level=0.
    for j in range(0,len(x),FS*6):
        part=x[max(0,j-100):j+FS*6+100]
        level=max(level,float(np.max(np.abs(signal.resample_poly(part,4,1,axis=0)))))
    return float(todb(level))
def limit(x,ceiling=-1.85):
    # Linked look-ahead and a smooth 55 ms release for the sparse paper transients.
    peak=ndimage.maximum_filter1d(np.max(np.abs(x),axis=1),samples(.013),mode='nearest')
    reduction=np.maximum(0.,todb(peak)-ceiling)
    threshold=ndimage.uniform_filter1d(reduction,samples(.004),mode='nearest')
    relax=signal.lfilter(np.array([.00040],dtype='f4'),np.array([1.,-.99960],dtype='f4'),threshold)
    draw=np.maximum(threshold,relax)
    return x*db(-draw)[:,None],float(np.max(draw))
def main():
    guard.budget(D)
    dependencies=('score.py','manifest.json')
    def fingerprint(name):
        return hashlib.sha256((D/name).read_bytes()).hexdigest()
    initial={name:fingerprint(name) for name in dependencies}
    m=Mix()
    m.arrange()
    print(len(m.cues),'recorded cues',flush=True)
    y=bed()+m.effects
    out=D/'out';out.mkdir(exist_ok=True)
    srcLU=loudness(y)
    y*=float(db(-14.1-srcLU))
    y,red=limit(y)
    peak=truepeak(y)
    if peak>-1.64:y*=float(db(-1.64-peak))
    report=dict(loudness=loudness(y),truepeak=min(-1.64,peak),limiter_max=red,original_loudness=srcLU,rate=FS,seconds=LEN)
    print(report,flush=True)
    sf.write(str(out/'mix.wav'),y,FS,subtype='PCM_24')
    (D/'cues.json').write_text(json.dumps(m.cues,indent=2),'utf8')
    (out/'levels.json').write_text(json.dumps(report,indent=2),'utf8')
    receipts={name:fingerprint(name) for name in (*dependencies,'cues.json','out/mix.wav')}
    if any(receipts[name]!=initial[name] for name in dependencies):
        raise SystemExit('Score source changed during the mix. Regenerate the score.')
    (out/'score.json').write_text(json.dumps(receipts,indent=2),'utf8')
if __name__=='__main__':main()

