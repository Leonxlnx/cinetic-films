"""Continuity check for the studio's earlier 960 by 540 presentation.

The reference camera is sampled at its original gate and exposure count.
This check never writes a new 960 movie. The master has additional subframe
integration at native resolution, so compare those samples separately.
"""
from masterplan import *
from film import Film
import zipfile,gc

CORRECTIONS=[
    (831,1035,'Menu crop, shortcut alignment and physical Tab'),
    (1035,1318,'Mask the original token once the palette lifts'),
    (1319,1572,'Keep 23 inside the zoom and refine Tab clearance'),
    (1572,1780,'Turn both accepted digits into the first crease'),
    (1784,1974,'Keep the colored tips inside the gate during the opening'),
    (2064,2186,'Return swing framing'),
    (2186,2616,'Rear seams and residual paper tension')]
FIXED=['entry.py','editor.py','overture.py','divide.py','traverse.py','direction.glsl',
       'rhetoric.py','groove_bend.glsl','groove_light.glsl','scoreline.vert','scoreline.frag',
       'pleat.py','paper.py','geometry.py','needle.py','official.py']

def inspect():
    reference=ROOT/'research/draft-a'
    data=json.loads((reference/'study.json').read_text('utf8'))
    assert data['boundaries']==[list(s) for s in CHAPTERS]
    assert data['frames']==LENGTH and data['fps']==FPS
    assert (ROOT/'draft-a-cues.json').read_bytes()==(ROOT/'cues.json').read_bytes()
    checks={}
    for k,target in data['sha256'].items():
        file=reference/k if k=='design.zip' else ROOT/k
        checks[k]=file_hash(file)
        if checks[k]!=target:raise ValueError(('Reference changed',k))
    checks['monitor.wav']=file_hash(ROOT/'monitor.wav')
    assert checks['monitor.wav']==checks['draft-a.wav']
    lock=inputs()[0]
    with zipfile.ZipFile(reference/'design.zip') as archive:
        same=[k for k,d in lock['code'].items()
              if k in archive.namelist() and hashlib.sha256(archive.read(k)).hexdigest()==d]
        assert set(FIXED)<=set(same),sorted(set(FIXED)-set(same))
    return dict(reference=data,unchanged_sources=same,source=lock['hash'],assets=checks,
        chapters=len(CHAPTERS),cues=len(json.loads((ROOT/'cues.json').read_text('utf8'))))

def compare_first(folder,decision):
    lens=Film(decision['width'],decision['scale'],decision['edition'])
    frames=[]
    for label,expected in decision['reference'].items():
        budget(ROOT)
        k=int(label)
        scan=lens.frame(k,decision['samples'])
        actual=hashlib.sha256(scan).hexdigest()
        frames.append(dict(frame=k,expected=expected,actual=actual,same=expected==actual))
    changed=[x['frame'] for x in frames if not x['same']]
    save(folder/'screening.json',dict(compared=len(frames),same=len(frames)-len(changed),
                                     changed=changed,samples=frames))
    del lens
    gc.collect()

def check(file,folder):
    from audit_mix import digest
    saved=inspect()
    compare_first(folder,saved['reference'])
    study=json.loads((folder/'screening.json').read_text('utf8'))
    table=[]
    for row in study['samples']:
        slots=[note for i,j,note in CORRECTIONS if i<=row['frame']<j]
        table.append(dict(frame=row['frame'],identical=row['same'],areas=slots))
    unexplained=[row for row in table if not row['identical'] and not row['areas']]
    before=digest(ROOT/'draft-a.mp4')
    after=digest(file)
    earlier=saved.pop('reference')
    values=dict(**saved,screener_sha256=earlier['sha256']['draft-a.mp4'],
        master_sha256=file_hash(file),aac_screener=before,aac_master=after,aac_identical=before==after,
        samples=table,unexplained=unexplained,edits=CORRECTIONS,
        camera={k:earlier[k] for k in ('width','scale','fps','samples','edition')})
    save(folder/'continuity.json',values)
    print('Unchanged chapters and sound',values['chapters'],values['cues'],
          'same AAC',before==after,'unmapped changes',unexplained,flush=True)
    if unexplained:raise ValueError(unexplained)
    return values

if __name__=='__main__':
    data=inspect()
    print('Verified',data['source'],data['chapters'],data['cues'],data['unchanged_sources'],flush=True)
