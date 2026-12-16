"""Cursor · Make It Jump. Rebuild a picture recipe and verify its decoded result.
Run the named video tasks only through ../queue_run.py on the shared machine.
Without arguments this script validates the inputs and does not render.
"""
from common import *
import argparse,collections
import picture,decode,media,movie
from media import require
import numpy as np
from time import perf_counter

def inputs():
    import plan,foley
    guide=load('edit.json')
    require(guide==plan.EDITS,'Run plan.py to update edit.json')
    require(guide[0]['frame']==0 and guide[-1]['kind']=='brand',guide[-1])
    require(guide[-1]['readable']==movie.HELD,guide[-1])
    require(all(a['frame']<b['frame'] for a,b in zip(guide,guide[1:])),'edit order')
    annotations=load('details.json')
    require(10<=len(annotations)<=15,'detail count')
    require(all(isinstance(f,int) and 0<=f<movie.LENGTH and 0<=x<movie.W and 0<=y<movie.H
                for f,x,y in annotations),'detail sample')
    require(load('cues.json')==foley.cues(),'Rebuild the soundtrack')
    require(picture.metadata().startswith(picture.TITLE),'public title')
    require(read('credits.md').startswith('# '+picture.TITLE),'credit title')
    require(load('proofs/aac-check.json')['encoded']==media.digest(picture.AUDIO),'invalid score')
    require(Path('sound/mix.wav').is_file(),'score PCM')
    for s in picture.RECIPES.values():
        require(0<=s.bounds[0]<s.bounds[-1]<=movie.LENGTH,s.tag)
        require(all(a<b for a,b in s.chapters),s.chapters)
        require(s.width*9==s.height*16 and s.height%2==0,s.tag)
        require(decode.POSTER in range(s.bounds[0],s.bounds[-1]),decode.POSTER)
    return dict(basis=picture.basis(),score=media.digest(picture.AUDIO),beats=len(guide),
          film=picture.TITLE,cues=len(foley.cues()),details=len(annotations),poster=decode.POSTER)

def excerpt(seg):
    import mix,soundfile as sf
    from scipy import signal
    path=seg.target
    blob=media.ff('-err_detect','explode','-i',path,'-vn','-map','0:a:0','-ar',str(movie.RATE),
         '-ac','2','-threads','1','-f','f32le','pipe:1')
    y0=np.frombuffer(blob,'<f4').reshape(-1,2)
    num=seg.length*800
    require(num<=len(y0)<num+1024 and np.isfinite(y0).all(),('bad excerpt',len(y0)))
    y=y0[:num]
    stereo=mix.meter(y)
    mono=y.mean(axis=1)
    direct=mix.match_cues(y,start=seg.bounds[0]/movie.FPS)
    expected=[e for e in load('cues.json') if seg.bounds[0]<=e['frame']<seg.bounds[-1]]
    require([dict(frame=e['frame'],action=e['action']) for e in direct]==expected,'cue list')
    counts=dict(collections.Counter(e['evidence'] for e in direct))
    note=dict(segment=seg.bounds[::len(seg.bounds)-1],program_samples=num,
        stereo=stereo,mono=mix.meter(mono),direct=direct,
        summary=counts,decoded_extra_samples=len(y0)-num)
    save(seg.folder/'audio.json',note)
    sf.write(Path('proofs')/seg.tag/'listen.wav',signal.resample_poly(mono,1,2),24000,subtype='PCM_16')
    print(pulse(),seg.tag,stereo,'direct',counts,flush=True)
    return note

def dwell(seg,job):
    # The uncompressed CRC compares source geometry. The separate luma test
    # sees the same hold through inter-frame compression. Both are kept.
    cadence=load(seg.folder/'cadence.json')
    deltas=cadence['deltas']
    require(len(deltas)==seg.length-1,'cadence length')
    require([f for f,*_ in deltas]==list(range(seg.bounds[0]+1,seg.bounds[-1])),'cadence order')
    original=job['mux']['unbroken_source_holds']
    high=[k for k in deltas if k[1]>88.]
    tiny=[k[0] for k in deltas if k[2]<3]
    starts=[k for k in original if k[0]<movie.HELD]
    runs=sorted(starts,key=lambda x:x[0]-x[1])[:9]
    by_second=[]
    for lo in range(seg.bounds[0],seg.bounds[-1],movie.FPS):
        hi=min(lo+movie.FPS,seg.bounds[-1])
        slab=[x for f,d,x,m in deltas if lo<=f<hi]
        if not slab:continue
        fraction=float(np.median(slab))/(seg.width*seg.height)
        by_second.append([lo,hi,round(fraction,7),sum(x>0 for x in slab)])
    return dict(uncompressed_unique=job['mux']['unique_raw_checksums'],
          longest_before_end=runs,large_luminance_changes=high,
          near_fixed_luma_pairs_before_end=sum(k<movie.HELD for k in tiny),
          median_changed_area_per_second=by_second)

def verify(seg,job):
    require(job['key']==seg.key,'Picture changed since rendering')
    require(job['checksum']==media.digest(seg.target),'File changed since rendering')
    import isobmff
    index=isobmff.audit(seg.target,seg)
    save(seg.folder/'sample-tables.json',index)
    avc=index['tracks']['vide']
    require(job['mux']['sps'].lower()=='sha256:'+avc['config'],'decoder configuration')
    print(pulse(),seg.tag,len(avc['sync']),'IDRs',len(avc['sps']),'SPS',len(avc['pps']),'PPS',flush=True)
    checked=decode.inspect_stream(seg,seeks=True)
    cadence=dwell(seg,job)
    if seg.length==movie.LENGTH:
        import audio_print
        note=audio_print.inspect_audio(seg.target,seg.folder/'audio.json',
                     write_matches=seg.tag=='master',listen=True)
    else:note=excerpt(seg)
    require(checked['decoded_frames']==seg.length,checked['decoded_frames'])
    require(checked['file']==job['checksum'],'Media changed mid-check')
    require(len(checked['joins'])==len(seg.chapters),'join count')
    return dict(checked=now(),title=picture.TITLE,recipe=seg.tag,
        image=[seg.width,seg.height],fps=movie.FPS,seconds=seg.length/movie.FPS,
        frames=checked['decoded_frames'],strict_decode=checked['strict_decode'],
        file=checked['file'],poster=checked['poster'],hold=checked['hold'],
        joins=len(checked['joins']),random_access_frames=len(avc['sync']),vui=checked['vui'],nclx=job['mux']['nclx'],
        faststart=job['mux']['moov']<job['mux']['mdat'],cadence=cadence,
        height=checked.get('height'),audio={k:note[k] for k in ('stereo','mono','program_samples','summary')},
        direct_questions=[v for v in note['direct'] if v['evidence']!='match'])

def contacts():
    # The pressure proof also checks the timings and continuity of the
    # adjoining product states. This stays in the same gate as the proof.
    import clearance,invariants,mechanics,lastproof,poses
    print(pulse(),'geometry and pointer timing',flush=True)
    invariants.run()
    pulse()
    clearance.audit()
    media.command(['node.exe','exercise.js','--replay'])
    pulse()
    mechanics.run()
    lastproof.verify()
    print(pulse(),'contact studies',flush=True)
    poses.study('glide',width=428,phone=True,taps='timing')
    poses.study('letters',width=471,phone=False,taps='native')
    print(pulse(),'contact studies finished',flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('inputs',*picture.RECIPES),nargs='?',default='inputs')
    parser.add_argument('--contacts',action='store_true',help='Include geometry tests and two supplementary boards.')
    parser.add_argument('--verify-only',action='store_true',help='Repeat decode, evidence and board checks.')
    parser.add_argument('--inherit',action='store_true',help='Use the archived original where unchanged for the selected height revision.')
    options=parser.parse_args()
    if options.inherit and (options.task!='master' or options.verify_only):parser.error('Use --inherit only with master.')
    t0=perf_counter()
    if options.task!='inputs':gated()
    basis=inputs()
    print(pulse(),basis,flush=True)
    if options.task=='inputs':
        picture.describe()
        return
    seg=picture.RECIPES[options.task]
    if seg.tag=='master' and options.contacts and not options.verify_only:
        # Approval changes are mechanical. Run exact coverage, event,
        # type separation and rolling pointer checks before the final pipe.
        import clearance,invariants,sweep,sourcecheck
        sourcecheck.sources()
        invariants.run()
        clearance.audit()
        media.command(['node.exe','exercise.js','--replay'])
        stats=sweep.measure()
        save('proofs/sweep.json',stats)
        save('proofs/edge-error.json',sweep.compare(stats))
        pulse()
    job=load(seg.folder/'assembly.json') if options.verify_only else picture.produce(seg,options.inherit)
    report=verify(seg,job)
    if job.get('prior_edition'):
        import revision
        report['inheritance']=revision.bind(seg,job)
    report.update(checkout=basis,elapsed=round(perf_counter()-t0,2))
    save(seg.folder/'verified.json',report)
    print(pulse(),seg.tag,'finished',report['elapsed'],'s',report['file'],flush=True)
    print('Poster',report['poster']['frame'],report['poster']['jpeg'],flush=True)
    print('Longest source holds',report['cadence']['longest_before_end'],flush=True)
    if options.contacts and seg.tag!='master':contacts()
if __name__=='__main__':main()
