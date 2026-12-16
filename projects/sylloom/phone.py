"""Private AAC listening test and band-limited mono rehearsal.

The filtered audition is a listening aid, not a model of a particular
device. It leaves out low bass and top octave energy on purpose.
"""
from soundcheck import C, P, R, guard, sf, db, rms, np, signal, decode, contacts, technical, SPF, FRAMES, sm
from onsets import measure
from build import emit
import subprocess

def study():
    guard.budget(P,10)
    path=C/'audition-F2.m4a'
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-threads','1','-i',str(C/'program.wav'),
         '-map_metadata','-1','-af','asetpts=PTS-STARTPTS',
         '-c:a','aac','-profile:a','aac_low','-b:a','256k','-ar','48000','-ac','2',
         '-threads','1','-use_editlist','1',str(path)]
    subprocess.run(cmd,check=True)
    stereo=decode(path)[:SPF*FRAMES]
    mono=stereo.mean(1)
    limited=signal.sosfilt(signal.butter(2,[210,9300],fs=R,btype='bandpass',output='sos'),mono)
    assert np.isfinite(limited).all()
    gist=[]
    levels=[]
    roles=[(0,2,'Entry'),(15,19,'Kick assignment'),(22,26,'Clap assignment'),(29,32,'Swap'),
           (48,52,'First hold'),(61,65,'Substitution'),(72,73,'Loss'),(76,80,'Quiet bar'),
           (80,81,'First hit back'),(80,84,'Sounding bar'),(87.65,88.02,'Catch'),(88,90,'Release')]
    for a,b,name in roles:
        l=sm(a)
        r=sm(b)
        x=stereo[l:r]
        y=limited[l:r]
        values=[round(float(db(rms(v))),2)for v in [x,mono[l:r],y]]
        separate=round(float(db(np.max(np.abs(y)))),2)
        levels.append(dict(name=name,rms_dbfs=values,band_limited_peak_db=separate))
        print(f'{name:17s}',values,separate)
    for a,b in [(11.75,16.75),(21.75,25.4),(48,52.4),(70.75,84.75),(87,93.3)]:
        phrase=limited[sm(a):sm(b)].copy()
        phrase[:144]*=np.linspace(0,1,144)
        phrase[-720:]*=np.linspace(1,0,720)
        gist.extend([phrase,np.zeros(5400)])
    joins=signal.resample_poly(np.hstack(gist),1,2)
    sf.write(P/'study'/'mobile-check.wav',np.clip(joins,-1,1),24000)
    spec=dict(terms='Stereo, mono sum then 210 to 9300 Hz band-limited mono. RMS in dBFS.',
        meter=technical(stereo),attacks=measure(stereo,'audio-audition',False),
        source_match=contacts(stereo,False),levels=levels)
    emit(P/'proof'/'phone.json',spec)
    for k in ('meter','attacks','source_match'):print(k,spec[k])

if __name__=='__main__':study()
