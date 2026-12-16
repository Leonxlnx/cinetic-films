"""Production-only recovery test. Never add private media to the editable package."""
from pathlib import Path
import tempfile,hashlib,shutil,json,zipfile,sys,subprocess
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from PIL import Image

def sha(path):
    with open(path,'rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def run():
    base=(ROOT/'research').resolve()
    assert base.parent==ROOT and base.is_dir()
    budget(ROOT)
    archive=ROOT/'Two-Sides-Editable.zip'
    pathhash=sha(archive)
    with tempfile.TemporaryDirectory(prefix='restore-',dir=base) as scratch:
        temp=Path(scratch).resolve()
        assert temp.parent==base and temp.name.startswith('restore-')
        sub=temp/'projects'
        film=sub/'copilot'
        with zipfile.ZipFile(archive) as kit:
            assert kit.testzip() is None
            assert all((temp/item).resolve().is_relative_to(temp) for item in kit.namelist())
            kit.extractall(temp)
        def command(*args):
            subprocess.run([sys.executable,'-B',*args],cwd=temp,check=True)
        command('verify_delivery.py')
        receipt=json.loads((temp/'receipt.json').read_text('utf8'))
        assert receipt['delivery']['master_sha256']==sha(ROOT/'final.mp4')
        stock=json.loads((film/'source-inputs.json').read_text('utf8'))
        restored=[]
        for info in stock.values():
            for record in info['files']:
                local=(ROOT.parent/record['path']).resolve()
                target=(sub/record['path']).resolve()
                assert local.is_relative_to(ROOT.parent) and local.is_file()
                assert target.is_relative_to(sub) and not target.exists()
                assert sha(local)==record['sha256']
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(local,target)
                restored.append(record['path'])
        assert len(restored)==55
        command('projects/copilot/prepare.py','--check')
        command('projects/copilot/prepare.py')
        for label,expected in receipt['production_assets'].items():
            file=(sub/label).resolve()
            assert file.is_relative_to(sub) and sha(file)==expected,label
        shots=json.loads((ROOT/'parts/master-b/state.json').read_text('utf8'))['chunks']
        targets={int(k):v for shot in shots for k,v in shot['frame_hashes'].items()}
        checks={}
        for k in (924,1549,1592,2047,2610):
            budget(ROOT)
            command('projects/copilot/still.py',str(k),'--width','1920')
            path=film/'frames'/f'print-{k:04d}-1920.png'
            with Image.open(path) as plate:
                assert plate.size==(1920,1080)
                actual=hashlib.sha256(plate.convert('RGB').tobytes()).hexdigest()
            print('Camera',k,actual==targets[k],flush=True)
            assert actual==targets[k],k
            checks[k]=actual
        summary=dict(archive_sha256=pathhash,movie_sha256=receipt['delivery']['master_sha256'],
            original_inputs=len(restored),matching_assets=len(receipt['production_assets']),
            monitor_sha256=sha(film/'monitor.wav'),camera_hashes=checks)
        assert temp.parent==base and temp.name.startswith('restore-')
    assert not temp.exists()
    assert sha(archive)==pathhash
    (ROOT/'audit-b/restoration.json').write_text(json.dumps(summary,indent=2),'utf8')
    print(summary,flush=True)
if __name__=='__main__':run()
