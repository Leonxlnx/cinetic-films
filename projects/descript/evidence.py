"""Independent audio and cut checks for the decoded mix.

Contact references are the isolated, edited sources before the final
interactions of stem gain, stereo summation and AAC compression. Never use
the released mix as its own test signal.
"""
from common import *
import subprocess as sp
from collections import Counter
import stage,cut,score,mix,microphone,texture
from scipy import signal
from scipy.ndimage import uniform_filter1d
import soundfile as sf
from dataclasses import dataclass

SONG={
   10:'The first tom opens the moving shot in video',
   37:'The first picture settles at the second drum',
   191:'The selected word becomes the Descript field',
   289:'The first colored front enters the measured waveform',
   612:'Brass returns as the deletion prompt takes over',
   918:'The peach selection begins inside count-in',
   936:'The second selection closes across the w of Now',
   973:'The ribbons clear the insertion points for the new letters',
   991:'The highlights clear the finished word countdown',
   1188:'The enlarged transcript changes to the cut and paste instruction',
   1459:'The center of the waveform takes over the reordered shots',
   1694:'The active caption reaches the preview',
   1854:'The two blue beams begin to travel apart',
   1980:'The instrumental pickup opens three strips of time',
   2016:'The two outside surfaces turn through their shared seam',
   2124:'The brass returns on the first frame of the opener',
   2232:'The projected light pools converge into paper',
   2520:'Only the recorded word one remains centered',
   2556:'The last chord begins the editorial signature',
}
VOICES={
  cut.RAW_PLAY:{
    'start':'The first spoken count-in enters the rehearsal',
    'next':'The second vocal pickup cues two lamps',
    'one':'The single red lamp follows the repeated pickup',
    'two':'The word two lights the blue pair',
    'three':'The script reaches three amber beams',
    'four':'Four green beams finish the source clip',
  },
  cut.UP_PLAY:{
    'one':'The count-in audition starts on one',
    'two':'The two-light shot plays second in the count-in',
    'three':'The count-in audition finishes on three',
  },
  cut.DOWN_PLAY:{
    'three':'The same amber clip now starts the countdown',
    'two':'The two-light shot and syllable stay together',
    'one':'The red shot and its one close the countdown',
  },
}

@dataclass(frozen=True)
class Proof:
    frame:int
    action:str
    name:str
    ref:np.ndarray
    attack:int
    expected_sample:int

def voice_word(word,order,raw=False):
    for k,i,j in cut.cuts(order):
        if k==word:return i,j
    raise KeyError(word)

def decoded(path):
    cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror',
        '-threads','1','-filter_threads','1','-i',str(path),'-map','0:a:0',
        '-ar',str(SR),'-ac','2','-f','f32le','-threads','1','pipe:1']
    buf=sp.check_output(cmd)
    return np.frombuffer(buf,dtype='<f4').reshape(-1,2).copy()

def soundtrack_attack(song,anchor):
    """Single upper-band rise within the visually chosen frame."""
    base=anchor*SPF
    margin=2*SPF
    v=song[base-margin:base+margin]
    y=np.diff(v,axis=0,prepend=v[:1])
    power=uniform_filter1d((y*y).sum(axis=1),int(.0016*SR))
    energy=np.sqrt(np.clip(power,1e-12,None))
    d=round(.0042*SR)
    rise=energy[d:]-energy[:-d]
    a=margin-round(.0065*SR);b=margin+round(.008*SR)
    at=a+int(np.argmax(rise[a-d:b-d]))
    target=.24*energy[at]+.76*energy[at-d]
    t=at
    while t>at-d and energy[t]>target:t-=1
    return base+t-margin

def references():
    song,rate=sf.read(BUILD/'music.wav',dtype='float32')
    assert rate==SR
    for frame,action in SONG.items():
        attack=soundtrack_attack(song,frame)
        a=max(0,attack-round(.08*SR));b=min(len(song),attack+round(.23*SR))
        yield Proof(frame,action,'Funk Trunk',song[a:b].copy(),attack-a,attack)
    for start,order in score.PLAY:
        v=np.repeat(cut.piece(order)[:,None],2,axis=1)
        if start==cut.DOWN_PLAY:
            v[:5100]*=gain(np.interp(np.arange(5100),[0,2200,3200,5000],[-6.75,-6,-5,0]))[:,None]
        for k,action in VOICES[start].items():
            clip=cut.TAKES[k]
            left,right=voice_word(k,order)
            onset=(left-clip.a)*SPF+clip.attack
            expected=start*SPF+onset
            yield Proof(round(expected/SPF),action,'A One, A Two',v,onset,expected)
    for e in texture.effects():
        yield Proof(e.frame,e.action,e.sample.source,e.sample.x,e.sample.hit,e.frame*SPF)

def rounded(x,n=6):return round(float(x),n)

def attack_band(x):
    """A second predeclared view isolates the mechanical transient above
    the fundamentals. Filter both sides identically without a phase delay."""
    sos=signal.butter(2,[1200,10100],btype='bandpass',fs=SR,output='sos')
    return signal.sosfiltfilt(sos,x,axis=0).astype('f')

def locate(y,upper,ref):
    wide=stage.find_hit(y,ref.ref,ref.frame/FPS,ref.attack/SR,search=.085)
    if wide['evidence']=='match':return wide,'wide',None
    attack=stage.find_hit(upper,attack_band(ref.ref),ref.frame/FPS,ref.attack/SR,search=.085)
    # A quiet layer can hide behind a low line or a sustained note. Accept
    # the isolated transient only if full-band timing independently concurs.
    if attack['evidence']=='match' and abs(attack['delay_ms']-wide['delay_ms'])<=.42:
        return attack,'attack',wide
    return wide,'wide',attack
def same_words(program):
    """Compare the same decoded samples in the two different play orders."""
    y=program.mean(axis=1).astype('d')
    evidence=[]
    for word in cut.UP:
        samples=[];places=[]
        for start,order in score.PLAY:
            a,b=voice_word(word,order)
            # Ignore the tiny de-click tapers and the one local gain ride.
            left=(start+a)*SPF+(5650 if word=='three' else 370)
            right=(start+b)*SPF-400
            samples.append(y[left:right])
            places.append([left,right])
        for i,j in [(0,1),(1,2)]:
            p=samples[i]
            q=samples[j]
            corr=np.corrcoef(p,q)[0,1]
            # Limit testing to one video frame either side of the edit.
            co=signal.correlate(q,p,method='fft')
            mid=len(p)-1
            lag=int(np.argmax(co[mid-SPF:mid+SPF+1])-SPF)
            evidence.append(dict(word=word,left=places[i],right=places[j],
                          sample_offset=lag,correlation=rounded(corr)))
    return evidence

def analyze(path,target=None,strict=False):
    assert stage.RATE==SR
    program=decoded(path)
    count=len(program)
    assert LENGTH*SPF<=count<LENGTH*SPF+1024,(count,LENGTH*SPF)
    tail=program[LENGTH*SPF:]
    y=program[:LENGTH*SPF]
    upper=attack_band(y)
    refs=sorted(references(),key=lambda z:z.frame)
    cues=[];result=[];contact=[]
    for i,ref in enumerate(refs):
        if not i%9:guard.budget(ROOT,10)
        point=dict(frame=ref.frame,action=ref.action)
        check,method,aux=locate(y,upper,ref)
        entry=dict(point,delay_ms=check['delay_ms'],correlation=check['correlation'],evidence=check['evidence'])
        cues.append(point);result.append(entry)
        offset=ref.expected_sample-ref.frame*SPF
        contact.append(dict(entry,source=ref.name,comparison=method,secondary=aux,expected_mix_sample=ref.expected_sample,
                            nominal_offset_ms=rounded(1000*offset/SR,3),next_peak=check['next_peak']))
        if check['evidence']!='match' or abs(check['delay_ms'])>9:
            print(ref.frame,ref.name,check['delay_ms'],check['correlation'],check['evidence'])
    dups=Counter(e['frame'] for e in cues)
    assert max(dups.values())==1,dups
    lengths=same_words(y)
    label=target or Path(path).stem
    stats=microphone.measure(y)
    mono=microphone.measure(y.mean(axis=1))
    audit=dict(file=Path(path).name,sha256=digest(path),
       decoded_samples=count,program_samples=len(y),aac_tail=len(tail),
       padded_peak_db=rounded(db(np.max(abs(tail))),1) if len(tail) else None,
       full_mix=stats,mono=mono,word_tests=lengths,events=contact,
       direct_counts=dict(Counter(e['evidence'] for e in result)))
    dump(PROOF/(label+'-sound.json'),audit)
    print(label,stats,mono,audit['direct_counts'],'max |lag|',max(abs(e['sample_offset']) for e in lengths),
          'min count corr',min(e['correlation'] for e in lengths),flush=True)
    if strict:
        assert all(abs(q['sample_offset'])<=1 and q['correlation']>.94 for q in lengths),lengths
        assert -15<=stats['integrated']<=-14 and stats['dBTP']<=-1.2
        dump('matches.json',result)
        dump('cues.json',cues)
    return audit

def audio_trial():
    f=PROOF/'private-aac.m4a'
    sp.run(['ffmpeg','-y','-hide_banner','-nostdin','-v','error','-xerror',
        '-threads','1','-filter_threads','1','-i',str(mix.MASTER),'-map','0:a:0',
        '-map_metadata','-1','-c:a','aac','-b:a','256k','-ar',str(SR),
        '-ac','2','-threads','1','-movflags','+faststart',str(f)],check=True)
    analyze(f,'private-aac')
if __name__=='__main__':
    if len(sys.argv)>1:analyze(ROOT/sys.argv[1],strict=sys.argv[1]=='final.mp4')
    else:audio_trial()
