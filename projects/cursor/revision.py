"""Reuse the unchanged chapters from the approved, local earlier edition.

Eligibility is intentionally narrow. Any other input, target or setting must
use build.py master without --inherit. Original per-chapter keys remain intact.
"""
from common import *
from media import *
import picture,movie
from dataclasses import asdict
import zlib,shutil

EARLY=Path('earlier')
OLD='a7435e9201290fb1913c287b7749ecf495c06e7ee2ffb4f5685be21f1d5d13d6'
OLD_KEY='6ae016e9a8cb68175656754254b259b147d004bf4888af9c62d7a170de821843'
NEW_KEY='cfb16cf939ba20a1517f07f332d607e80190d537c375f88e4c511bd6f49d8149'
TRIAL='8998d0d3a755b50b33728bbe8c04c5a6d33a4ae5b503d6ebb3e85a04a917e1b9'
CHANGED=(1020,1260)
def source(seg):
    gated()
    require(seg==picture.NATIVE and seg.key==NEW_KEY,'Use a complete rebuild for other versions')
    earlier=load(EARLY/seg.folder/'assembly.json')
    require(earlier['key']==OLD_KEY and earlier['checksum']['sha256']==OLD,'previous edition')
    require(earlier['recipe']==json.loads(json.dumps(asdict(seg))),'other settings')
    require(earlier['checksum']==digest(EARLY/seg.target),'earlier bytes')
    manifest={r['path']:r for r in load(EARLY/'archive.json')['files']}
    same=[]
    for p in (picture.SOURCE_FILES+picture.ASSETS+(picture.AUDIO,Path('sound/mix.wav'),Path('cues.json'))):
        n=p.as_posix()
        if n in ('taller.py','question.py','movie.py'):continue
        require(hashfile(p)==manifest[n]['sha']==hashfile(EARLY/p),n)
        same.append(n)
    # Check that the added import and scene delegation are limited to
    # the exact interval. The renderer otherwise uses the original code.
    old=read(EARLY/'movie.py')
    patch="""    if 1102<=f<=1214 and quality!='sharp':
        from taller import shutter_profile
        return shutter_profile(f,quality)
"""
    require(read('movie.py').replace(patch,'')==old,'other camera changes')
    old=read(EARLY/'question.py')
    new=read('question.py')
    keep=old[:old.index('def paired_read')]+old[old.index('def height_pair'):old.index('def next_edit')]
    keep+="""def next_edit(c,f):
    from taller import paired
    c.clear(color(BASE_EDITOR))
    paired(c,f)
"""
    keep+=old[old.index('HIGH_TRACK='):]
    require(keep==new and 'elif f<1260.:next_edit(c,f)' in new,'other timeline changes')
    prior=dict(movie=earlier['checksum'],prior_key=OLD_KEY,current_key=seg.key,changed=list(CHANGED),
               shared_inputs=same,chapters=[])
    cached={}
    for a,b in seg.chapters:
        if (a,b)==CHANGED:continue
        p=seg.chapter(a,b)
        stamp=p.with_suffix('.json')
        for q in (p,stamp):
            require(hashfile(EARLY/q)==manifest[q.as_posix()]['sha'],q)
            if not q.is_file():shutil.copy2(EARLY/q,q)
            require(hashfile(q)==manifest[q.as_posix()]['sha'],('archived and current parts differ',q))
        item=load(stamp)
        require(item['key']==OLD_KEY and item['digest']==digest(p),'part provenance')
        require((item['a'],item['b'])==(a,b) and len(item['raw_crc'])==b-a,'range mismatch')
        info=picture.headers(p,seg,b-a)
        require(item['extradata']==info['video']['extradata_hash'],'AVC headers')
        cached[(a,b)]=item
        prior['chapters'].append({'range':[a,b],'asset':item['digest']})
        pulse()
    require(len(cached)==8 and sum(b-a for a,b in cached)==2460,'planned inheritance')
    print(pulse(),len(cached),'original chapters eligible',flush=True)
    return prior,cached

def trial():
    """Compare every C-test frame of the affected scene before native encoding."""
    gated()
    trial=Path('experiment/rise-and-fall.mp4')
    require(hashfile(trial)==TRIAL,'different test cut')
    proof=load(trial.with_suffix('')/'part-0924-1308.json')
    cam=movie.Camera(1280,'proxy')
    count=0
    for f in range(*CHANGED):
        value='%08x'%zlib.crc32(picture.bytes_of(cam.photo(f)))
        require(value==proof['raw_crc'][f-proof['a']],('changed C-test position',f,value))
        count+=1
        if not count%60:pulse()
    print(pulse(),count,'camera poses agree with the selected scored comparison',flush=True)
    return dict(sample=digest(trial),first=CHANGED[0],end_exclusive=CHANGED[1],
            width=1280,height=720,positions_matching_source_crc=count)

def bind(seg,job):
    gated()
    prior=job['prior_edition']
    a,b=CHANGED
    p=seg.target
    require(digest(EARLY/p)==prior['movie'] and digest(p)==job['checksum'],'print changed')
    require(prior['movie']['sha256']==OLD,'prior version')
    old=packets(EARLY/p,'v',True)
    now=packets(p,'v',True)
    require(len(old)==len(now)==seg.length,'frame count')
    same=old[:a]+old[b:]
    inherited=now[:a]+now[b:]
    require(same==inherited and compare_packets(same,inherited),'non-target picture changes')
    audio=packets(EARLY/p,'a',True)
    printed=packets(p,'a',True)
    require(audio==printed and compare_packets(audio,printed),'different scoring or sync')
    require(digest(EARLY/'poster.jpg')==digest('poster.jpg'),'changed poster')
    previous=probe(EARLY/p)
    revised=probe(p)
    before=stream(previous,'video')
    after=stream(revised,'video')
    for key in ('profile','level','pix_fmt','time_base','color_space','color_range','color_primaries',
                'color_transfer','width','height','duration_ts','nb_frames','avg_frame_rate','start_pts'):
        require(before[key]==after[key],('video format',key))
    for prop in (previous,revised):
        require(prop['format']['tags']['title']==picture.TITLE,'missing title')
    require('editorial cutaway' in revised['format']['tags']['comment'],'cutaway missing')
    rows=load('edit.json')
    def reads(items):
        return [(t['line'],t['readable'],t['read_until']) for t in items if 'line' in t]
    require(reads(rows)==reads(load(EARLY/'edit.json')),'script or editorial duration changed')
    require(load('matches.json')==load(EARLY/'matches.json'),'different direct cue evidence')
    report=dict(approved=prior['movie'],revised=job['checksum'],changed_interval=CHANGED,
        chapters_preserved=len(prior['chapters']),unchanged_video_packets=len(same),
        same_packet_payloads_and_timestamps=True,original_aac_packets=len(audio),
        audio_packets_identical=True,poster_identical=True,words_and_read_windows_identical=True,
        unchanged_input_count=len(prior['shared_inputs']),trial=prior['trial'],cue_measurements_identical=True)
    save(seg.folder/'inheritance.json',report)
    print(pulse(),'inheritance checks passed',report,flush=True)
    return report
