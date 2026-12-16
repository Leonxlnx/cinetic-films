"""One-time preflight of the release camera, then the ordinary resumable print."""
from pathlib import Path
import sys,time,json,zipfile,hashlib,subprocess
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from masterplan import inputs,SETTINGS,CHAPTERS,LENGTH,save
from register_edge import ANCHOR,LOCK,TRAP

def proof():
    folder=ROOT/'research/lock'
    original=ROOT/'research/proof-recovery.zip'
    assert hashlib.sha256(original.read_bytes()).hexdigest()=='4de6054553ef84a2984d1d911c7d7bfc7a44fd080eb180b298274747b4ceb548'
    digest,files=inputs()
    with zipfile.ZipFile(original) as z:
        old=json.loads(z.read('receipt.json'))
        assert old['source_identity']=='ccde9e32659c26e1f8c65f144d6d55d81125044b6c963e6c02d65f0c4c3cdca4'
        assert old['camera_settings']==digest['settings']==SETTINGS
        assert old['chapters']==digest['schedule']==[list(s) for s in CHAPTERS]
        assert old['production_assets']==digest['assets']
        changes=[]
        for path in files:
            label='projects/'+path.relative_to(ROOT.parent).as_posix()
            blob=z.read(label)
            assert hashlib.sha256(blob).hexdigest()==old['files'][label]
            if path.read_bytes()==blob:continue
            if path.name!='press.vert':raise ValueError(('Unexpected change',label))
            old_text=blob.decode('utf8').replace('\r\n','\n')
            if path.read_text('utf8') not in [old_text.replace(ANCHOR,o) for o in (LOCK,TRAP)]:
                raise ValueError('The only expected correction is the registered edge.')
            changes.append(label)
    print('Compared',len(files),'authored files. Changes',changes,flush=True)
    identity=json.loads((folder/'identity.json').read_text('utf8'))
    if digest['hash']!=identity['source']:
        budget(ROOT)
        start=time.monotonic()
        subprocess.run([sys.executable,'-c','import lock_check; lock_check.run(128)'],cwd=ROOT,check=True)
        print('Refreshed camera after',round(time.monotonic()-start,1),'seconds',flush=True)
    current=json.loads((folder/'identity.json').read_text('utf8'))
    if current['source']!=digest['hash'] or inputs()[0]!=digest:raise ValueError('Source mismatch')
    assert current['cues']==167 and current['chapters']==17 and LENGTH==2616
    assert current['assets']['monitor.wav']==current['assets']['draft-a.wav']
    assert len(current['frame_hashes'])==76 and len(current['replay'])==15 and all(v for k,v in current['replay'])
    assert len(identity['frame_hashes'])==76
    differences=[int(k) for k,v in identity['frame_hashes'].items() if current['frame_hashes'][k]!=v]
    if any(k<2186 for k in differences):raise ValueError(('Unexpected camera difference',differences))
    save(folder/'printing.json',dict(archive=old['source_identity'],camera=digest['hash'],
        files_checked=len(files),changed_files=changes,changed_frames=differences))
    print('Ready',current['source'],'changed samples',differences,flush=True)

if __name__=='__main__':
    start=time.monotonic()
    proof()
    left=max(60,min(725,round(749-(time.monotonic()-start))))
    subprocess.run([sys.executable,str(ROOT/'master.py'),'--name','master-a','--seconds',str(left)],check=True)
