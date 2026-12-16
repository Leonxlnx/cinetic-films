"""Single-pass native release of Night Swim. Run through the workspace queue."""
from common import *
import render,edition,picture,verify_master as check,listening,recap
import soundfile as sf
import subprocess as sp
class Release(render.Budget):
    def __init__(self):super().__init__(1920,'native')
    def times(self,f,fast,cuts):
        if fast<=1 or f in cuts:return (float(f),)
        count,width=picture.exposure(f,fast)
        # Keep individual exposures close enough to resolve strokes without
        # separate ghost edges. The number of output frames is always 2700.
        n=4 if count>=17 else 3 if count>=12 else 2 if count>=7 else 1
        if n==1:return (float(f),)
        shutter=width*n/count
        return tuple(f+shutter*((i+.5)/n-.5) for i in range(n))
def stills(path):
    out=H/'review'/'native';out.mkdir(exist_ok=True,parents=True)
    for f in [1834,2398]:
        vf='scale=iw:ih:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24'
        buf=sp.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1',
            '-ss',f'{(f-.25)/60.:.9f}','-i',str(path),'-map','0:v:0','-frames:v','1','-an','-sn',
            '-vf',vf,'-pix_fmt','bgr24','-f','rawvideo','pipe:1'])
        bgr=np.frombuffer(buf,'uint8').reshape(1080,1920,3)
        check.jpg(out/f'poster-{f:04}.jpg',bgr)
        if f==2398:check.jpg(H/'poster.jpg',bgr)
    (H/'review/points.json').write_text(json.dumps(check.POINTS))
    return dict(frame=2398,bytes=(H/'poster.jpg').stat().st_size,sha256=render.digest(H/'poster.jpg'),points=check.POINTS)
def commit(path,painted):
    record=check.describe(path)
    record['temporal_samples']=painted
    record['film']='final.mp4'
    levels=listening.loud(listening.read_audio(path))
    check.need(-15<=levels['input_i']<=-14 and levels['input_tp']<=-1.2,'Encoded levels',levels)
    record['meter']=levels
    record['poster']=stills(path)
    recap.sheet()
    taps,tracks=recap.evidence(path)
    record['evidence']={n:{k:sum(m['evidence']==k for m in event) for k in ('match','weak','ambiguous')} for n,event in [('contacts',taps),('music',tracks)]}
    if path!=H/'final.mp4':path.replace(H/'final.mp4')
    (H/'verification.json').write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf-8')
    print('FINAL',record['bytes'],record['sha256'],levels,flush=True)
def main(use_frozen=False):
    guard.budget(H,11)
    edition.verify_sources()
    (H/'review').mkdir(exist_ok=True)
    edition.CACHE.mkdir(exist_ok=True,parents=True)
    track=H/'review/mix.wav'
    if not use_frozen:
        edition.assets()
        edition.score()
    info=sf.info(track)
    assert info.channels==2 and info.samplerate==48000 and info.frames==45*48000
    meta={'title':edition.MP4_TITLE,'album':'Independent motion study','composer':'KV',
          'comment':(H/'public.txt').read_text(encoding='utf-8').strip()}
    path=edition.CACHE/'night-swim.mp4'
    exposure=Release()
    render.render('film',path,exposure,0,2700,track,15.4,'veryfast',metadata=meta)
    commit(path,exposure.painted)
if __name__=='__main__':main('--frozen' in sys.argv)
