"""Editorial markers, mechanical timing and independent AAC comparisons."""
from space import *
import master,duo
import argparse,subprocess as sp
from scipy import signal
from scipy.io import wavfile

CONTACTS=[
    (None,'Yellow splits into red and green'),
    (1.25,'First red stroke'),(1.75,'Second green stroke'),
    (2.43,'Into the o'),(3.64,'Three subpixels resolve'),
    (5.5,'Red is lit'),(6.5,'Green is lit'),
    (7.94,'Where’s the yellow?'),
    (10.49,'The apertures turn into three sources'),
    (11.54,'Subpixels, Mixing light, Viewing distance'),
    (14.2,'RGB screens in NotebookLM'),(15.905,'Mind Map'),
    (16.74,'Select Mind Map'),(17.911,'Inside the folds'),
    (19.39,'Color on RGB screens in Studio'),
    (20.497,'Open the saved map'),(21.99,'RGB screens becomes the root'),
    (24.507,'Three linked topics'),(27.476,'Expand Mixing light'),
    (28.631,'Split into pairs of light'),
    (29.813,'Red and green make yellow'),(29.952,'Green and blue make cyan'),
    (30.091,'Blue and red make magenta'),(30.87,'Yellow, Cyan and Magenta'),
    (32.672,'Select Yellow'),(33.78,'The selected node becomes the chat prompt'),
    (34.965,'A question in the context of Mixing light'),
    (37.987,'Red and green subpixels blend into yellow from afar.'),
    (41.719,'Red lifts off the page'),(42.272,'Green lifts off the page'),
    (44.3745,'The middle red shutter turns'),(44.5435,'The middle green shutter turns'),
    (45.322,'The two channels weave together'),(46.585,'A yellow aperture'),
    (48.031,'Pull back through the same o'),(48.751,'Both channels read as yellow'),
    (53.991,'The word settles'),(54.895,'The first l lights red'),
    (55.367,'The second l lights green'),(56.48,'The three leaves become a map'),
    (58.806,'The purple feature icon'),(59.971,'NotebookLM Mind Maps'),
]
def markers():
    result=[]
    for b,title in CONTACTS:
        f=frame(b) if b is not None else 0
        result.append(dict(frame=f,seconds=round(f/FPS,6),beat=round(beat(f),5) if b is None else b,action=title))
    result.append(dict(frame=master.TOTAL-1,seconds=round((master.TOTAL-1)/FPS,6),beat=round(beat(master.TOTAL-1),5),action='Last frame'))
    return result
def events(folder):
    score=master.checked_audio(folder)
    report=master.read(folder/'score.json')
    contacts=markers()
    cues=[]
    for k in report['events']:
        f=k['frame'];n=k['sample']
        assert 0<=f<master.TOTAL and 0<=n<master.TOTAL*800
        cues.append(dict(frame=f,sample=n,beat=round((n/RATE-FIRST)/BEAT,6),action=k['name'],
                         source='original synthesis',peak_sample=k['peak_sample']))
    quantization=max(abs(c['frame']/FPS-c['sample']/RATE) for c in cues)
    assert quantization<=.5/FPS+1.e-7
    turns=[]
    for sample,k,i in report['shutters']:
        # Derive the moment that the slat is edge-on from wind.frag.
        sign=2*k-1
        u=2.*(i+.5)/31.-1.
        t=44.028+k*.169+.693*.5+(.216-.023*sign)*u*sign
        offset=sample/RATE-(t*BEAT+FIRST)
        turns.append(dict(frame=frame(t),sample=sample,channel=('red','green')[k],index=i,offset_ms=round(offset*1000.,5)))
    assert len(turns)==62 and max(abs(r['offset_ms']) for r in turns)<=.01043
    # Keep both attacks for each color pair, including the three quiet
    # responses between the main accents. Principal marker names stay fixed.
    colors=('red','green','blue')
    accents=sorted(duo.LEAF_NOTES.items())
    pairs=[]
    for i,name in enumerate(('yellow','cyan','magenta')):
        taps=[]
        for b,k in accents[i*2:i*2+2]:
            sample=round((FIRST+b*BEAT)*RATE)
            taps.append(dict(color=colors[k],beat=b,sample=sample,frame=round(sample/800)))
        event=next(e for e in cues if e['action']=='leaf '+str(i+1))
        assert event['sample']==taps[0]['sample']
        pairs.append(dict(result=name,notes=taps))
    data=dict(track='Modern Jazz Samba',artist='Kevin MacLeod',entry_seconds=FIRST,
              source_joins=report['cuts'],edit=report['edit'],frames=master.TOTAL,fps=FPS,bpm=TEMPO,rate=RATE,
              max_quantization_ms=round(quantization*1000.,6),pcm_sha256=master.sha(score),
              cues=cues,contacts=contacts,shutters=turns,color_pairs=pairs,
              recorded_effects=report.get('recorded_effects',[]))
    master.write(ROOT/'contacts.json',contacts)
    master.write(ROOT/'cues.json',data)
    print(len(cues),'accents,',len(contacts),'editorial markers,',len(turns),'subpixel crossings.',flush=True)
    return data
def decode(file):
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','1',
         '-i',str(file),'-vn','-ar',str(RATE),'-ac','2','-f','f32le','-']
    y=np.frombuffer(sp.check_output(cmd),'<f4').reshape(-1,2)
    if len(y)<master.TOTAL*800:raise ValueError('Decoded track is short')
    return y[:master.TOTAL*800].astype('d')
def best(chunk,ref,start):
    """Normalized sliding correlation over a +/-20 ms local search."""
    if len(ref)<64 or len(chunk)<len(ref):
        return 0.,0.,0.
    z=signal.correlate(chunk,ref,mode='valid',method='fft')
    p=np.r_[0.,np.cumsum(chunk**2)]
    norm=np.sqrt(np.maximum(0,(p[len(ref):]-p[:-len(ref)])*np.dot(ref,ref)))
    cc=z/np.maximum(1.e-11,norm)
    i=int(np.argmax(cc));delay=1000.*(i-start)/RATE
    hit=float(cc[i])
    cc[max(0,i-42):i+43]=0.
    return hit,delay,float(max(cc))
def search(x,y,n):
    l=max(0,n-960)
    r=min(len(x),n+len(y)+960)
    return best(x[l:r],y,n-l)
def measurements(file,folder,record):
    out=decode(file)
    sr,score=wavfile.read(folder/'score.wav')
    assert sr==RATE and score.shape==out.shape
    mono=out.mean(axis=1)
    pcm=score.astype('d').mean(axis=1)
    step=RATE//4
    chunks=[]
    for i in range(0,len(pcm)-step+1,step):
        v,lag,alt=search(mono,pcm[i:i+step],i)
        chunks.append(dict(second=round(i/RATE,4),delay_ms=round(lag,4),correlation=round(v,6),competing=round(alt,6)))
    master.write(folder/'mix-correlation.json',chunks)
    # No subtraction of the music or of other cues. Each dry event has to
    # stand on its own in the AAC mix. Periodic tones often admit other lags.
    modulation=duo.CANDIDATES[record['edit']][0][0]
    fx=duo.Chorus(len(score),modulation).cut()
    filters=signal.butter(2,[101.,11800.],btype='bandpass',fs=RATE,output='sos')
    mix=signal.sosfilt(filters,out,axis=0)
    dry=[]
    for n,name,source in fx.events:
        proj=np.sqrt(np.mean(source*source,axis=0))
        proj/=max(1.e-10,float(np.linalg.norm(proj)))
        reference=signal.sosfilt(filters,source@proj)
        if len(reference)<128:continue
        attack=int(np.argmax(abs(reference)>.13*np.max(abs(reference))))
        a=max(0,attack-72)
        y=reference[a:a+6480]
        l=max(0,n+a-960)
        r=min(len(out),n+a+len(y)+960)
        v,delay,alt=best(mix[l:r]@proj,y,n+a-l)
        rating='weak' if v<.23 else 'ambiguous' if v-alt<.054 or abs(delay)>2.35 else 'match'
        dry.append(dict(frame=round(n/800.),action=name,delay_ms=round(delay,3),
                        correlation=round(v,5),evidence=rating,alternative=round(alt,5),
                        window_offset_samples=a))
    dry.sort(key=lambda r:r['frame'])
    master.write(folder/'matches.json',dry)
    summary=dict(quarters=len(chunks),minimum_pcm_correlation=min(c['correlation'] for c in chunks),
                 largest_pcm_offset_ms=max(abs(c['delay_ms']) for c in chunks),
                 dry={k:len([e for e in dry if e['evidence']==k]) for k in ('match','weak','ambiguous')})
    print('Decoded timing',summary,flush=True)
    return summary
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('path',nargs='?')
    args.add_argument('--version',default='master')
    opt=args.parse_args()
    folder=C/opt.version
    record=events(folder)
    if opt.path:measurements(ROOT/opt.path,folder,record)

