"""Resolve the 540p review's original inputs without replacing current work."""
import reels as r
from reels import D
def verify():
    folder=D/'prev';old=D/'revision/lineup-B'
    report=r.read(folder/'lineup-B.json')
    mix=report['mix']
    files={}
    for section in [*report['sequence'],mix['inputs']]:
        for name,expected in section.items():
            if name in files and files[name]!=expected:raise ValueError('Two versions of '+name)
            files[name]=expected
    required={
        'screen.py':report['script'],
        'prev/'+report['file']:report['sha256'],
        'out/'+mix['file']:mix['sha256'],
        'out/'+mix['cues']:mix['cues_sha256'],
        'prev/lineup-B-cues.json':mix['cues_sha256'],
        'sources.json':r.read(folder/'lineup-B-checks.json')['source_receipt']}
    assigned={}
    for key,expected in {**files,**required}.items():
        found=None
        for base in (D,old):
            p=base/key
            if p.is_file() and r.digest(p)==expected:
                found='revision/lineup-B/'+key if base==old else key
                break
        if not found:raise FileNotFoundError('Review input does not match the recorded version. '+key)
        assigned[key]=dict(path=found,sha256=expected)
    idx=r.read(old/'out/score-index.json')
    path=D/'out'/idx['receipt']
    if r.digest(path)!=idx['sha256'] or r.read(path)!=mix:raise ValueError('Previous soundtrack receipt changed.')
    changes=sorted(k for k in files if assigned[k]['path'].startswith('revision/'))
    return dict(preview=report['file'],recorded_inputs=len(files),separate_versions=changes,
                old_score_index='revision/lineup-B/out/score-index.json',inputs=assigned)
if __name__=='__main__':
    data=verify()
    print(data['recorded_inputs'],'picture and score inputs recovered.')
    print('Previous versions held separately',data['separate_versions'])

