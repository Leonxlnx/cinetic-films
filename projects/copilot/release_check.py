"""Read the actual production receipts and assemble a local conformance note."""
from pathlib import Path
import hashlib,json,os,struct,shutil,sys,argparse
from collections import Counter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
CHECKS=ROOT/'audit-b'
STATE=ROOT/'parts/master-b'
MASTER=ROOT/'master-b.mp4'
OUT=ROOT/'final.mp4'

def read(path):
    return json.loads(path.read_text('utf8'))
def proof(name):
    return read(CHECKS/(name+'.json'))
def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def boxes(video):
    parts=[]
    size=video.stat().st_size
    with open(video,'rb') as f:
        while f.tell()<size:
            start=f.tell()
            n,tag=struct.unpack('>I4s',f.read(8))
            if n==1:n=struct.unpack('>Q',f.read(8))[0]
            if n==0:n=size-start
            assert 8<=n<=size-start
            f.seek(start+n)
            parts.append(dict(tag=tag.decode('latin1'),offset=start,size=n))
    names=[v['tag'] for v in parts]
    assert names.index('moov')<names.index('mdat')
    return parts

def inspect():
    budget(ROOT)
    data=read(STATE/'state.json')
    assert digest(STATE/'source.zip')==data['archive']
    stamp=read(ROOT/'research/lock/closed-print.json')
    assert data['render']['hash']==stamp['camera']
    version=digest(MASTER)
    report=proof('report')
    original=proof('continuity')
    joins=proof('camera-checks')
    proofed=read(ROOT/'research/lock/closed.json')
    checkpoint={k:v for ch in data['chunks'] for k,v in ch['frame_hashes'].items()}
    shared=proofed['frame_hashes'].keys()&checkpoint.keys()
    assert all(proofed['frame_hashes'][k]==checkpoint[k] for k in shared)
    assert version==data['output']['sha256']==joins['sha256']==original['master_sha256']
    assert joins['camera_matches']==joins['checks'] and joins['camera']==stamp['camera']
    assert original['aac_identical'] and not original['unexplained']
    assert not report['errors'] and report['dimensions']==[1920,1080]
    assert report['frames']==2616 and report['fps']==60 and abs(report['seconds']-43.6)<.00001
    clock=data['output']['clock']
    assert clock['frames']==2616 and clock['unexpected']==0
    assert clock['audio']['start_pts']==0 and clock['audio']['duration_ts']==2092800
    assert clock['video']['start_pts']==0
    sound=proof('source-correlation')
    assert sound['sha256_aac']==original['aac_master']
    assert sound['sample_rate']==48000 and sound['samples']==2092800
    assert -15.<=sound['integrated_lufs']<=-14. and sound['true_peak_dbtp']<=-1.2
    commands=read(ROOT/'cues.json')
    samples=proof('source-matches')
    assert len(samples)==len(commands)==167
    assert all((a['frame'],a['action'])==(b['frame'],b['action']) for a,b in zip(commands,samples))
    assert all((x['evidence']=='ambiguous')==(x['delay_ms'] is None) for x in samples)
    valid=[abs(x['delay_ms']) for x in samples if x['evidence']=='match']
    contacts=proof('contacts')
    mono=proof('phone-contact')
    assert len(contacts['events'])==28 and len(mono['events'])==17
    reading=proof('readback/reading')
    titles=proof('view/measurements')
    palette=proof('readback/palette')
    sections=proof('readback/sections')
    native=proof('native/edges')
    fast=proof('native/sample')
    holds=[dict(label=k['label'],width=k['width'],span=k['span_sec']) for k in sections['motion']]
    counts=sections['readings']
    hero=[r for r in counts if r['frame'] in (112,124,543,1718,1779,2047)]
    records=reading['details']
    minread=min(records,key=lambda e:e['contour_fit'])
    checks=proof('screening')
    timing=dict(total=len(samples),evidence=sound['counts'],
            strongest_100us=sum(1 for v in valid if v<=.1),farthest_clear_ms=max(valid,default=None),
            contacts=len(contacts['events']),largest_frame_difference=contacts['largest_frame_difference'],
            complete_mix_checks=len(mono['events']),
            transport_offset_samples=sorted({x['transport']['sample'] for x in mono['events']}),
            release=contacts['center_release'])
    close=[q['panel'] for q in titles['outer_seam'].values() if 'panel' in q]
    summary=dict(sha256=version,bytes=MASTER.stat().st_size,poster_sha256=digest(ROOT/'poster.jpg'),
        camera_sha256=stamp['camera'],schedule=stamp,faststart_boxes=boxes(MASTER),
        signal={k:report[k] for k in ['dimensions','fps','video_codec','seconds','frames','signal','audio']},
        timing=timing,
        screening=dict(same=checks['same'],compared=checks['compared'],unexplained=original['unexplained'],
            audio_same=original['aac_identical'],coded_audio_sha256=original['aac_master']),
        checks=dict(joins=joins['joins'],camera_matches=joins['camera_matches'],camera_checks=joins['checks'],
            independent_overlap=len(shared),retained=len(checkpoint),
            high_luma_mae=joins['high_luma_mae'],fast_edges=[(s['frame'],s['Final shutter']['mae']) for s in fast],
            mobile=len(records),minimum_correlation=minread,
            palette=len(palette['decoded']),lowest_palette_fit=min(abs(r['contour_r']) for r in palette['decoded']),
            smallest_margins=titles['closest_ltrb'],corners_after_settling=titles['checks_after_2358'],
            panel_samples=len(close),peak_thin_line=max(r['peak'] for r in close),
            print= native['printed_svg'],counts_tested=len(counts),
            midline_correct=sum(int(r['middle_agrees']) for r in counts),
            main_poses=len(hero),main_poses_correct=sum(int(r['middle_agrees']) for r in hero),
            reading_intervals_sec=holds))
    (CHECKS/'release.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),'utf8')
    return summary

def promote(summary):
    expected=summary['sha256']
    if OUT.exists():
        if digest(OUT)!=expected:raise FileExistsError(OUT)
        return
    temporary=ROOT/'copying.work'
    if temporary.exists():raise FileExistsError(temporary)
    budget(ROOT)
    with MASTER.open('rb') as src,temporary.open('xb') as dst:shutil.copyfileobj(src,dst)
    assert digest(temporary)==expected
    os.replace(temporary,OUT)
    assert digest(OUT)==expected
    print('Local master',OUT,expected,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--promote',action='store_true')
    promote_now=a.parse_args().promote
    result=inspect()
    print(json.dumps(result,indent=2))
    if promote_now:promote(result)
