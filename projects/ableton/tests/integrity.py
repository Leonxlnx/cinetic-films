"""Verify the assembled stream against every decoded native picture piece.
The audio comparison uses the finished stereo waveform, independently of
the source-attack test in decoded.py. This also covers crossings with no click.
"""
from pathlib import Path
import sys,hashlib,argparse,json,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from paths import ROOT,C,guard,np
from mix import RATE,db,hp,secs
from clockwork import FPS,FRAMES
from rebuild import digests
from decoded import pcm
import soundfile as sf
from scipy import signal
from itertools import groupby

def combined_hash(rows):
    return hashlib.sha256('\n'.join(rows).encode()).hexdigest()

def pictures(movie,folder):
    reference=[]
    pieces=[]
    for i in range(1,len(master.CUTS)):
        guard.budget(ROOT)
        rec=master.checked_piece(folder,i,master.signature(i))
        frames=digests(master.names(folder,i)[0])
        assert rec['frames']==[len(reference),len(reference)+len(frames)]
        reference+=frames
        pieces.append(dict(part=i,frames=len(frames),frame_hash=combined_hash(frames)))
    actual=digests(movie)
    failures=[i for i,(a,b) in enumerate(zip(reference,actual)) if a!=b]
    if len(reference)!=len(actual) or len(actual)!=FRAMES or failures:
        raise ValueError(f'Native reference differs, counts {len(reference)}, {len(actual)}. First differences {failures[:8]}')
    holds=[]
    start=0
    for _,group in groupby(actual):
        n=sum(1 for _ in group)
        if n>1:holds.append([start,start+n-1])
        start+=n
    summary=dict(decoded=len(actual),verified=len(reference),changes=len(actual)-1-sum(b-a for a,b in holds),
                 frame_hash=combined_hash(actual),pieces=pieces,holds=holds)
    print('Decoded frame sequence verified against every source piece.',len(actual),flush=True)
    return summary

def cut_samples(before,after,frame):
    center=round(frame/FPS*RATE)
    duration=secs(.083)
    radius=secs(.012)
    x=before[center-duration:center+duration]
    y=after[center-duration-radius:center+duration+radius]
    f=sum(signal.correlate(y[:,k],x[:,k],mode='valid',method='fft') for k in (0,1))
    e=np.cumsum(np.pad(np.sum(y*y,axis=1),(1,0)),dtype='d')
    weights=np.sqrt(np.maximum(np.sum(x*x)*(e[len(x):]-e[:-len(x)]),1.e-16))
    corr=f/weights
    peak=int(np.argmax(corr));lag=peak-radius
    return dict(boundary=frame,offset_samples=lag,offset_ms=round(lag*1000./RATE,4),correlation=round(float(corr[peak]),6))

def rms(x):
    return round(float(db(np.sqrt(np.mean(x*x,dtype='d')))),3)

def sound(movie):
    before,rate=sf.read(master.checked_score(),dtype='float32')
    after=pcm(movie)
    assert rate==RATE and len(before)==800*FRAMES
    padding=len(after)-len(before)
    if not -48<=padding<=1024:raise ValueError(f'Unexpected raw decoder pad of {padding} samples')
    after=after[:len(before)]
    before=before[:len(after)]
    ref=hp(before,110.)
    stream=hp(after,110.)
    tests=[cut_samples(ref,stream,f) for f in master.CUTS[1:-1]]
    left=after[:,0];right=after[:,1]
    audio=dict(sample_rate=rate,authored_samples=800*FRAMES,raw_decoder_padding=padding,
               waveform_rms_error_dbfs=rms(after-before),joints=tests,
               L_rms=rms(left),R_rms=rms(right),mid_rms=rms(.5*(left+right)),
               side_rms=rms(.5*(left-right)),last_30ms_rms=rms(after[-secs(.03):]),
               stereo_correlation=round(float(np.corrcoef(left,right)[0,1]),5))
    print('PCM versus AAC at all picture joins.',[(q['boundary'],q['offset_samples'],q['correlation']) for q in tests],flush=True)
    return audio

def check(movie,label):
    folder=C/'master'
    current=json.loads((folder/'mux.json').read_text(encoding='utf8'))
    if master.sha(movie)!=current['sha256']:raise ValueError('This movie differs from the verified mux.')
    if master.signature()!=current['signature']:raise ValueError('Picture source changed.')
    if master.sha(master.checked_score())!=current['score']:raise ValueError('The music changed after assembly.')
    streams=master.check_video(movie,FRAMES,1920,True)
    result=dict(movie=movie.name,sha256=current['sha256'],streams=streams,
                maximum_pts_error_s=master.verify_pts(movie,FRAMES),
                picture=pictures(movie,folder),audio=sound(movie))
    (C/f'integrity-{label}.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    return result

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--movie',default='final.mp4')
    args.add_argument('--tag',default='final')
    opts=args.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',opts.tag):args.error('Use a short identifier')
    check(ROOT/opts.movie,opts.tag)

