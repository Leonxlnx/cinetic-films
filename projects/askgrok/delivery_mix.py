"""Deterministic 48 kHz stereo mix. No picture or sequence output."""
from effects import *
from arrange import music as music_cut,CHOICES as ARRANGEMENTS
import subprocess as sp
import pyloudnorm as pyln
import hashlib
import re
import warnings
sys.path.insert(0,str(P.parents[1]/'cinetic-studio'/'scripts'))
import stage
METER=pyln.Meter(R)
PCM='PCM_24'
TARGET=-14.52
CEILING=-2.64

def loudness(y):
    return float(METER.integrated_loudness(y))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def peak_trace(y,unit=24):
    """Four-times oversampling. Retain the peak of each half millisecond."""
    steps=R*2
    tail=90
    blocks=[]
    for i in range(0,len(y),steps):
        j=min(len(y),i+steps)
        lo=max(0,i-tail)
        hi=min(len(y),j+tail)
        z=signal.resample_poly(y[lo:hi],4,1,axis=0,window=('kaiser',8.4))
        z=z[4*(i-lo):4*(j-lo)]
        pad=(-len(z))%(4*unit)
        if pad:z=np.pad(z,((0,pad),(0,0)))
        blocks.append(np.abs(z.reshape((-1,4*unit*2))).max(axis=1))
    return np.concatenate(blocks)

def scope(y):
    mid=(y[:,0]+y[:,1])*.5
    side=(y[:,0]-y[:,1])*.5
    p=peak_trace(y)
    return dict(frames=len(y),lufs=round(loudness(y),3),
       dBTP=round(dbsample(p.max()),3),rms=round(energy(y),3),
       side_to_mid=round(energy(side)-energy(mid),3),
       crest=round(dbsample(p.max())-energy(y),3))

def shave(y,target,ceiling):
    """
    Return a common, linear, time-dependent gain, identical on the two buses.
    Leave the signal untouched apart from the static gain when the peak margin
    already permits it. Use a look-ahead only where a genuine peak warrants one.
    """
    unit=24
    trace=peak_trace(y,unit)
    levels=20.*np.log10(np.maximum(trace.astype('float64'),1.e-9))
    goal=target-loudness(y)
    hist=[]
    env=np.ones(len(y),'float32')
    for _ in range(3):
        reduction=np.maximum(0.,levels+goal-ceiling)
        hist.append(dict(scalar=round(goal,4),max_correction=round(float(reduction.max()),4),
                       fraction_over=round(float(np.mean(reduction>0)),5)))
        if np.max(reduction)<.001:
            return np.full(len(y),float(gain(goal)),dtype='float32'),hist
        # Broaden isolated peaks in the control signal only. Shape pre- and post-roll separately.
        ahead=ndi.maximum_filter1d(reduction,size=20,origin=-5,mode='nearest')
        held=np.maximum(reduction,ahead)
        held=ndi.gaussian_filter1d(held,sigma=3.0,mode='nearest')
        release=1./(.032*R/unit)
        decay=math.exp(-release)
        for k in range(1,len(held)):
            held[k]=max(held[k],held[k-1]*decay)
        curve=np.maximum(held,reduction*.99)
        center=np.arange(len(curve))*unit+unit*.5
        delta=np.interp(np.arange(len(y)),center,curve).astype('float32')
        env=gain(goal-delta).astype('float32')
        err=target-loudness(y*env[:,None])
        if abs(err)<.026:break
        goal+=err
    return env,hist

def command(args,output=False):
    p=sp.run(['ffmpeg','-hide_banner','-nostdin','-threads','1','-filter_threads','1',*args],
             stdout=sp.PIPE,stderr=sp.PIPE)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace')[-1600:])
    if output:return p.stdout
    return p.stderr.decode('utf-8','replace')

def encode_audio(source,dest):
    command(['-loglevel','error','-i',str(source),'-map','0:a:0','-vn','-sn',
        '-map_metadata','-1','-ar',str(R),'-ac','2','-c:a','aac','-b:a','256k',
        '-movflags','+faststart','-threads','1','-y',str(dest)])

def decode_audio(path):
    raw=command(['-loglevel','error','-i',str(path),'-map','0:a:0','-vn','-sn',
      '-ar',str(R),'-ac','2','-f','f32le','pipe:1'],True)
    y=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
    if len(y)<N:raise ValueError((len(y),N))
    return y[:N],len(y)

def ffmeter(path):
    txt=command(['-nostats','-loglevel','info','-i',str(path),'-map','0:a:0','-vn','-sn',
        '-af','ebur128=peak=true:framelog=verbose','-f','null','-'])
    tail=txt.split('Summary:')[-1]
    result={}
    for key,label in (('I','integrated_LUFS'),('LRA','loudness_range'),('Peak','true_peak_dBFS')):
        match=re.search(key+r':\s*(-?\d+\.?\d*)',tail)
        if not match:raise ValueError(tail[-540:])
        result[label]=float(match.group(1))
    return result

def contact_results(y,tr):
    records=[]
    for ev in tr.sorted():
        flags=stage.find_hit(y,ev.clip.y,ev.frame/60.,ev.clip.attack/R)
        records.append(dict(frame=ev.frame,action=ev.action,**flags))
    return records

def write(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def notch(y,frame,down,before=.096,after=.18):
    i,j=duration(before),duration(after)
    k=frame*F
    a=max(0,k-i)
    b=min(len(y),k+j)
    s=np.arange(a-k,b-k)
    loc=s/np.where(s<0,i,j)
    y[a:b]*=gain(-down*np.cos(loc*math.pi*.5)**2)[:,None]

def smooth_master(music,effects):
    gain_curve,adj=shave(music+effects,TARGET,CEILING)
    m=np.asarray(music*gain_curve[:,None],dtype='float32')
    x=np.asarray(effects*gain_curve[:,None],dtype='float32')
    return m,x,adj

def make(version='A'):
    tr=whole_score()
    raw=music_cut(version)
    for k,depth,before,after in [(449,.6,.129,.15),(516,.5,.088,.12),
            (789,.7,.165,.22),(1125,.6,.108,.174),(1357,.45,.135,.102),
            (2044,.54,.088,.17),(2233,.48,.19,.133)]:
        notch(raw,k,depth,before,after)
    effects=tr.mix()
    m,x,adj=smooth_master(raw,effects)
    return m,x,adj,tr

def monitor(out,prefix='draft',version='A'):
    out.mkdir(exist_ok=True,parents=True)
    m,x,adj,tr=make(version)
    y=m+x
    if y.shape!=(N,2) or not np.isfinite(y).all():raise ValueError(y.shape)
    if np.max(np.abs(y))>1.:raise ValueError('headroom')
    print('Gain history',adj,flush=True)
    paths={k:out/(prefix+k+'.wav') for k in ('music','effects','master')}
    for key,wave in [('master',y),('music',m),('effects',x)]:sf.write(paths[key],wave,R,PCM)
    model={}
    model['gain']=adj
    model['music_version']=version
    model['mix']=scope(y)
    print('PCM',model['mix'],flush=True)
    model['levels']={'music_lufs':round(loudness(m),3),'effects_lufs':round(loudness(x),3)}
    model['sha256']={k:digest(f) for k,f in paths.items()}
    read=lambda key:sf.read(paths[key],dtype='float32')[0]
    diff=read('master')-read('music')-read('effects')
    model['residual']={'max':float(np.max(np.abs(diff))),'rms':float(np.sqrt(np.mean(diff*diff)))}
    model['stereo']=dict(correlation=float(np.corrcoef(y.T)[0,1]))
    aac=AUD/(prefix+'codec.m4a')
    encode_audio(paths['master'],aac)
    check,count=decode_audio(aac)
    model['codec']={'decoded_with_padding':count,'program_samples':len(check),
                    'analysis':ffmeter(aac),'file_sha256':digest(aac)}
    print('AAC',model['codec']['analysis'],'samples',count,flush=True)
    matches=contact_results(check,tr)
    cues=[dict(frame=ev.frame,action=ev.action) for ev in tr.sorted()]
    independent=contact_results(x,tr)
    print('Direct',sum(e['evidence']=='match' for e in matches),len(matches),
          'FX pass',sum(e['evidence']=='match' for e in independent),flush=True)
    print('NCC',[(e['frame'],e['correlation'],e['delay_ms'],e['evidence']) for e in matches])
    write(out/(prefix+'cues.json'),cues)
    write(AUD/(prefix+'model.json'),model)
    write(AUD/(prefix+'codec-matches.json'),matches)
    write(AUD/(prefix+'fx-matches.json'),independent)
    write(AUD/(prefix+'cuts.json'),[dict(beat=c.beat,bar=c.bar,seconds=c.beat*Q,
                         source=source_at(c.bar)/R,db=c.db,edge=c.edge,reason=c.reason)
                         for c in ARRANGEMENTS[version].cuts])
    fold=check.mean(axis=1)
    phone=band(fold,215.,5000.,3)
    sf.write(AUD/(prefix+'mono.wav'),fold,R,PCM)
    sf.write(AUD/(prefix+'phone.wav'),phone*.75/max(.02,np.max(np.abs(phone))),R,PCM)
    return model

if __name__=='__main__':
    guard.budget(P,10)
    if len(sys.argv)>1 and sys.argv[1]=='mix':
        monitor(P,'')
    else:monitor(AUD,'second-')
