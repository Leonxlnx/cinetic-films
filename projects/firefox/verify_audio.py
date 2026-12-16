"""Compare unprocessed source snippets directly against the soundtrack clock."""
from mix import *
sys.path.insert(0,str(ROOT.parent.parent/'cinetic-studio'/'scripts'))
import stage
def stereo_raw(s):
    mono,hit=spot_raw(s)
    return np.repeat(mono[:,None],2,axis=1),hit
def fold_check(program):
    """Keep local listening excerpts and check the mono fold of each passage."""
    data=program[:2700*FS_PER_FRAME]
    assert data.shape==(FS*45,2)
    starts=(0,433,749,1128,1293,1722,1937,2114,2406,2616,2700)
    sections=[]
    for a,b in zip(starts,starts[1:]):
        window=data[a*FS_PER_FRAME:b*FS_PER_FRAME]
        mid=window.mean(axis=1)
        ratio=spect(mid)/max(1e-10,spect(window))
        sections.append(dict(first=a,last=b-1,stereo_rms_dbfs=round(log(spect(window)),2),
                             mono_rms_dbfs=round(log(spect(mid)),2),fold_db=round(log(ratio),3)))
    for i in range(0,45,8):
        wav(ROOT/'refs'/f'listen-final-{i}.wav',data[i*FS:(i+8)*FS],22050,1)
    dst=ROOT/'review'
    dst.mkdir(exist_ok=True)
    report={'method':'RMS of the mono average relative to the RMS over both decoded channels. Excludes AAC padding.',
            'sample_rate':FS,'duration_samples':len(data),'sections':sections,
            'start_2ms_peak_dbfs':pk(data[:96]),'end_2ms_peak_dbfs':pk(data[-96:])}
    (dst/'listening.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('Passage RMS loss on mono fold, dB',min(row['fold_db'] for row in sections),flush=True)
def examine(path,final=False,listen=True):
    path=ROOT/path
    program=decode(path)
    assert stage.RATE==FS
    direct=[]
    transformed=[]
    authored=[]
    for s in library():
        authored.append(dict(frame=s.f,action=s.action))
        if s.witness:
            assert s.speed==1 and not s.reverse
            clip,p=stereo_raw(s)
        else:
            clip,p=contact(s)
        result=stage.find_hit(program,clip,s.f/60,p/FS,.085)
        entry=dict(frame=s.f,action=s.action,**result)
        (direct if s.witness else transformed).append(entry)
    def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    destination=ROOT if final else ROOT/'cuts'
    save(destination/('cues.json' if final else path.stem+'-cues.json'),authored)
    save(destination/('matches.json' if final else path.stem+'-matches.json'),direct)
    save(ROOT/'cuts'/(path.stem+'-shaped.json'),transformed)
    if final and listen:fold_check(program)
    print(f'{len(direct)} untouched witnesses and {len(transformed)} separate edited hydrophone cues.')
    print('Direct source results',[(d['frame'],d['delay_ms'],d['correlation'],d['evidence']) for d in direct],flush=True)
    return direct
if __name__=='__main__':examine(sys.argv[1] if len(sys.argv)>1 else 'final.mp4','--final' in sys.argv)

