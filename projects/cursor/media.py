"""Small helpers shared by the audio and picture checks."""
from common import *
import hashlib
def require(flag,detail):
    if not flag:raise ValueError(detail)
def digest(path):
    p=Path(path)
    return dict(name=p.name,bytes=p.stat().st_size,sha256=hashfile(p))
def hashfile(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(2**19),b''):h.update(chunk)
    return h.hexdigest()
def sha(*files):
    h=hashlib.sha256()
    for name in files:
        p=Path(name)
        h.update(p.as_posix().encode('utf-8'))
        h.update(bytes.fromhex(hashfile(p)))
    return h.hexdigest()
def command(args,payload=None):
    task=subprocess.run(list(map(str,args)),input=payload,capture_output=True,creationflags=NO_WINDOW)
    if task.returncode:
        raise RuntimeError((task.returncode,args[:9],task.stderr.decode(errors='replace')[-3200:]))
    return task.stdout
def ff(*args):
    return command(['ffmpeg.exe','-hide_banner','-nostdin','-nostats','-loglevel','error','-xerror',
        '-threads','1','-filter_threads','1',*args])
def probe(p,*args):
    listing=args or ('-show_streams','-show_format')
    raw=command(['ffprobe.exe','-hide_banner','-v','error','-threads','1',
                 '-print_format','json',*listing,p])
    return json.loads(raw)
def stream(props,kind):
    rows=[s for s in props['streams'] if s['codec_type']==kind]
    if len(rows)!=1:raise ValueError((kind,len(rows)))
    return rows[0]
def packets(p,kind,full=False):
    mode=['-select_streams',kind+':0','-show_packets']
    if full:mode.extend(('-show_data_hash','SHA256'))
    mode.extend(('-show_entries','packet=pts,dts,duration,flags,size,data_hash,side_data_list'))
    return probe(p,*mode)['packets']
def compare_packets(a,b):
    if len(a)!=len(b):return False
    return all(x.get('data_hash') and x.get('data_hash')==y.get('data_hash') for x,y in zip(a,b))
def tmp_name(p):
    p=Path(p)
    return p.with_name(p.stem+'.partial'+p.suffix)
def seal(tmp,p):
    require(tmp.is_file() and tmp.stat().st_size>500,str(tmp))
    tmp.replace(p)
