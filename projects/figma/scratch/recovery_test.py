"""Check exclusive shot ranges, resumption and changed-input rejection."""
from pathlib import Path
import tempfile,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from segments import *
def verify():
    with tempfile.TemporaryDirectory(dir=ROOT/'scratch') as path:
        root=Path(path); source=root/'old'; dest=root/'new'
        source.mkdir();dest.mkdir();(source/'witness').mkdir()
        settings={'source':'original','fps':60,'inputs':shared_inputs(),'chapters':ENDS}
        data={'settings':settings,'sections':[]}
        for first,end in zip([0,*ENDS],ENDS):
            name=f'frame-{first:04d}.mp4'
            # The retention function reads only the hash and frame ranges.
            # Build a synthetic fixture here. Check real video in checkpoint_probe.
            file=source/name
            file.write_bytes(str((first,end)).encode())
            (source/'witness'/f'{first:04d}.png').write_bytes(b'test')
            data['sections'].append(dict(first=first,frames=end-first,file=name,sha256=digest(file)))
        (source/'receipt.json').write_text(json.dumps(data))
        new={**settings,'source':'changed'}
        expected=set([0,*ENDS[:-1]])-{1478}
        for j in range(2):
            held=keep_sections(dest,source,new,1510,1575)
            assert set(held)==expected
            assert set(held.values())=={'original'}
            assert {int(p.stem) for p in (dest/'witness').glob('*.png')}==expected
            assert {int(p.stem[6:]) for p in dest.glob('*.mp4')}==expected
        print('Partial overlap, end-exclusive scope and resume passed.')
        changed={**new,'fps':30}
        try:keep_sections(dest,source,changed,1510,1575)
        except ValueError as e:print('Expected rejection',e)
        else:raise RuntimeError('Expected settings rejection')
        (source/'frame-0000.mp4').write_bytes(b'changed')
        try:keep_sections(dest,source,new,1510,1575)
        except ValueError as e:print('Expected rejection',e)
        else:raise RuntimeError('Expected digest rejection')
if __name__=='__main__':verify()
