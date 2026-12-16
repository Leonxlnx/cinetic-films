"""Time-locked score. The bed stays at its original speed and in chronological order.
Rhythmic examples use recorded Unruly layers and share the sequencer's event list.
"""
from paths import *
from clockwork import *
import chorus
from scipy import signal
from scipy.ndimage import maximum_filter1d
import io,subprocess as sp,zipfile,json,hashlib
import soundfile as sf
from functools import lru_cache

RATE=48000
LEN=FRAMES*800
def amp(db):return 10.**(db*.05)
def db(v):return 20*np.log10(np.maximum(v,1.e-9))
def secs(x):return round(RATE*x)
def read_file(f,rate=1.,length=None):
    data,sr=sf.read(f,dtype='float32',always_2d=True)
    if length:data=data[:round(sr*length*rate)]
    if sr!=RATE or rate!=1.:
        from fractions import Fraction
        q=Fraction(RATE/(sr*rate)).limit_denominator(250)
        data=signal.resample_poly(data,q.numerator,q.denominator,axis=0).astype('f')
    if data.shape[1]==1:data=np.repeat(data,2,axis=1)
    return data
def hp(x,hz):
    return signal.sosfilt(signal.butter(2,hz,'highpass',fs=RATE,output='sos'),x,axis=0).astype('f')
def tail(data,start):
    if start:
        n=min(len(data),secs(start))
        data[-n:]*=np.cos(np.linspace(0,np.pi/2,n,dtype='f')[:,None])**2
def fade(data,start):
    if start:
        n=min(len(data),secs(start))
        data[:n]*=np.sin(np.linspace(0,np.pi/2,n,dtype='f')[:,None])**2
def lufs(file):
    cmd=['ffmpeg','-hide_banner','-nostats','-threads','2','-filter_threads','2','-i',str(file),'-af','loudnorm=I=-14:TP=-1.5:LRA=10:print_format=json','-f','null','-']
    res=sp.run(cmd,capture_output=True,check=True)
    text=res.stderr.decode('utf-8',errors='replace')
    return json.loads(text[text.rfind('{'):text.rfind('}')+1])

class Mix:
    arrangement='C'
    def __init__(self):
        self.data=np.zeros((LEN,2),'f')
        self.cues=[]
        self.kit=zipfile.ZipFile(A/'unruly.zip')
    @lru_cache(maxsize=60)
    def sample(self,src,rate):
        if type(src)==int:return read_file(A/f'fx-{src}.wav',rate)
        name=next(k for k in self.kit.namelist() if k.endswith(' - '+src+'.wav'))
        return read_file(io.BytesIO(self.kit.read(name)),rate)
    def add(self,b,src,gain,duration=None,offset=0.,pan=0.,rate=1.,reference=0.,fadein=.00017,fadeout=.013,wet=0.,bass=0.,tag='',back=False):
        x=self.sample(src,rate)
        if back:x=x[::-1]
        cut=secs(offset/rate)
        x=x[cut:cut+secs(duration) if duration else None].copy()
        fade(x,fadein);tail(x,fadeout)
        if bass:x=hp(x,bass)
        panmat=np.sqrt(np.clip([1.-pan,1.+pan],.0,2.)).astype('f')
        x*=amp(gain)/max(np.abs(x).max(),1.e-6)*panmat
        p=secs(b*T-(reference-offset)/rate)
        self.over(p,x)
        if wet:
            # Very short three-wall response using only the actual recording.
            for dt,l,r in [(.016,.44,.31),(.032,.19,.3),(.068,.27,.12),(.082,.14,.12),(.106,.09,.13),(.136,.04,.071)]:
                self.over(p+secs(dt),x[:,::-1]*np.array([l,r],'f')*wet)
        self.cues.append(dict(beat=round(b,5),frame=round(b*T*FPS),source=src,gain_peak_db=round(gain,3),start_sample=p,length=len(x),
                              source_offset=offset,speed=rate,pan=pan,reference=reference,room=wet,highpass=bass,reverse=back,role=tag))
    def over(self,p,x):
        start=max(0,p);stop=min(LEN,p+len(x))
        if stop>start:self.data[start:stop]+=x[start-p:stop-p]
    def music(self):
        # Linear excerpt from beat 120. Synchronization cuts at phrase boundaries.
        x=read_file(A/'music-133.mp3')
        pre=.08
        p=secs(BED*T-pre)
        first=secs(IN_POINT-pre)
        y=x[first:first+LEN-p].copy()
        fade(y,.104);tail(y,1.31)
        # The mix opens around the library break, leans back under the close
        # mechanics, and returns to a wide stereo image before the last hit.
        ride=[(19.8,-21.6),(20.36,-16.9),(21.72,-15.0),(23.,-10.65),(24.,-8.3),(28.,-8.5),
              (32.,-8.1),(35.2,-8.7),(36.57,-13.6),(38.84,-13.6),(40.71,-20.4),
              (41.51,-20.4),(42.71,-14.2),(43.58,-13.8),(44.81,-16.2),(45.52,-16.2),
              (46.87,-16.4),(47.51,-16.4),
              (48.31,-8.6),(50.66,-9.6),(51.,-13.),(51.5,-13.),(52.14,-8.48),
              (54.66,-9.7),(55.,-13.6),(55.46,-13.6),(56.,-9.2),(60.,-8.34),
              (63.11,-8.34),(64.,-9.1),(67.61,-10.3),(68.,-13.7),(71.11,-13.9),
              (72.,-8.),(76.,-8.4),(77.89,-11.),(79.61,-11.),(80.,-7.9),(85.,-7.9),
              (88.49,-8.75),(89.1,-12.07),(89.79,-12.07),(90.61,-8.6),
              (91.09,-7.95),(92.,-7.75),(100.,-7.75)]
        ride=chorus.backing(ride,self.arrangement)
        times,gains=np.array(ride).T
        level=np.interp((p+np.arange(len(y)))/(T*RATE),times,gains).astype('f')
        self.over(p,y*amp(level[:,None]))
        self.cues.append(dict(beat=BED,frame=round(BED*T*FPS),source='music-133.mp3',start_sample=p,source_sample=first,length=len(y),gain_envelope_db=ride,
                              role='unbroken recording underneath the sequencer demonstration'))
    def percussion(self):
        add=self.add
        add(INTRO,'Kick (hard)',-.95,1.12,rate=.754,wet=.78,fadeout=.17,tag='mallet on first frame of compression')
        add(INTRO,'Low Tom 22 (hard)',-6.1,.94,rate=.714,wet=.66,fadeout=.15,tag='resonance')
        add(INTRO,'Loose Hat (soft)',-20.2,1.93,rate=.566,wet=.75,fadeout=.79,tag='grains lift')
        add(3.38,'Ride Bell (soft)',-19.8,1.25,rate=.556,fadeout=.33,tag='edge reveal')
        add(4.,'Side Stick (soft)',-11.34,.4,rate=.81,wet=.44,tag='clip cut')
        for q in score():
            b=q.beat;i=q.row
            if b>=76.:continue
            if i==3 and b>=24.:continue
            if i==0 and b>=36.:continue
            if i==2 and b>=56.:continue
            ear=0 if i==3 else (q.column/15.-.5)*.49
            src=NAMES[i] if i!=2 else 'Snare 13'
            typ='hard' if q.v>107 else ('medium' if q.v>78 else 'soft')
            level=[-14.,-10.3,-10.7,-2.16][i]
            rate=[.94,.97,.902,.793][i]
            length=[.185,.235,.263,.421][i]
            space=[.14,.28,.17,.22][i]
            reference=[.0015,.0029,.0075,.0052][i]
            if b>=BED:
                level-=3.4+3.1*soft(b,20.,23.71)
            if i==3 and b>=BED:level-=2.+5.*soft(b,20.,22.9)
            if i==1:
                level+=1.17*soft(b,17.92,18.48)*(1.-soft(b,23.,24.12))
                if 36.<=b<55.88:level-=4.6
                if b>=56.:
                    rate=.934
                    level+=1.3+3.35*soft(b,67.1,68.)*(1.-soft(b,71.,72.))
                    ear=sin(q.column*2.*pi/7.)*.29
            if i==2:
                rate=.888
                level=-9.93+db(q.v/111.)
                if q.column==4 and q.v<77:level+=1.34
                if q.column==12 and b>=46.9:
                    ear=(q.roll-1.5)*.292
                    rate=[.891,.955,.934,.898][q.roll]
                    level+=[-.14,-1.6,-.61,-.95][q.roll]
                    length=[.028,.028,.029,.382][q.roll]
                    space=.38 if q.roll==3 else .13
            add(b,f'{src} ({typ})',level,length,pan=ear,rate=rate,fadeout=min(.057,length*.36),
                wet=space,reference=reference,tag=f'row {i+1}, step {q.column+1}, repeat {q.roll+1}')
        add(24.,'Ride (medium)',-21.4,1.86,rate=.51,fadeout=.45,tag='pad build')
        add(28.,'Crash (medium)',-20.,2.15,rate=.97,fadeout=.68,tag='pad lift')
        add(52.,'Crash Bow (hard)',-20.,2.09,rate=.79,fadeout=.57,tag='wide')
        add(72.,'Low Tom 22 (medium)',-16.,.63,rate=.72,tag='drum return')
        add(92.,'Ride Bell (medium)',-18.2,3.8,rate=.75,fadeout=1.16,wet=.35,tag='mark')
        chorus.support(self,self.arrangement)
    def foley(self):
        add=self.add
        add(.075,2857,-16.5,.165,rate=.72,reference=.0143,tag='actuator')
        add(INTRO,2182,-11.2,.34,rate=.81,reference=.0551,tag='felt attack')
        add(1.37,1122,-21.6,.24,offset=.69,reference=.797,rate=.72,pan=.24,tag='brass seat')
        add(3.72,166,-14.5,.55,rate=.89,reference=.286,fadeout=.13,tag='move')
        for j,b in enumerate(sorted(flicks())):
            one=j%3==0
            src=1111 if not one else 1830
            dt=.0241 if not one else .1086
            add(b,src,-10.65 if b==CREATE else (-17.9 if b<20 else -21.2),.111 if not one else .18,
                offset=dt-.019,reference=dt,rate=[1.,1.053,.939,1.09][j%4],pan=sin(j*1.6)*.19,tag='pointer down')
        for j,b in enumerate(detents(TRIM,9)):
            add(b,2534,-25.5,.053,rate=.947+j*.036,reference=.0132,pan=-.12,tag='trim detent')
        for b,g,t in [(6.,-19.,.9),(11.11,-23.,1.1),(15.71,-18.7,.78),(19.65,-20.,.75),
                      (35.95,-18.7,1.12),(44.97,-20.,.79),(50.84,-17.3,.91),(71.81,-18.,.65),(91.67,-19.5,.78)]:
            add(b,166,g,.581,rate=t,reference=.297,fadeout=.124,tag='cut air')
        for b in [24.,28.,36.,52.,60.,72.]:
            add(b,2857,-17.8,.26,offset=.005,reference=.097,rate=.81,wet=.34,tag='slide')
        for b in [22.91,69.8,87.7]:add(b,1471,-17.8,1.19,rate=.73,reference=.42,fadeout=.29,tag='pass')
        add(25.71,1486,-20.,3.41,reference=.86,rate=.96,fadeout=.95,bass=95.,tag='separation')
        # A soft scrape and the three detents leading to four repeats.
        add(40.61,1122,-20.3,.235,offset=.689,reference=.797,rate=.746,pan=.15,tag='velocity falls')
        for k,b in enumerate(detents(REPEAT,3)):
            add(b,1111,-17.91,.121,offset=.133,reference=.15,rate=.866+k*.123,tag='repeat selector')
        for j in range(4):
            pan=(j-1.5)*.397
            add(52.36+j*.144,2857,-18.95,.287,reference=.0961,rate=.761+j*.042,pan=pan,wet=.235,tag='spring extension')
            add(55.+j*.0625,2182,-16.31,.096,reference=.057,offset=.044,rate=.91+j*.041,pan=pan,wet=.22,tag='four presses')
        for k,ev in enumerate(score()):
            b=ev.beat
            if ev.row!=3 or not (24.<=b<36. or 56.<=b<76.):continue
            gain=-14.4 if b<28. else -18.8
            if 68.<=b<72.:gain=-15.9
            pan=.2*(ev.column/8.-1.) if b<36. else .227*sin(ev.column*pi/8.)
            add(b,1830,gain,.118,offset=.089,reference=.1116,rate=[.96,1.04,1.079][k%3],pan=pan,wet=.21,tag='switch contact')
        from sync import actuations
        for k,b in enumerate(actuations()):
            if b<56. or 68.<=b<72. or b>=80.69:continue
            add(b,2182,-15.8 if b<76. else -12.98,.17,offset=.037,reference=.0567,rate=[.921,.798,.852][k%3],wet=.17,tag='felt contact')
        # Close grains have a wider sound than the distant mechanism.
        for b,pan,gain,speed in [(76.21,-.23,-21.5,.58),(78.24,.24,-18.4,.487),(80.26,.0,-21.4,.61)]:
            add(b,'Loose Hat (soft)',gain,.87,rate=speed,reference=.017,pan=pan,bass=1237.,wet=.321,fadeout=.61,tag='grain lift')
        add(78.,1471,-19.45,1.53,rate=.536,reference=.4326,fadeout=.41,bass=228.,tag='inside the powder')
        add(80.62,2857,-15.8,.287,reference=.0961,rate=.74,wet=.24,tag='mallet release')
        add(90.61,1486,-20.,2.55,reference=2.126,rate=.964,fadeout=.613,bass=85.,tag='mark assembly')
        # Small pieces of the metal recording share the flight of the visible grains.
        # Fewer contacts as the lens leaves the drum and the vertical bars settle.
        grains=[(.012,-25.1),(.079,-28.3),(.113,-26.7),(.196,-25.8),(.203,-28.7),
                (.233,-24.3),(.268,-28.6),(.301,-26.4),(.326,-22.3),(.352,-28.3),
                (.371,-25.6),(.436,-26.2),(.521,-28.9),(.535,-26.1),(.602,-28.1),
                (.721,-24.7),(.776,-25.2),(.838,-28.1),(.894,-26.6),(.905,-27.1),
                (.998,-26.4),(1.116,-28.4),(1.297,-28.6),(1.383,-29.3),(1.605,-28.6)]
        for k,(t,g) in enumerate(grains):
            attack=(.0998,.422,.5318,.6974,.7962)[k%5]
            rate=(1.04,1.18,1.36,.812,.954,1.06,1.25)[k%7]
            pan=.469*sin((t-.302)*3.68)+.238*sin(k*2.941)
            add(89.+t,1122,g+5.2,.032+.006*(k%3),offset=attack-.007,reference=attack,
                rate=rate,pan=pan,wet=.118,bass=1358.,tag='moving grains')
    def finish(self):
        from master import score_signature,sha
        # The exact sound materials must already be cleared and local.
        sources=json.loads((ROOT/'materials.json').read_text(encoding='utf8'))
        for name,record in sources.items():
            if Path(name).suffix.lower() not in ('.wav','.mp3','.zip'):continue
            if not (A/name).is_file() or sha(A/name)!=record['sha256']:
                raise ValueError(f'The local recording {name} is missing or changed. For a separate local score use master.py --assemble --local-score.')
        self.music();self.percussion();self.foley()
        self.cues.sort(key=lambda c:c['start_sample'])
        render=hp(self.data,28.)
        # Stereo-linked safety limiter. 5 ms lookahead, held peaks, 58 ms release.
        def peak(x):
            peak=np.max(np.abs(x),axis=1)
            raw=maximum_filter1d(peak,481)
            slow=signal.lfilter([.00036],[1.,-.99964],raw).astype('f')
            return np.maximum(raw,slow)
        def master(gain):
            y=render*amp(gain)
            k=peak(y)
            g=np.minimum(1.,amp(-2.75)/np.maximum(k,1.e-6))
            g=1.+signal.lfilter([.0085],[1.,-.9915],g-1.).astype('f')
            return y*g[:,None]
        file=C/'score.wav'
        out=master(0.)
        sf.write(file,out,RATE,subtype='PCM_24')
        a=lufs(file)
        gain=-14.-float(a['input_i'])
        out=master(gain)
        sf.write(file,out,RATE,subtype='PCM_24')
        a=lufs(file)
        print(a)
        receipt=dict(bpm=BPM,rate=RATE,frames=FRAMES,fps=FPS,trim_db=gain,analysis=a,arrangement=self.arrangement,
                     score_signature=score_signature(),pcm_sha256=sha(file),cues=self.cues)
        (ROOT/'cues.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
        return file
if __name__=='__main__':Mix().finish()

