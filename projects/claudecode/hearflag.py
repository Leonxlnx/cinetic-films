"""Locate the music under the moving playhead using the player's own audio.

Fit a local path through the source samples on either side of the cursor.
The derivative may be negative and changing rapidly. Leave absolute position
unknown, then identify the best section of sample.wav by normalized correlation.
The two vocal pickups are searched across the whole five-bar song excerpt.
"""
from delivery import *
from clocking import position_at,LENGTH,BEAT,stamp
import soundcheck
import numpy as np
from scipy.signal import correlate,butter,sosfiltfilt
from scipy.interpolate import CubicSpline
from scipy.fft import set_workers
import soundfile as sf

PAIRS=(2063,2295)
MARKS=(1914,1946,1950,2014,2063,2098,2115,2127,2148,2171,2207,2211,2265,2295)

def mono(s):
    return s.astype('f8').mean(axis=1)

def relative_path(frame,samples,rate=SR):
    # The relative movement is interpolated from the actual displayed
    # positions on the sixtieths clock. Subtract the origin of the fit.
    knots=np.arange(frame-8,frame+9)
    position=np.array([position_at(f) for f in knots])
    curve=CubicSpline(knots,position)
    time=frame+samples*(FPS/rate)
    return (curve(time)-curve(frame))*(LENGTH*BEAT*rate),curve(frame,1)*LENGTH*BEAT*FPS

def scatter(index,weight,n):
    return np.bincount(index,weight,minlength=n)

def compare(reference,observed,offset,start,stop):
    """For every integral origin s, compare observed[i] to the source
    interpolated at s + offset[i]. This can include a reversal of direction.

    Gather the weights of each source sample before correlation so the trial
    search requires memory linear in the two signals and no offset matrix.
    """
    raw=np.floor(offset).astype(np.int32)
    lo=int(raw.min())
    hi=int(raw.max())+1
    n=hi-lo+1
    f=offset-raw
    k=raw-lo
    q=1.-f
    z=observed-observed.mean()
    assert start+lo>=0 and stop+hi<=len(reference)
    bank=reference[start+lo:stop+hi]
    def dot(left,right):return correlate(left,right,mode='valid',method='fft')
    value=dot(bank,scatter(k,q*z,n)+scatter(k+1,f*z,n))
    mean=dot(bank,scatter(k,q,n)+scatter(k+1,f,n))
    squares=dot(bank**2,scatter(k,q*q,n)+scatter(k+1,f*f,n))
    adjacent=dot(bank[:-1]*bank[1:],scatter(k,2.*f*q,n-1))
    norm=squares+adjacent-mean*mean/len(z)
    energy=(z*z).sum()
    assert len(norm)==stop-start
    return value/np.sqrt(np.maximum(1.e-14,norm*energy))

def actual(clip,source,frame,display=None):
    whole=frame in PAIRS
    half=round((.084 if whole else .047)*SR)
    samples=np.arange(-half,half)
    hear=source[frame*SPF+samples]
    move,speed=relative_path(frame,samples)
    # The quantity predicted by the planned mark. It is withheld from the
    # search of the two vocal landmarks.
    planned=position_at(frame)*len(clip)
    start,stop=-math.floor(move.min()),len(clip)-math.floor(move.max())-1
    if not whole:
        window=round(.188*SR)
        start=max(round(planned)-window,start)
        stop=min(round(planned)+window,stop)
    curve=compare(clip,hear,move,start,stop)
    i=int(np.argmax(curve))
    peak=float(curve[i])
    source_index=i+start
    # Exclude +/- 30 ms of the same sonic event when rating alternatives.
    margin=round(.030*SR)
    rival=max(np.max(curve[:max(0,i-margin)],initial=-1.),
              np.max(curve[i+margin+1:],initial=-1.))
    found_clock=source_index/len(clip)*LENGTH*BEAT
    item=dict(frame=int(frame),window='all' if whole else 'local',speed=round(float(speed),3),
        heard_sample=int(source_index),heard_stamp=stamp(found_clock),rho=round(peak,5),
        rival=round(float(rival),5),planned_sample=round(float(planned),2),
        delta_ms_on_record=round(float(source_index-planned)*1000./SR,4))
    if display is not None and display.get('observed') is not None:
        along=float(display['ms_along_ruler'])
        actual=planned+along*SR/1000.
        item.update(measured_sample=round(actual,2),measured_stamp=display['clock'],
                    acoustic_minus_visual_ms=round((source_index-actual)*1000./SR,4))
    return item

def validate_algorithm():
    # Compare the FFT implementation with direct sample interpolation at a few
    # proposed origins, including an interval with a true change of direction.
    r=np.random.default_rng(998)
    clip=r.normal(size=2358)
    base=np.arange(-128,128)
    u=75.*np.cos(base*.02)-32.3
    heard=np.interp(1108.+u,np.arange(len(clip)),clip)
    scores=compare(clip,heard,u,262,1905)
    assert np.argmax(scores)+262==1108
    for s in (273,902,1097,1108,1296):
        candidate=np.interp(s+u,np.arange(len(clip)),clip)
        direct=np.corrcoef(heard,candidate)[0,1]
        assert abs(float(direct)-scores[s-262])<1.e-7

def run(tag='monitor',sound=None,display=None):
    guard.budget(ROOT,10)
    validate_algorithm()
    wav,rate=sf.read('wave/sample.wav',dtype='float32')
    assert abs(len(wav)-LENGTH*BEAT*SR)<1.1 and rate==SR
    clip=mono(wav)
    if sound is not None:scene=mono(sound)
    elif tag=='music':scene=mono(sf.read('music.wav',dtype='float32')[0])
    elif tag=='monitor':scene=mono(soundcheck.recover(ENCODED_SCORE)[:SAMPLES])
    else:scene=mono(soundcheck.recover(BY_NAME[tag].output)[:SAMPLES])
    assert len(scene)==SAMPLES
    if display is None:
        path=Path('test/'+tag+'-tab.json') if tag not in ('music','monitor') else Path('test/pickup-01.json')
        display=readjson(path)['readings'] if path.exists() else []
    latest={row['frame']:row for row in display}
    data=[]
    pickup_detail=[]
    with set_workers(1):
        for f in MARKS:
            item=actual(clip,scene,f,latest.get(f))
            data.append(item)
            if sound is None:
                print(f,item['heard_stamp'],'speed',item['speed'],'similarity',item['rho'],
                     'next',item['rival'],'plan',item['delta_ms_on_record'],
                     'visual',item.get('acoustic_minus_visual_ms'),flush=True)
        # A repeated bass figure can create secondary matches. Search again
        # with just the middle and upper bands that carry the vocal attack.
        # Zero phase, same frequencies in both files, normal-speed sections.
        sos=butter(3,[440.,6800.],fs=SR,output='sos',btype='bandpass')
        consonants=sosfiltfilt(sos,clip)
        played=sosfiltfilt(sos,scene)
        for f in PAIRS:
            isolated=actual(consonants,played,f,latest.get(f))
            pickup_detail.append(isolated)
            print('Upper-band pickup',f,isolated['heard_stamp'],isolated['rho'],
                  isolated['rival'],isolated.get('acoustic_minus_visual_ms'),flush=True)
    offsets=[abs(item['delta_ms_on_record']) for item in data]
    evidence=[item for item in data if item['frame'] in PAIRS]
    known=[abs(item['acoustic_minus_visual_ms']) for item in data if 'acoustic_minus_visual_ms' in item]
    report=dict(method='Two full searches, local searches within 188 ms of other positions, interpolated signed motion',
        unit='Times measure distance along the record, including during reverse motion',
        source_samples=len(clip),landmarks=evidence,highest_deviation_ms=max(offsets),
        measured_deviation_ms=max(known) if known else None,
        lowest_similarity=min(item['rho'] for item in data),
        all_same_pickup=all(row['heard_stamp']=='00:04.83' for row in evidence+pickup_detail),
        vocal_band=pickup_detail,
        evidence=data)
    exportjson('test/'+tag+'-heard.json',report)
    guard.budget(ROOT,10)
    return report

if __name__=='__main__':run(*sys.argv[1:])
