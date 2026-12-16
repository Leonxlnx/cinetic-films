"""Editorial markers, source checks, and timing against decoded stereo."""
from paths import *
import json,subprocess as sp,sys
import soundfile as sf
from scipy import signal
from score import BANK,playback
import master
LABELS={
    0:'Six panes catch the light',
    57:'Catch the word in the next wave',
    129:'A song appears on the glass',
    221:'The water runs backward',
    281:'Slips',
    351:'Away?',
    421:'The dot leaves the question mark',
    452:'Shazam',
    547:'A drop taps the button',
    554:'Listening',
    624:'The mark opens into two channels',
    716:'Follow the tide around the bend',
    780:'Cold rises out of the blue water',
    932:'The four letters strike together',
    977:'Through the ice',
    1029:'The guitar answers in warmer light',
    1125:'Funk lands on the backbeat',
    1254:'The cover crops the moving letters',
    1286:'Shazam identifies Cold Funk',
    1330:'Kevin MacLeod',
    1449:'The artist name lifts off the display',
    1543:'Cut the lacquer',
    1619:'Follow the needle',
    1672:'The jacket wraps around the record',
    1760:'The sleeve closes',
    1806:'The song appears under Recently Found',
    1940:'Open Library',
    1988:'The song appears under Today',
    2082:'The Library rolls into a paper wave',
    2118:'Found',
    2208:'Inside the wave',
    2269:'Open onto the sun',
    2297:'Saved',
    2335:'The final dot lands',
    2416:'A bead of light lifts from the page',
    2450:'The first hook forms',
    2460:'The second hook forms',
    2524:'Shazam signs off',
    2699:'Last frame'
}
def markers():
    return [dict(frame=f,seconds=round(f/FPS,6),beat=round(f/(FPS*BEAT),5),action=t) for f,t in LABELS.items()]
def save(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
def assemble(folder):
    score=master.checked_score(folder)
    cues=json.loads((folder/'score.json').read_text(encoding='utf8'))
    lag=max(abs(1000.*(c['sample']/RATE-c['frame']/FPS)) for c in cues)
    assert lag<=500./FPS+1e-5
    assert all(0<=c['frame']<master.FRAMES for c in cues)
    contacts=markers()
    full=dict(rate=RATE,fps=FPS,bpm=TEMPO,frames=master.FRAMES,pcm_sha256=master.sha(score),score_mix_sha256=master.sha(folder/'mix.json'),max_quantization_ms=lag,
              track='Cold Funk',artist='Kevin MacLeod',entry_beat=180,source_lead_seconds=.024,
              rejoin={'start_beat':71.09,'end_beat':71.49,'source_offset_beats':272},
              contacts=contacts,cues=cues)
    save(ROOT/'cues.json',full)
    save(ROOT/'contacts.json',contacts)
    print(len(cues),'placed effects,',len(contacts),'editorial markers. Sample versus frame',round(lag,3),'ms worst.')
    return full
def decode(path):
    raw=sp.check_output(['ffmpeg','-hide_banner','-v','error','-threads','2','-filter_threads','1','-i',str(path),'-vn','-ar',str(RATE),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2).astype('float64')
def motion_band(x):
    return signal.sosfilt(signal.butter(2,[315,11800],fs=RATE,btype='bandpass',output='sos'),x,axis=0)
def reference(c):
    # Rebuild just the dry source. Returns and perspective filtering, other
    # effects, the band and AAC all reduce correlation in the delivered file.
    if 'speed' not in c:return None
    clip,r=sf.read(BANK/(c['source']+'.ogg'))
    if clip.ndim>1:clip=clip.mean(axis=1)
    if c['reverse']:clip=clip[::-1]
    direct=playback(clip,c['speed']*r/RATE)
    return motion_band(direct)
def normalized_search(signal_,x,start,span=960):
    a=max(0,start-span)
    b=min(len(signal_),start+len(x)+span)
    chunk=signal_[a:b]
    if len(chunk)<len(x) or len(x)<32:return 0.,0.,0.
    cc=signal.correlate(chunk,x,mode='valid',method='fft')
    levels=np.concatenate(([0.],np.cumsum(chunk**2)))
    norm=np.sqrt(np.maximum(0,(levels[len(x):]-levels[:-len(x)])*np.dot(x,x)))
    cc=cc/np.maximum(norm,1.e-10)
    pick=int(np.argmax(cc));delay=a+pick-start
    cc2=cc.copy();cc2[max(0,pick-44):pick+45]=0.
    return float(cc[pick]),1000.*delay/RATE,float(max(cc2))
def score_matches(path,folder,full):
    out=decode(path)[:master.FRAMES*800]
    assert out.shape==(master.FRAMES*800,2),out.shape
    signal_=motion_band(out)
    matches=[]
    for c in full['cues']:
        dry=reference(c)
        if dry is None:continue
        slope=(c['pan']+1.)*np.pi/4.
        a=c['sample']
        x=dry[:min(5500,len(out)-a)]
        if len(x)<128:continue
        # The dry start may include silence. Match the first substantial 90 ms
        # after onset or around the largest peak of a reversed performance.
        trigger=int(np.argmax(abs(dry))) if c['reverse'] else int(np.argmax(abs(dry)>.127*max(abs(dry))))
        offset=max(0,trigger-(1880 if c['reverse'] else 88))
        measure=dry[offset:min(offset+4720,len(out)-a)]
        if len(measure)<128:continue
        lo=max(0,a+offset-1024);hi=min(len(out),a+offset+len(measure)+1024)
        section=signal_[lo:hi]@np.array([np.cos(slope),np.sin(slope)])
        v,delay,other=normalized_search(section,measure,a+offset-lo)
        evidence='weak' if v<.23 else 'ambiguous' if v-other<.054 or abs(delay)>2.35 else 'match'
        matches.append(dict(frame=c['frame'],action=c['action'],delay_ms=round(delay,3),
                         correlation=round(v,5),evidence=evidence,source=c['source']))
    save(folder/'matches.json',matches)
    dry,rate=sf.read(folder/'score.wav')
    assert dry.shape==out.shape and rate==RATE
    mono=out.mean(axis=-1)
    step=RATE//4
    chunks=[]
    for i in range(0,len(out)-step+1,step):
        v,lag,alt=normalized_search(mono[max(0,i-1024):i+step+1024],dry[i:i+step].mean(axis=-1),min(i,1024))
        chunks.append(dict(second=i/RATE,delay_ms=round(lag,3),correlation=round(v,6)))
    save(folder/'mix-correlation.json',chunks)
    print('Dry cue evidence', {status:sum(row['evidence']==status for row in matches) for status in ('match','ambiguous','weak')})
    print('Window correlation, minimum and worst absolute delay ms',min(k['correlation'] for k in chunks),max(abs(k['delay_ms']) for k in chunks))
    return matches
if __name__=='__main__':
    folder=C/'master'
    full=assemble(folder)
    if len(sys.argv)>1:score_matches(ROOT/sys.argv[1],folder,full)

