"""Rebuild only the two phone chapters; retain immutable, verified frames elsewhere."""
from finish import (ROOT,V,NAMES,output_folder,audit_section,call,digest,write_json,guard,utc)
from pathlib import Path
import os,json,argparse,sys,shutil,subprocess
CHANGED=('activity','play')
def audio_digest(path):
    out=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(path),'-vn',
          '-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-'])
    return out.decode('ascii').strip().split('=')[-1]
def share_untouched(source,key):
    if source==key:raise ValueError('Use a new build name')
    old=output_folder(source)
    new=output_folder(key)
    for name in NAMES:
        if name in CHANGED:continue
        guard.budget(ROOT)
        record=audit_section(old,name)
        for suffix in ('.mp4','.json','-proof.json','-times.json'):
            before=old/(name+suffix)
            after=new/(name+suffix)
            if after.exists():
                if digest(after)!=digest(before):raise FileExistsError(after)
            elif suffix=='.mp4':
                try:os.link(before,after)
                except OSError:shutil.copy2(before,after)
            else:shutil.copy2(before,after)
        print(name,record['stream_sha256'],'reused',flush=True)
def compare(source,key):
    a=V/f'strava-{source}.mp4'
    b=V/f'strava-{key}.mp4'
    names=[V/(p.stem+'-receipt.json') for p in (a,b)]
    old,new=[json.loads(n.read_text('utf8')) for n in names]
    modified=[name for name in NAMES if old['chapters'][name]['stream_sha256']!=new['chapters'][name]['stream_sha256']]
    if modified!=list(CHANGED):raise ValueError(modified)
    before=old['chapters']['activity']['inputs']
    after=new['chapters']['activity']['inputs']
    changed={}
    for group in before:
        changed[group]=sorted(name for name in set(before[group])|set(after[group]) if before[group].get(name)!=after[group].get(name))
    if changed['assets'] or set(changed['picture_code'])!={'art.py','device.py','device.glsl'}:raise ValueError(changed)
    aa=audio_digest(a)
    if aa!=audio_digest(b):raise ValueError('Unexpected mix change')
    rows=[dict(section=name,first=new['chapters'][name]['start'],last=new['chapters'][name]['stop']-1,
            modified=name in modified,stream_sha256=new['chapters'][name]['stream_sha256']) for name in NAMES]
    out=dict(previous=a.name,updated=b.name,time=utc(),chapters=rows,modified=modified,changed=changed,aac_packet_sha256=aa)
    write_json(V/(b.stem+'-revision.json'),out)
    print('Changed',modified,'unchanged AAC',aa,flush=True)
def run(o):
    a=V/f'strava-{o.source}.mp4'
    b=V/f'strava-{o.key}.mp4'
    if o.stage in ('all','picture'):
        share_untouched(o.source,o.key)
        call(sys.executable,'-u',ROOT/'finish.py','first','--parts',*CHANGED,'--key',o.key,'--resume')
        call(sys.executable,'-u',ROOT/'finish.py','join','--key',o.key,'--mix',o.mix)
    if o.stage in ('all','picture','compare'):compare(o.source,o.key)
    if o.stage in ('all','proof'):
        cover=V/f'cover-{o.key}.jpg'
        call(sys.executable,'-u',ROOT/'cover_detail.py','--offset',2,'--file',cover)
        write_json(cover.with_suffix('.json'),dict(sha256=digest(cover),camera=0,type=6,offset_frames=2,
                   beat=81.78+2.*132./3600.,code={n:digest(ROOT/n) for n in ['cover.py','cover_detail.py','alps.py','alps.glsl','crest.py']}))
        call(sys.executable,'-u',ROOT/'release_checks.py',b,'--steps','cuecheck','pilot_audit','titleproof')
        call(sys.executable,'-u',ROOT/'mapcheck.py',b)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source',default='release-a')
    p.add_argument('--key',default='release-b')
    p.add_argument('--mix',default='cache/v3e-mix.wav')
    p.add_argument('--stage',choices=['all','picture','compare','proof'],default='all')
    run(p.parse_args())
