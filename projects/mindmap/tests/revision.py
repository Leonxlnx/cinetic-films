"""Verify the small articulation change against both the proof and selected clip."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import master,sync,duo
from scipy.io import wavfile
from space import *
def verify(folder):
    source=C/'release'/'score.wav'
    signed=master.checked_audio(folder)
    if not source.exists():return
    old=master.read(C/'release'/'mix.json')
    assert old['sha256']==master.sha(source)
    sr,proof=wavfile.read(source,mmap=True)
    rate,new=wavfile.read(signed,mmap=True)
    assert rate==sr==RATE and new.shape==proof.shape
    impacted=(proof!=new).any(axis=1)
    # The pointer layer is tested independently against the signed
    # recording-free mix by tests/physical.py.
    for event in master.read(folder/'score.json').get('recorded_effects',[]):
        n=event['sample'];impacted[n:n+event['duration_samples']]=False
    changed=np.where(impacted)[0]
    start=round(duo.sec(29.813)*RATE)
    stop=round(duo.sec(30.118)*RATE)+int(.34*RATE)
    assert len(changed)>0 and changed[0]>=start-960 and changed[-1]<stop+960
    window=C/'voicings'/'leaf-2.wav'
    report=dict(review=old['sha256'],master=master.sha(signed),
                samples=int(len(changed)),first=int(changed[0]),last=int(changed[-1]),
                first_frame=int(changed[0]//800),last_frame=int(changed[-1]//800))
    if window.exists():
        rate,choice=wavfile.read(window)
        assert rate==RATE
        a=round(duo.sec(28.46)*RATE);b=round(duo.sec(31.52)*RATE)
        monitor=np.int16(np.clip(new[a:b],-1.,1.)*32767)
        assert monitor.shape==choice.shape and np.array_equal(monitor,choice)
        report.update(selected_clip=master.sha(window),comparison='Identical 16-bit listening excerpt')
    before=master.read(C/'release'/'score.json')
    after=master.read(folder/'score.json')
    assert before['shutters']==after['shutters']
    assert len(before['events'])==len(after['events'])
    for a,b in zip(before['events'],after['events']):
        assert all(a[k]==b[k] for k in ('frame','sample','name'))
    report.update(event_starts=len(after['events']),shutters=len(after['shutters']))
    master.write(folder/'revision.json',report)
    print('Revision measured',report,flush=True)
    return report
def collect(folder):
    folder.mkdir(exist_ok=True,parents=True)
    master.cue_audio(folder)
    sync.events(folder)
    verify(folder)
if __name__=='__main__':collect(C/'master')
