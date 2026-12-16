"""Verify H.264 and AAC identity after metadata or DTS-only remuxes. Times use exact fractions."""
import json, hashlib, subprocess, sys
from pathlib import Path
from fractions import Fraction
from stream_encode import digest, probe, packet_probe, work, root

def packet_data(path):
    o=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_packets','-show_streams',
        '-show_data_hash','SHA256','-show_entries','stream=time_base,index,codec_type,extradata_hash:packet=stream_index,pts,dts,data_hash,flags,duration','-of','json',str(path)]))
    rows={}
    for stream in o['streams']:
        k=stream['codec_type']
        scale=Fraction(stream['time_base'])
        packets=[p for p in o['packets'] if p['stream_index']==stream['index']]
        payload=[(str(p['pts']*scale),p['flags'],p['data_hash']) for p in packets]
        dts=[p['dts']*scale for p in packets]
        mis=[i for i,(l,r) in enumerate(zip(dts,dts[1:])) if r-l != (Fraction(1,60) if k=='video' else Fraction(1024,48000))]
        rows[k]=dict(extradata=stream.get('extradata_hash'),payload=hashlib.sha256(json.dumps(payload).encode('ascii')).hexdigest(),frames=len(packets),dts_outliers=mis)
        if k=='video':assert all(t==i*Fraction(1,60) for i,t in enumerate(sorted(p['pts']*scale for p in packets)))
    assert set(rows)=={'video','audio'}
    return rows

def confirm(a,b):
    x=packet_data(a)
    y=packet_data(b)
    for k in x:
        for field in ('extradata','payload','frames'):
            assert x[k][field]==y[k][field],(k,field)
        assert not y[k]['dts_outliers'],y
    return dict(before=digest(a),after=digest(b),original=x,remux=y)

def equivalent():
    old=root/'projects/framer/scratch/rift-master.mp4'
    new=root/'projects/framer/final.mp4'
    diff=confirm(old,new)
    print(diff,flush=True)
    tag='framer-'+diff['before'][:12]+'-55'
    folder=work/'mobile-renders'/tag
    rec=json.loads((folder/'ready.json').read_text('utf8'))
    assert rec['source']==diff['before'] and rec['sha']==digest(folder/'screen.mp4')
    assert probe(old)==probe(new) and packet_probe(old)==packet_probe(new)==packet_probe(folder/'screen.mp4')
    check=packet_data(folder/'screen.mp4')
    assert all(not x['dts_outliers'] for x in check.values())
    result=work/'mobile-renders'/('framer-'+diff['after'][:12]+'-55')
    result.mkdir(exist_ok=True)
    import shutil
    web=result/'screen.mp4'
    if not web.exists():shutil.copyfile(folder/'screen.mp4',web)
    assert digest(web)==rec['sha']
    rec.update(file=web.relative_to(root).as_posix(),source=diff['after'],native_bytes=new.stat().st_size,encoded_using=diff['before'],identity=diff)
    (result/'ready.json').write_text(json.dumps(rec,indent=2),encoding='utf8')
    print('Confirmed',web,check['video']['frames'],rec['sha'])
if __name__=='__main__':equivalent()

