"""Direct source matching and decoded soundtrack checks.

The reference for a musical position is its original recording, located on
the sample clock in timing.py. No reference is taken from the encoded mix.
The separate foley test rebuilds each isolated take from its source recipe.
"""
from music import *
from contacts import CUES,rows,write
from build import emit

def fixed_mono(y):
    return y.mean(1) if y.ndim==2 else y

def peak_db(y):
    return float(round(float(db(np.max(np.abs(y)))),3))

def lags(ref,y):
    # Zero-mean normalized stereo cross correlation at every possible delay.
    # Subtract each channel's own mean within the relevant reference window.
    ref=np.asarray(ref,np.float64); y=np.asarray(y,np.float64)
    if ref.ndim==1:ref=ref[:,None]
    if y.ndim==1:y=y[:,None]
    ref=ref-ref.mean(0)
    n=len(ref)
    def sums(x):
        z=np.vstack([np.zeros((1,x.shape[1])),np.cumsum(x,axis=0)])
        return z[n:]-z[:-n]
    energy=(sums(y*y)-sums(y)**2/n).sum(1)
    unit=np.sqrt(np.maximum(1e-14,energy*np.sum(ref*ref)))
    match=np.zeros(len(y)-n+1)
    for i in range(y.shape[1]):
        match+=signal.correlate(y[:,i],ref[:,i],mode='valid',method='fft')
    return np.clip(match/unit,-1,1)

def locate(decoded,wave,start,marker,frame,radius=70):
    center=round(start)
    margin=int(R*radius*.001)
    a=max(0,center-margin)
    b=min(len(decoded),center+len(wave)+margin)
    excerpt=decoded[a:b]
    raw=lags(wave,excerpt)
    # A separate high-frequency test distinguishes a harmonic near-repeat.
    x=signal.lfilter([1,-.92],[1],wave,axis=0)
    y=signal.lfilter([1,-.92],[1],excerpt,axis=0)
    consonant=lags(x[2:],y[2:])
    combined=.50*raw+.50*consonant
    best=int(np.argmax(combined))
    high=int(np.argmax(consonant))
    low=int(np.argmax(raw))
    margin2=round(.003*R)
    alternatives=combined.copy()
    alternatives[max(0,best-margin2):best+margin2+1]=-2
    second=float(alternatives.max())
    coeff=float(raw[best])
    gap=float(combined[best])-second
    alignment=a+best-center
    mark=a+best+marker
    evidence='match'
    if combined[best]<.25 or coeff<.23:evidence='weak'
    elif gap<.06 or abs(high-low)>.002*R:evidence='ambiguous'
    return dict(delay_ms=round((mark-frame*SPF)*1000/R,4),correlation=round(coeff,5),
                evidence=evidence,peak_margin=round(gap,5),alignment_samples=int(alignment),
                bright_correlation=round(float(consonant[best]),5),bright_raw_delta_samples=high-low,
                reference_samples=len(wave))

def source_attack(decoded,row):
    q=row['beat']
    clip=isolated(*row['recipe'])
    mono=np.max(abs(clip),axis=1)
    peak=int(np.argmax(mono))
    onset=int(np.argmax(mono>=mono.max()*.1))
    marker=peak if row['name']=='cloth'else onset
    # A 66 ms measurement isolates the grip just before the next note.
    # The longest event extends 76.8 ms to the next source downbeat.
    lo=max(0,marker-12*48)
    hi=min(len(clip),marker+54*48)
    reference=clip[lo:hi]
    result=locate(decoded,reference,row['start']+lo,marker-lo,row['attack_frame'])
    result.update(source=row['name'],beat=q,frame=row['attack_frame'],
                  landmark='own peak'if row['name']=='cloth'else 'first -20 dB point',
                  intended_onset_ms=round((row['start']+onset-row['attack_frame']*SPF)/48,3),
                  intended_peak_ms=round((row['start']+peak-row['attack_frame']*SPF)/48,3))
    return result

def contacts(decoded,save=True):
    edition=json.loads((C/'release-edit.json').read_text('utf-8'))['edition']
    fx=json.loads((C/'effects.json').read_text('utf-8'))
    accent_evidence=[source_attack(decoded,x)for x in fx]
    tape=source('designed')
    lines=[]; details=[]
    for primitive,cue in zip(CUES,rows()):
        q=primitive[0]
        if len(primitive)==2:
            index=source_at(q,edition)
            mark=sm(q)
            ref=tape[index:index+round(.094*R)]
            result=locate(decoded,ref,mark,0,cue['frame'])
            result.update(source='Designed',beat=q,frame=cue['frame'],
                          landmark='source beat',recording_sample=index,
                          intended_mark_ms=round((mark-cue['frame']*SPF)/48.,4))
        else:
            result=next(r for r in accent_evidence if r['beat']==q and r['source']==primitive[2])
        result=dict(result,action=cue['action'])
        details.append(result)
        row={**cue,**{k:result[k]for k in ('delay_ms','correlation','evidence')}}
        if row['evidence']!='match':row['delay_ms']=None
        lines.append(row)
    if save:
        def same(name,data):
            path=P/name
            return path.is_file()and json.loads(path.read_text('utf-8-sig'))==data
        if not same('cues.json',rows()):write()
        if not same('matches.json',lines):emit(P/'matches.json',lines)
        emit(P/'proof'/'source-alignment.json',dict(
            method='Original 94 ms stereo master landmarks on the measured 125 BPM edit grid. '
                   'Independent hand hits and cloth takes are checked from their source recipes. '
                   'A positive delay is late relative to the marked picture. 48 samples per ms.',
            classifier='Compare raw and high-passed normalized correlation within 70 ms. '
                  'Weak means under 0.23 raw or 0.25 combined. Ambiguous means another peak outside '
                  '3 ms is within 0.06, or raw and bright peaks differ by over 2 ms.',
            contacts=details,takes=accent_evidence))
    def summarize(data):
        eligible=[x for x in data if x['evidence']=='match']
        return dict(total=len(data),matches=len(eligible),weak=[x['frame']for x in data if x['evidence']=='weak'],
                    ambiguous=[x['frame']for x in data if x['evidence']=='ambiguous'],
                    worst_delay_ms=max(abs(x['delay_ms']) for x in eligible) if eligible else None,
                    max_alignment_samples=max(abs(x['alignment_samples']) for x in eligible) if eligible else None,
                    weakest_match=min(x['correlation'] for x in eligible) if eligible else None)
    return dict(primary=summarize(details),
                separate_takes=summarize(accent_evidence),
                separate_attacks=summarize([x for x in accent_evidence if x['source']!='cloth']))

def decode(path):
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-err_detect','explode',
        '-threads','1','-i',str(path),'-map','0:a:0','-vn','-ar',str(R),'-ac','2',
        '-threads','1','-f','f32le','pipe:1']
    return np.frombuffer(subprocess.check_output(cmd),dtype='<f4').reshape(-1,2)

def mono_report(x):
    mono=fixed_mono(x)
    return dict(peak_dbfs=peak_db(x),mono_peak_dbfs=peak_db(mono),
        mono_rms_dbfs=round(float(db(rms(mono))),3),
        LR_correlation=round(float(np.corrcoef(x.T)[0,1]),5))

def technical(x):
    meter=pyln.Meter(R)
    info=mono_report(x)
    info.update(LUFS=round(float(meter.integrated_loudness(x)),3),
                dBTP=round(float(true_peak(x)),3),
                mono_LUFS=round(float(meter.integrated_loudness(fixed_mono(x))),3),
                dBTP_mono=round(float(true_peak(fixed_mono(x))),3))
    return info

def excerpts(path,cut):
    data=decode(path)
    target=cut.frames*SPF
    if not target<=len(data)<=target+1024:raise ValueError((len(data),target))
    x=data[:target]
    assert np.isfinite(x).all()
    info=technical(x)
    info.update(audible_samples=target,decoded_padding_samples=len(data)-target)
    if cut.frames==FRAMES:
        silence=x[sm(76)+R//24:sm(80)-R//24]
        # Include the boundaries in a second measurement. An AAC decoder
        # can leave very quiet pre-echo next to the first returning hit.
        full=x[sm(76):sm(80)]
        with sf.SoundFile(C/'program.wav')as tape:
            tape.seek(sm(76))
            reference=tape.read(sm(80)-sm(76),dtype='float32')
        assert len(reference)==92160 and np.count_nonzero(reference)==0
        search=np.max(abs(x[sm(80)-R//10:sm(80)+R//10]),axis=1)
        rising=np.flatnonzero(search>dbv(-40))
        assert rising.size>0
        info['silent_measure']=dict(start_sample=sm(76),end_sample=sm(80),source_silent_samples=len(reference),
            seconds=round(len(full)/R,5),rms_dbfs=round(float(db(rms(full))),4),
            decoded_peak_dbfs=peak_db(full),
            first_return_over_minus40_ms=round((int(rising[0])-R//10)*1000/R,4))
        info.update(silent_interior_dbfs=peak_db(silence),return_dbfs=peak_db(x[sm(80):sm(80)+4800]),
                    final_80ms_dbfs=peak_db(x[-3840:]),first_4ms_dbfs=peak_db(x[:192]),
                    last_half_second_dbfs=peak_db(x[-24000:]))
        info['alignment']=contacts(x,cut.name=='final')
        from onsets import measure
        info['attacks']=measure(x,cut.name,False)
        assert info['silent_interior_dbfs']<-68 and info['return_dbfs']>-20
        assert -15<=info['LUFS']<=-14 and info['dBTP']<=-1.2,info
        # The audition copies remain private. All are reduced in band
        # and are always taken from the just-decoded export.
        sf.write(P/'study'/(cut.name+'-mono.wav'),signal.resample_poly(x.mean(1),1,3),16000)
        fore=x[sm(69):]
        sf.write(P/'study'/(cut.name+'-return.wav'),signal.resample_poly(fore,1,2,axis=0),24000)
    else:
        sf.write(P/'study'/(cut.name+'-stereo.wav'),signal.resample_poly(x,1,2,axis=0),24000)
    return info

if __name__=='__main__':
    guard.budget(P,10)
    if sys.argv[1:]!=['premaster']:raise SystemExit('Use premaster for a private audio-only check.')
    signal0=sf.read(C/'program.wav',dtype='float32')[0]
    print(contacts(signal0,False))
