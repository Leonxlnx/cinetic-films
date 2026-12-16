"""Independent decoded contact check. Follows the painted cell in the
composited movie and finds the recorded attacks directly in decoded audio.
Uses the actual chosen source, sample-accurate trims and local correlation.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mix import *
from interactive import gate_for,row_y,U0,DX
from collections import defaultdict

def pcm(path):
    cmd=['ffmpeg','-v','error','-threads','2','-i',str(path),'-map','0:a:0','-ac','2','-ar',str(RATE),'-threads','1','-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),'<f4').reshape(-1,2)
def isolate(mix,c):
    x=mix.sample(c['source'],c['speed'])
    if c['reverse']:x=x[::-1]
    src=secs(c['source_offset']/c['speed'])
    cutoff=src+c['length']
    y=x[src:cutoff].copy()
    fade(y,.00017)
    tail(y,min(.013,len(y)/RATE*.29))
    if c['highpass']:y=hp(y,c['highpass'])
    pan=c['pan']
    y*=np.sqrt(np.maximum(0.,np.array([1.-pan,1.+pan],'f')))
    return hp(y,28.)
def align(sound,c,mix):
    expected=round(c['beat']*T*RATE)
    index=expected-c['start_sample']
    y=isolate(mix,c)
    start=max(0,index-secs(.0018))
    # Keep one note out of the next subdivision's attack.
    stop=min(len(y),index+secs(.018))
    x=y[start:stop]
    left=c['start_sample']+start
    radius=secs(.014)
    ctx=sound[left-radius:left+len(x)+radius]
    # The upper mids carry the clearest attack in a finished low-end groove.
    freq=164 if 'Kick' in str(c['source']) else 1340
    x=hp(y[:stop],freq)[start:]
    ctx=hp(ctx,freq)
    corr=sum(signal.correlate(ctx[:,i],x[:,i],mode='valid',method='fft') for i in [0,1])
    energy=np.cumsum(np.pad((ctx*ctx).sum(1),(1,0)),dtype='d')
    weights=np.sqrt(np.maximum((x*x).sum()*(energy[len(x):]-energy[:-len(x)]),1.e-12))
    rr=corr/weights
    peak=int(np.argmax(rr))
    lag=peak-radius
    local=(rr[peak]-rr.mean())/(rr.std()+1.e-10)
    # A periodic source can have an attractive but non-unique match.
    # Record the best alternative outside the 1 ms local peak.
    outer=np.abs(np.arange(len(rr))-peak)>secs(.001)
    clearance=rr[peak]-np.max(rr[outer])
    return dict(beat=c['beat'],frame=c['frame'],role=c['role'],source=c['source'],
                shift_samples=lag,shift_ms=round(lag*1000./RATE,4),correlation=round(float(rr[peak]),4),
                clearance=round(float(clearance),4),z=round(float(local),2))
def audio_timing(path,recipe):
    mix=Mix();raw=pcm(path)
    cues=[]
    roles=['pointer down','switch contact','felt contact','four presses','trim detent','repeat selector',
           'mallet on first frame of compression','moving grains','mark']
    for i,c in enumerate(recipe['cues']):
        if i%50==0:guard.budget(ROOT)
        if c['role'].startswith('row ') or c['role'] in roles:
            cues.append(align(raw,c,mix))
    return cues

def expected_notes():
    out=defaultdict(list)
    for b,i,j,v in ACTIVATE:
        event=round(b*T*FPS)
        for f in range(event-3,event+5):
            out[f].append((b,i,j,event))
    return out
def video_switches(path):
    expected=expected_notes()
    active=defaultdict(list)
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    if not cap.isOpened():raise RuntimeError('Cannot decode '+str(path))
    img_scale=cap.get(cv.CAP_PROP_FRAME_WIDTH)/1920.
    assert abs(cap.get(cv.CAP_PROP_FPS)-FPS)<.01
    for f in range(max(expected)+1):
        if f%90==0:guard.budget(ROOT)
        if not cap.grab():raise RuntimeError(f'missing frame {f}')
        if f not in expected:continue
        ok,raw=cap.retrieve()
        if not ok:raise RuntimeError(f'undecodable frame {f}')
        gate=gate_for(f/(T*FPS))
        for b,i,j,event in expected[f]:
            # Test a patch inside the left half, clear of cursor and white border.
            x,y=gate.map((U0+j*DX-32,row_y(i)+6))
            x=round(x*img_scale);y=round(y*img_scale)
            n=max(1,round(img_scale*gate.z*9.))
            patch=raw[y-n:y+n+1,x-n:x+n+1].astype('f')
            intensity=np.mean(patch[:,:,2]-patch[:,:,0])
            lum=np.mean(patch[:,:,2])
            active[b,i,j,event].append((f,round(float(intensity),1),round(float(lum),1)))
    cap.release()
    result=[]
    for (b,i,j,f),values in active.items():
        first=next((k for k,chroma,lum in values if chroma>55. and lum>173.),None)
        result.append(dict(beat=b,row=NAMES[i],step=j+1,expected=f,decoded=first,
                           offset=None if first is None else first-f,samples=values))
    return result
def action_label(q):
    role=q['role'];b=q['beat']
    if role.startswith('row '):
        row,step,note=role.split(', ')
        label=NAMES[int(row.split()[-1])-1]
        name=f'{label}, {step}'
        if label=='Snare' and step=='step 13' and b>=46.9:
            name+=', '+note
        return name
    if role=='pointer down':
        for t,i,j,_ in ACTIVATE:
            if abs(b-t)<1.e-4:return f'Click {NAMES[i]}, step {j+1}'
        controls={CREATE:'Step Sequencer',TRIM[0]:'Steps',VEL[0]:'Velocity',
                  REPEAT_TAB:'Repeat',REPEAT[0]:'the second snare'}
        return 'Click '+controls.get(b,'the editor')
    if role=='trim detent':
        points=detents(TRIM,9)
        index=min(range(9),key=lambda j:abs(b-points[j]))
        return f'Steps drops to {15-index}'
    if role=='repeat selector':
        points=detents(REPEAT,3)
        index=min(range(3),key=lambda j:abs(b-points[j]))
        return f'Repeat reaches {2+index}'
    if role=='four presses':return f'Black key {1+round((b-55.)*16.)} presses down'
    return {'switch contact':'Kick key contact','felt contact':'Beater on the skin',
            'mallet on first frame of compression':'First drum hit','mark':'Bell at the logo',
            'moving grains':'Metal contact in the moving grains'}.get(role,role)

def matches(audio):
    # Confidence depends only on the signal. An unexpected lag still counts
    # if the attack is well identified. Keep uncertain offsets out of the player.
    rows=[]
    for q in audio:
        c=q['correlation']
        clearance=q['clearance']
        if c>.23 and (clearance>=.025 or c>.65):evidence='match'
        elif c>=.15 and clearance>=.012:evidence='weak'
        else:evidence='ambiguous'
        rows.append(dict(frame=q['frame'],action=action_label(q),delay_ms=q['shift_ms'] if evidence=='match' else None,
                         correlation=q['correlation'],evidence=evidence))
    return sorted(rows,key=lambda a:a['frame'])

def inspect(path,out):
    recipe=json.loads((ROOT/'cues.json').read_text(encoding='utf8'))
    result={'path':path.name,'audio':audio_timing(path,recipe),'cells':video_switches(path)}
    good=0
    for name in ['pointer down','row ','switch contact','felt contact','four presses','trim detent','repeat selector','mallet']:
        group=[q for q in result['audio'] if q['role'].startswith(name)]
        clear=[q for q in matches(group) if q['evidence']=='match']
        ok=[q for q in clear if abs(q['delay_ms'])<=.25]
        good+=len(ok)
        print(f'{name:17s} {len(ok):3d}/{len(group):3d} matched within 0.25 ms, {len(group)-len(clear)} inconclusive')
    core=sum(q['role'] not in ('moving grains','mark') for q in result['audio'])
    print(f'{good} of {core} programmed, pointer and mechanical cues located')
    flat=matches(result['audio'])
    name=out.with_name(out.name.replace('decoded','matches',1))
    if name==out:name=out.with_name('matches-'+out.name)
    name.write_text(json.dumps(flat,indent=2),encoding='utf8')
    for confidence in ('match','weak','ambiguous'):
        group=[q for q in flat if q['evidence']==confidence]
        print(confidence,len(group),'out of',len(flat),'including granular and bell cues')
    for cell in result['cells']:
        print(f'{cell["row"]:12s} step {cell["step"]:2d}, expected f{cell["expected"]}, first amber f{cell["decoded"]}')
    out.write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':
    inspect(ROOT/sys.argv[1],ROOT/sys.argv[2])

