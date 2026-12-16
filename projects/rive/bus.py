"""Print the stereo master through a measured AAC roundtrip at the intended bitrate."""
from mix import *
def roundtrip(y,name):
    write24(name,y)
    aac(M/(name+'.wav'),name)
    return pcm(M/(name+'.m4a'),FS,2)[:len(y)]
def repaired(y,decoded,limit=-1.60):
    # Gain rides are local to ringing found in the decoded waveform.
    top=oversampled_envelope(decoded)
    bad=top>g(limit)
    change=np.maximum(0,(db(top)-limit)+.78)*bad.astype('f')
    gain=ndimage.maximum_filter1d(change,J(.043)+1)
    for i in range(3):gain=ndimage.uniform_filter1d(gain,J(.010)+1)
    print('observed dBTP',float(db(np.max(top))),'positions',np.round(np.nonzero(bad)[0][:11]/FS,3),
          'affected %.3f %%'%(100*np.mean(gain>.001)),flush=True)
    stats=dict(peak=float(db(np.max(top))),gain_max=round(float(np.max(gain)),3),percent=float(np.mean(gain>.001)*100))
    return y*g(-gain)[:,None],stats
def print_bus(name='master',initial=-2.72):
    rows=designed()
    document(rows)
    mix=recipe(rows)
    printed,summary=normalize(mix,cap=initial)
    del mix
    steps=[]
    for i in range(5):
        guard.budget(D,10)
        pcmout=roundtrip(printed,name)
        corrected,status=repaired(printed,pcmout)
        steps.append(status)
        if status['peak']<=-1.49:break
        if i<4:printed=corrected
    summary.update(dict(encoder_audit=steps,printed=levels(printed)))
    save(N/f'{name}-source.json',summary)
    report=check(pcmout,rows,name)
    print(report,flush=True)
    listen(pcmout,name)
    print('TRUE',status['peak'],'LUFS',report['decoded']['lufs'],flush=True)
if __name__=='__main__':print_bus()
