"""Verify the approved press and release against the recording-free print.

The signed mix before this layer is local to the edit suite. If present,
apply the two source recordings to a copy and require exact equality to
the new 48 kHz print. In the AAC decode, subtracting the earlier PCM leaves
the recordings plus all codec residuals. The short matched-filter check
therefore estimates whether the quiet contacts survived the encode.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import master,sync,recorded
from space import *
from scipy.io import wavfile
import soundfile as sf

def reference(folder):
    old=C/'before-pointer'
    if not (old/'mix.json').is_file():return None
    locked=master.read(old/'mix.json')
    assert master.sha(old/'score.wav')==locked['sha256']
    assert master.sha(old/'score.json')==locked['log']
    before=master.read(old/'score.json')
    report=master.read(folder/'score.json')
    for key in ('events','shutters','edit','cuts','rate','samples','gain'):
        assert before[key]==report[key],key
    rate,prior=wavfile.read(old/'score.wav',mmap=True)
    hz,now=wavfile.read(master.checked_audio(folder),mmap=True)
    assert rate==hz==RATE and now.shape==prior.shape
    expected=prior.copy()
    items=recorded.apply(expected,before['events'])
    assert items==report['recorded_effects'] and len(items)==8
    assert np.array_equal(now,expected),'A change beyond the two source clips'
    covered=np.zeros(len(now),bool)
    for info in items:
        n=info['sample']
        covered[n:n+info['duration_samples']]=True
    changed=np.any(prior!=now,axis=1)
    assert not np.any(changed & ~covered)
    comparison=dict(prior=locked['sha256'],exact_sum=True,
        changed_stereo_samples=int(changed.sum()),
        unchanged_stereo_samples=int(len(changed)-changed.sum()),
        unchanged_primary_cues=len(before['events']),unchanged_shutters=len(before['shutters']))
    chosen=C/'choices'/'pair-a.wav'
    if chosen.is_file():
        clips,hz=sf.read(chosen,dtype='float32',always_2d=True)
        assert hz==RATE
        difference=[]
        for i,info in enumerate(items[::2]):
            n=info['sample']
            m=(4+i)*38784+14400
            e=np.max(abs(now[n:n+7200]-clips[m:m+7200]))
            difference.append(round(float(e)*32768.,5))
        assert max(difference)<1.001
        comparison.update(selected_group=2,comparison_unit='PCM16 steps',
                          max_error=difference,comparison_file=master.sha(chosen))
    return prior,now,items,comparison

def check(file,folder):
    result=reference(folder)
    if result is None:return dict(test='No recording-free local reference')
    before,now,items,comparison=result
    color=sync.decode(file)-before.astype('d')
    heard=color.mean(axis=1)
    rows=[]
    for info in items:
        n=info['sample'];limit=min(info['duration_samples'],round(.029*RATE))
        ref=(now[n:n+limit].astype('d')-before[n:n+limit]).mean(axis=1)
        strength,late,other=sync.search(heard,ref,n)
        position='clear' if strength>.33 and strength-other>.050 and abs(late)<.2 else 'uncertain'
        rows.append(dict(action=info['action'],gesture=info['gesture'],sample=n,
                         correlation=round(strength,6),delay_ms=round(late,4),
                         competitor=round(other,6),evidence=position))
    summary=dict(comparison,checked=len(rows),clear=sum(r['evidence']=='clear' for r in rows),
                 lowest_correlation=min(r['correlation'] for r in rows))
    master.write(folder/'recorded-print.json',dict(file=file.name,summary=summary,contacts=rows))
    print('Recorded interface sounds',summary,flush=True)
    return summary
if __name__=='__main__':check(ROOT/'final.mp4',C/'master')

