"""Produce the selected freehand edition with the approved chapters.

Run via the single serial queue. This is a fixed release operation for this
specific selection. Use build.py for another edit or a full new raster.
"""
from pathlib import Path
import argparse, csv, hashlib, json, subprocess, sys
from build import (D, REPORT, CUTS, Stage, read, save, sha, setup, piece, mux,
                   confirm_video, shutter_summary, LENGTH, guard, now)
OLD=D/'earlier'
LOCKS={'master':'2cf9d22d5f573930173ddfa9b0fdff71b8952c3306b6698f3e00b7438a4d94e8',
       'preview':'bd76cff339617c3fa63f4a123cbb4ae5b1fa6552812bf54fd83f0237f3302f52'}
NEW={'signature.py':'4d8c7f9bb7e1bb97b74d250202f90b3f033f400e77d7656b1380514f5ffdc9ea',
     'shutter.py':'3e57d858af33bcc11a17c8286f2beb5f06cdcd487831907dc01f384cca72010e',
     'recall.py':'ee28c746a998954a06794809bb36a286f6a2a53c9eda5ede9a3393fe0dd05047'}
SNAPSHOT='9753942feb5a9c7988d75dd49b618362ffa6aa090a0e1f407accb7acf592ee59'
FILES=read(OLD/'snapshot.json')['project']

def archived(rel):
    p=OLD/rel
    assert sha(p)==FILES[rel]['sha256'],rel
    return p

def preserved(rel):
    assert sha(D/rel)==sha(archived(rel)),rel

def preflight():
    guard.budget(D,10)
    assert sha(OLD/'snapshot.json')==SNAPSHOT
    for name in ['poster.jpg','cache/score.wav','cache/score.m4a','cache/score-ledger.json',
                 'cache/score-hearing.json','cues.json','proof/blue.mp4']:
        preserved(name)
    old=read(archived('edit.json'))
    allowed={2133,2254,2295}
    edited=read(D/'edit.json')
    assert [r for r in edited if r['frame'] not in allowed]==old
    assert {r['frame'] for r in edited if r['kind']=='effect'}>=allowed
    assert all(r['kind']=='effect' for r in edited if r['frame'] in allowed)
    assert len(edited)==len(old)+len(allowed)
    assert 'blue cover' in (D/'public.txt').read_text('utf-8')
    assert 'editorial animation' in (D/'credits.md').read_text('utf-8')

def token_for(cut):
    key,notice=setup(cut)
    stem='cache/'+cut.name+'/inputs.json'
    old=read(archived(stem))
    assert old['sha256']==LOCKS[cut.name]
    before=old['dependencies']
    curr=read(D/stem)['dependencies']
    allowed=NEW|{'edition.py':sha(Path(__file__))}
    if cut.name=='preview':
        # The old workprint predated the paper-contact fix on the master.
        allowed['duet.py']=read(archived('cache/master/inputs.json'))['dependencies']['duet.py']
    changed={k:curr.get(k) for k in set(curr)|set(before) if curr.get(k)!=before.get(k)}
    print('Locked',cut.name,key,sorted(changed),flush=True)
    assert changed==allowed,changed
    return key,notice

def source_record(cut):
    r=read(archived('reports/'+cut.name+'-receipt.json'))
    assert sha(archived(cut.file))==r['sha256']
    return r

def rerender(cut,start):
    return start==2087 or (start==600 and cut.name=='preview')

def validate_piece(cut,item):
    name=item['file']
    path=cut.out/name
    assert item['inputs']==LOCKS[cut.name]
    assert read(path.with_suffix('.json'))==item
    for part in [path,path.with_suffix('.csv'),path.with_suffix('.json')]:
        preserved(part.relative_to(D).as_posix())
    assert sha(path)==item['sha256'] and sha(path.with_suffix('.csv'))==item['pulse_sha256']
    v=confirm_video(cut,path,item['frames'])
    assert v['extradata_hash']==item['avc']

def prepare(cut):
    old=source_record(cut)
    for (a,b),item in zip(zip(cut.points,cut.points[1:]),old['sections'],strict=True):
        assert (item['start'],item['end'])==(a,b)
        if not rerender(cut,a):validate_piece(cut,item)
    token,note=token_for(cut)
    return old,token,note

def ledger(path):
    with path.open(encoding='utf-8',newline='') as f:
        return {int(r['position']):r for r in csv.DictReader(f)}

def contiguous(points):
    out=[]
    for f in points:
        if not out or f!=out[-1][1]:out.append([f,f])
        out[-1][1]+=1
    return out

def compare_rasters(cut,sections):
    data={}
    changed=[]
    sample_changes=[]
    for row in sections:
        p=(cut.out/row['file']).with_suffix('.csv')
        new=ledger(p)
        prior=ledger(archived(p.relative_to(D).as_posix()))
        assert list(new)==list(prior)==list(range(row['start'],row['end']))
        data.update(new)
        for f,r in new.items():
            if prior[f]['source_crc32']!=r['source_crc32']:changed.append(f)
            if prior[f]['coverage_samples']!=r['coverage_samples']:sample_changes.append(f)
    assert list(data)==list(range(LENGTH))
    assert contiguous(sample_changes)==[[2178,2184],[2255,2264]],sample_changes
    expected=set(range(2133,2314))
    if cut.name=='preview':expected.update(range(629,760))
    unexpected=set(changed)-expected
    assert not unexpected,sorted(unexpected)
    assert set(range(2134,2314))<=set(changed),contiguous(changed)
    proof={}
    if cut.name=='preview':
        proof=ledger(archived('experiment/coverage.csv'))
        assert list(proof)==list(range(2048,2400))
        diff=[f for f,r in proof.items() if r['stroke_crc32']!=data[f]['source_crc32']]
        assert not diff,diff
    print(cut.name,'changed source ranges',contiguous(changed),'proof agreement',len(proof),flush=True)
    return dict(raw_frames=LENGTH,raw_unchanged=LENGTH-len(changed),
                raw_changed_ranges_exclusive=contiguous(changed),
                sample_changes_exclusive=contiguous(sample_changes),
                matched_accepted_540p_proof=len(proof),
                exposure_samples=sum(int(v['coverage_samples']) for v in data.values()))

def packets(path,stream):
    args=['ffprobe','-v','error','-select_streams',stream,'-show_packets',
          '-show_entries','packet=pts,dts,duration,flags,data_hash','-show_data_hash','sha256',
          '-of','json',str(path)]
    data=json.loads(subprocess.check_output(args))['packets']
    assert all(row['data_hash'].startswith('SHA256:') for row in data)
    return data

def packet_agreement(cut):
    sound=packets(cut.path,'a:0')
    assert sound==packets(OLD/cut.file,'a:0')
    old=packets(OLD/cut.file,'v:0')
    cur=packets(cut.path,'v:0')
    assert len(old)==len(cur)==LENGTH
    keep=set(f for a,b in zip(cut.points,cut.points[1:]) if not rerender(cut,a) for f in range(a,b))
    def select(data):return [r for r in data if r['pts']//1000 in keep]
    assert len(select(cur))==len(keep) and select(cur)==select(old)
    return dict(identical_aac_packets=len(sound),identical_inherited_avc_packets=len(keep),
                compared_fields=['encoded SHA-256','PTS','DTS','duration','flags'],
                inherited_ranges_exclusive=contiguous(sorted(keep)))

def produce(cut):
    old,token,notice=prepare(cut)
    stage=Stage(cut.width,True)
    sections=[]
    for prior in old['sections']:
        a,b=prior['start'],prior['end']
        if rerender(cut,a):sections.append(piece(cut,a,b,token,stage))
        else:sections.append(dict(prior,reused_from='earlier'))
    assert token_for(cut)==(token,notice)
    raster=compare_rasters(cut,sections)
    ready=mux(cut,sections,notice)
    return dict(previous_sha256=old['sha256'],sha256=ready['sha256'],bytes=ready['bytes'],
                previous_inputs=LOCKS[cut.name],inputs=token,rasters=raster,
                packets=packet_agreement(cut),
                active_render_seconds=round(sum(r['elapsed_s'] for r in sections if 'reused_from' not in r),3))

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('--plan',action='store_true')
    args=ap.parse_args()
    preflight()
    shutter_summary()
    if args.plan:
        for name in LOCKS:prepare(CUTS[name])
        print('Plan valid')
        return
    receipt=dict(start=now(),snapshot_sha256=SNAPSHOT,range_ends_exclusive=True)
    for name in LOCKS:
        receipt[name]=produce(CUTS[name])
        save(REPORT/'edition.json',receipt)
    preflight()
    for entry in ['check.py','readings.py','selection.py']:
        subprocess.run([sys.executable,'-B','-X','utf8',str(D/entry)],check=True)
    preflight()
    technical=read(REPORT/'technical.json')
    old=read(archived('reports/technical.json'))
    for field in ['poster','last_shot','audio_timing','aac_bitstream_sha256']:
        assert technical[field]==old[field],field
    receipt.update(verified=now(),poster_sha256=sha(D/'poster.jpg'),
                   audio_sha256=technical['aac_bitstream_sha256'],
                   metadata_sha256=sha(D/'public.txt'),review_sha256=sha(REPORT/'master'/'report.json'))
    save(REPORT/'edition.json',receipt)
    print('Verified',receipt['master']['sha256'],flush=True)

if __name__=='__main__':run()
