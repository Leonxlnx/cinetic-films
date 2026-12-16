"""Follow the recording through the cuts via a continuous source decode.

The edit seeks into an MP3 twice. The screeners below instead read the file
from the beginning. They compare 320 ms from each beat with the audible mix
and report the best offset in the surrounding 100 ms. Silence and repeated
pitches are retained in the log and excluded from precise offset summaries.
"""
from pathlib import Path
import subprocess as sp,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import master,duo,sync
from space import *
from scipy.io import wavfile

def song():
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1',
         '-i',str(A/'ModernJazzSamba.mp3'),'-vn','-ac','1','-ar',str(RATE),'-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),'<f4')

def locate(sound,reference):
    width=round(.32*RATE)
    search=round(.1*RATE)
    output=[]
    for b in range(64):
        if b%12==0:guard.budget(C,10)
        pos=b+(0 if b<48 else 272 if b<56 else 276)
        target=round((FIRST+b*BEAT+.063)*RATE)
        source=round((FIRST+pos*BEAT+.063)*RATE)
        ref=reference[source:source+width].astype('d')
        level=duo.db(np.std(ref)) if len(ref) else -200.
        if len(ref)<width or level< -66.:
            output.append(dict(local=b,original=pos,evidence='tail'))
            continue
        block=sound[target-search:target+width+search]
        best,delay,other=sync.best(block,ref,search)
        category='match' if best>.32 and best-other>.054 else 'uncertain'
        output.append(dict(local=b,original=pos,source_rms_db=round(level,3),evidence=category,
                           correlation=round(best,5),competing=round(other,5),offset_ms=round(delay,4)))
    return output

def check(folder,review=False):
    if review:
        rate,wave=wavfile.read(master.checked_audio(folder),mmap=True)
        assert rate==RATE
    else:wave=sync.decode(ROOT/'final.mp4')
    reference=song()
    result=locate(wave.mean(axis=1,dtype='d'),reference)
    reports=[]
    for a,b in [(0,48),(48,56),(56,64)]:
        use=[r for r in result[a:b] if r['evidence']=='match']
        offsets=[r['offset_ms'] for r in use]
        row=dict(first=a,after=b,matched=len(offsets))
        if offsets:
            row.update(typical_ms=round(float(np.median(offsets)),4),
                       largest_ms=max(map(abs,offsets)))
        reports.append(row)
    slug='song-rehearsal' if review else 'song-print'
    master.write(folder/(slug+'.json'),dict(test=slug,track=master.sha(A/'ModernJazzSamba.mp3'),
            single_decode=True,spans=reports,beats=result))
    print('Continuous source comparison',reports,flush=True)
    return reports
if __name__=='__main__':check(C/'master','--rehearsal' in sys.argv)
