"""A/B the *same* bar strike at the same pitches against every contact.

The full version anchors the wood's harder second lobe. The natural
version follows the first. The short versions shorten the gap between
these by ten cycles, with a matching crossfade and two gain laws.
"""
from pathlib import Path
import sys,time,json
WORK=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
import guard
guard.gentle()
import tones
from score import *
from match_audio import level
from attacks import generate
TAKES={
    'b':'Current mix',
    'd':'First wavefront, same complete strike',
    'e':'Phase matched, original peak',
    'f':'Phase matched, constant energy'}
REELS=[
    [(.302,1.365),(13.989,14.803),(15.773,16.477),(16.993,17.713),(18.156,19.22)],
    [(23.854,24.935),(26.865,27.906),(28.371,29.313),(31.29,31.887),(33.304,34.07)],
    [(34.263,35.187),(36.406,37.347),(38.17,38.882),(40.483,42.164)]]
BASE=tones.sample
def shorten(x,p,speed,energy=True):
    # Measured 1,428.375 Hz in the source. 335 source samples remove
    # almost ten cycles. The actual attack runs very slightly flat.
    # Best cross-correlation occurs at 334.6–335.1 samples.
    drop=round(335/speed)
    lag=round(25/speed)
    width=round(42/speed)
    stop=lag+width
    y=x[drop:].copy()
    y[:lag]=x[:lag]
    v=np.sin(np.linspace(0,np.pi/2,width))[:,None]**2
    y[lag:stop]=x[lag:stop]*(1.-v)+y[lag:stop]*v
    if energy:y*=np.sqrt(np.sum(x*x)/np.sum(y*y))
    return y,p-drop
def take(letter):
    def shaped(recording,trim,attack,speed,rms_db,pan,passband,taper,reverse):
        bar=recording=='bar' and attack==.0077
        if letter=='d' and bar:attack=.00072
        x,p=BASE(recording,trim,attack,speed,rms_db,pan,passband,taper,reverse)
        if bar and letter in 'ef':return shorten(x,p,speed,letter=='f')
        return x,p
    return shaped
def press(folder,program,labels,low=False,mids=True):
    tracks=[]
    for i,window in enumerate(REELS):
        pieces=[]
        for a,b in window:
            if pieces:pieces.append(np.zeros((at(.074),2),'f'))
            q=program[at(a):at(b)]
            pieces.append(q*fade(len(q),.011,.036))
        z=np.concatenate(pieces,axis=0)
        if len(z)>5*RATE:raise ValueError((i,len(z)))
        for key in labels:
            if key=='phone':
                y=.5*(z[:,:1]+z[:,1:])
                filt=signal.butter(2,[340.,7600.],fs=RATE,btype='bandpass',output='sos')
                y=signal.sosfilt(filt,y,axis=0)
            else:y=z
            sf.write(folder/f'{key}{i}.wav',y,RATE,subtype='PCM_16')
def compare(folder):
    folder.mkdir(exist_ok=True)
    stats=[]
    begin=time.monotonic()
    for letter,desc in TAKES.items():
        guard.budget(WORK)
        loc=folder/letter;loc.mkdir(exist_ok=True)
        pcm=loc/'mix.wav';audio=loc/'mix.m4a'
        cues=loc/'cues.json'
        tones.sample=take(letter)
        studio=complete()
        studio.export(pcm,cues)
        influence=generate(studio.rows)
        (loc/'onsets.json').write_text(json.dumps(influence,indent=2))
        press(loc,studio.effects*db(STAGE_GAIN-9.),('effects',))
        del studio
        if audio.exists():raise FileExistsError(audio)
        sp.run(['ffmpeg','-hide_banner','-v','error','-n','-i',str(pcm),'-filter_threads','1',
               '-c:a','aac','-b:a','320k','-threads:a','1','-movflags','+faststart',str(audio)],check=True)
        y=decode(audio)[:at(DURATION)]
        press(loc,y,('sum','phone'))
        r={'take':letter,'description':desc,'stereo':level(audio,False),'mono':level(audio,True),
           'cues':len(influence),'samples':len(y)}
        del y
        print('Reel',r,round(time.monotonic()-begin,3),flush=True)
        stats.append(r)
    (folder/'listen.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
if __name__=='__main__':compare(WORK/'scratch'/'audio-c')
