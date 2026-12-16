"""Assemble, quantize and measure the music and tactile effects separately."""
from gesture import design
from groove import private
from acoustics import *
import gc

def true_peak(x):
    height=0.
    for start in range(0,len(x),SR*4):
        span=x[max(0,start-24):start+SR*4+24]
        y=sg.resample_poly(span,4,1,axis=0)
        height=max(height,mag(y))
    return height
def pcm(a):
    assert mag(a)<.992
    return (np.rint(a.astype('f8')*8388608.).astype('i4')<<8)
def stem(name,buf):
    sf.write(name+'.wav',buf,SR,subtype='PCM_24')
def print_meter(label,y,meter,peak=False):
    loud=meter.integrated_loudness(y)
    p=decibels(mag(y))
    tp=decibels(true_peak(y)) if peak else None
    print(label,f'{loud:.2f} LUFS, sample peak {p:.2f}',f'true {tp:.2f}' if peak else '',flush=True)
    return [float(loud),p,tp]
def cuts(stem,z,start,end,mono=False):
    buf=z[round(start*SR):round(end*SR)]
    private(stem,buf,False)
def certify(program,output='test/work-matches.json'):
    import sys
    sys.path.append(str(STUDIO/'scripts'))
    from stage import find_hit
    entries=readjson('test/hits.json')
    takes=np.load('test/hits.npz')
    out=[]
    for item in entries:
        f=item['frame']
        info=find_hit(program,takes[item['ref']],f/60.,item['hit_sample']/48000.)
        obj=dict(frame=f,action=item['action'],**info)
        out.append(obj)
    exportjson(output,out)
    print('timing',[(p['frame'],p['correlation'],p['delay_ms']) for p in out])
    print('inconclusive',[(p['frame'],p['evidence']) for p in out if p['evidence']!='match'])
    return out

def audition(mix,foley,tag):
    for j in range(4):cuts(f'{tag}-{j}',mix,j*12,min(45.,(j+1)*12))
    focus=[]
    for a,b in [(1.0,5.1),(10.7,12.4),(17.65,19.5),(24.17,27.0)]:
        s=foley[round(a*SR):round(b*SR)].copy()
        focus.append(fades(s,.036,.054))
    private('details-'+tag,np.concatenate(focus),False)
    phone=bus(bus(mono(mix),175.,'high',3),6260.,'low',2)
    first=[]
    for a,b in [(2.4,5.4),(17.25,18.86),(33.7,39.45)]:
        first.append(fades(phone[round(a*SR):round(b*SR)].copy(),.012,.045))
    private('phone-'+tag,np.concatenate(first),False)
def monitor(mix,what):
    textlog=subprocess.run(['ffmpeg','-hide_banner','-nostats','-threads','2','-i',str(what),
             '-filter_threads','1','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
    print(textlog.stderr.decode('utf-8','replace')[-420:])

def opening_detail(m):
    """Make room in the record's front image, leaving its kick and lateral air."""
    points=[
        # picture frame, shoulders (ms), flat half length (ms), attenuation (dB)
        (75,89,101,12,2.4),
        (185,95,141,358,1.8),
        (209,68,124,13,3.8),
        (319,127,148,18,1.6),
        (397,85,106,16,1.6),
        (426,122,144,177,.84),
        (552,103,114,11,1.3),
    ]
    n=SPF*608
    depth=np.zeros(n)
    for frame,attack,tail,flat,dip in points:
        start=SPF*frame-ms(flat)
        end=SPF*frame+ms(flat)
        a,b=start-ms(attack),end+ms(tail)
        x=np.arange(a,b)
        env=slew((x-a)/ms(attack))*slew((b-x)/ms(tail))*dip
        depth[a:b]=np.maximum(depth[a:b],env)
    # Symmetric band with its group delay removed. No chorus or pitch changes.
    filt=sg.firwin(113,[910.,8150.],fs=SR,pass_zero=False,window=('kaiser',7.55))
    center=sg.fftconvolve(mono(m[:n]),filt,mode='same')
    m[:n]+=(center*(db(-depth)-1.)).astype('f')[:,None]

def early_speaker(tag,z):
    def small(x):
        x=bus(bus(mono(x),265.,'high',3),6260.,'low',2)
        return x
    private('first-'+tag,small(z[:SR*10]),False)
    previous=Path('proof/design-01.m4a')
    if previous.exists():
        old=decode(previous)
        clips=[]
        for t in (75,209,319,552):
            begin=t*SPF-ms(740)
            end=t*SPF+ms(560)
            for master in (old,z):
                clips.append(fades(small(master[begin:end]),.012,.045))
        private('monitor-'+tag,np.concatenate(clips),False)

def settle(tag='mix1',fx_trim=.0,aim=-14.53,rewind='sweep',opening='weighted'):
    guard.budget(ROOT,10)
    song=music()
    m,edits=arrange(song,'C',rewind=rewind)
    exportjson('test/music-edits.json',edits)
    F=design(song,opening=opening)
    effects=F.finish()
    effects*=db(fx_trim)
    F.evidence()
    del F,song
    gc.collect()
    meter=pyln.Meter(48000)
    opening_detail(m)
    # Brief fixed dips are independent of playback dynamics.
    for f,span,dip in ((75.,116.,.94),(209.,88.,.76),(292.,117.,1.1),(319.,132.,.66),(415.,164.,.71),(696.,132.,.75),
                       (858.,69.,.56),(1439.,72.,.57),(1472.,77.,.89),(1542.,83.,.9),
                       (1597.,73.,.94),(1860.,51.,.74),(2100.,71.,.61),(2171.,62.,.52),(2310.,122.,.69)):
        n=ms(span)
        k=round(f*SPF)
        env=np.sin(np.linspace(.0,np.pi,2*n))**2
        m[k-n:k+n]*=db(-env[:,None]*dip)
    print_meter('effects',effects,meter)
    print_meter('music',m,meter)
    z=m+effects
    first=meter.integrated_loudness(z)
    gain=db(aim-first)
    tp=true_peak(z)
    if tp*gain>db(-2.0):
        gain=min(gain,db(-2.0)/tp)
    print('master correction',decibels(gain),'dB')
    m*=gain
    effects*=gain
    z=m+effects
    meters=dict(music=print_meter('finished music',m,meter),effects=print_meter('finished effects',effects,meter),
                master=print_meter('finished mix',z,meter,True))
    # No bus clipping or nonlinear processes follow the sum. The integer WAV
    # of the master is the exact sum of the two integer WAV stems.
    left=pcm(m)
    right=pcm(effects)
    total=left+right
    assert np.max(np.abs(total.astype('f8')/2147483648.-z))<2.1e-7
    stem('music',left);stem('effects',right);stem('mix',total)
    del left,right,total
    guard.budget(ROOT,10)
    audition(z,effects,tag)
    early_speaker(tag,z)
    label='proof/'+tag+'.m4a'
    subprocess.run(['ffmpeg','-y','-hide_banner','-v','error','-threads','2','-i','mix.wav','-filter_threads','1','-vn',
                    '-c:a','aac','-b:a','256k','-movflags','+faststart',label],check=True)
    enc=decode(label)
    print('AAC decoded frames',len(enc))
    meters['AAC']=print_meter('decoded draft',enc,meter,True)
    exportjson('test/meter-'+tag+'.json',meters)
    exportjson('test/score-mix.json',dict(tag=tag,rewind=rewind,opening=opening,
        master_trim_db=float(decibels(gain)),fx_trim_db=float(fx_trim),
        signature='Velocity-matched, zero-phase playback under the grip. Light on 285 signed columns excites the winder.'))
    monitor(z,label)
    report=certify(enc)
    assert readjson('cues.json')==[dict(frame=r['frame'],action=r['action']) for r in report]
    assert len(report)==24
    size()

if __name__=='__main__':settle(*(sys.argv[1:2] or ['mix1']),fx_trim=float(sys.argv[2]) if len(sys.argv)>2 else 0.)

