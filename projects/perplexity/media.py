"""Pure local media operations. All costly uses run under the shared gate."""
from machine import *
from dataclasses import dataclass
from fractions import Fraction
from typing import Optional,Union
import subprocess as sp
import shutil,json,hashlib,struct
from functools import lru_cache

FPS=60
RATE=48000
TICK=60000
UNIT=TICK//FPS
TRACK_INFO=['-colorspace','bt709','-color_range','tv','-color_trc','bt709','-color_primaries','bt709']
PIXEL_FILTER='scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1'
READ_FILTER='scale=iw:ih:in_range=tv:out_range=pc:in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=rgb24'
MP4=['-movflags','+faststart','-use_editlist','1','-video_track_timescale',str(TICK),'-movie_timescale',str(TICK)]
TITLE='Before It Pops | Perplexity'
SCORE='facet'
CACHE=P/'exports'
VIEW=P/'preview'
HIDDEN=sp.CREATE_NO_WINDOW if os.name=='nt' else 0
FFMPEG=shutil.which('ffmpeg')
FFPROBE=shutil.which('ffprobe')
def jsonfile(path,obj):
    tmp=path.with_suffix('.new.json')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    tmp.replace(path)
def file_sha(path):
    with open(path,'rb') as f:
        h=hashlib.sha256()
        while True:
            part=f.read(1024*1024)
            if not part:break
            h.update(part)
        return h.hexdigest()
def digest(files):
    raw=hashlib.sha256()
    for path in sorted(set(files)):
        raw.update(path.encode('utf-8'))
        raw.update(bytes.fromhex(file_sha(P/path)))
    return raw.hexdigest()
def run(cmd,**kw):
    return sp.run([str(x) for x in cmd],check=True,capture_output=True,creationflags=HIDDEN,**kw)
def probe(path):
    args=[FFPROBE,'-v','error','-show_format','-show_streams','-show_data_hash','sha256','-of','json',path]
    blob=json.loads(run(args).stdout)
    for s in blob['streams']:
        if s.get('codec_type')=='video':blob['video']=s
        elif s.get('codec_type')=='audio':blob['audio']=s
    return blob
def clip_info(path,w,n,audio=False):
    data=probe(path)
    v=data['video']
    assert v['codec_name']=='h264' and v['profile']=='High',v
    assert (v['width'],v['height'])==(w,w*9//16),v
    assert v['pix_fmt']=='yuv420p' and v['field_order']=='progressive',v
    assert v['sample_aspect_ratio']=='1:1',v
    for key in ('color_space','color_transfer','color_primaries'):assert v[key]=='bt709',v
    assert v['color_range']=='tv',v
    assert v['r_frame_rate']=='60/1' and v['avg_frame_rate']=='60/1',v
    assert v['start_pts']==0 and abs(float(v['start_time']))<1.e-6,v
    assert v['time_base']=='1/60000' and int(v['duration_ts'])==n*UNIT,v
    assert int(v['nb_frames'])==n and v['extradata_hash'],v
    if audio:
        a=data['audio']
        assert len(data['streams'])==2
        assert a['codec_name']=='aac' and a['profile']=='LC' and a['channels']==2,a
        assert a['channel_layout']=='stereo' and int(a['sample_rate'])==RATE,a
        assert a['start_pts']==0 and abs(float(a['start_time']))<1.e-6,a
        assert a['time_base']=='1/48000' and int(a['duration_ts'])==n*800,a
        assert abs(float(data['format']['duration'])-n/FPS)<.00101,data['format']
    else:
        assert len(data['streams'])==1 and 'audio' not in data
    return data

def packets(path):
    args=[FFPROBE,'-v','error','-select_streams','v:0','-show_packets',
          '-show_entries','packet=pts,dts,duration,flags,data_hash','-show_data_hash','sha256','-of','json',path]
    return json.loads(run(args).stdout)['packets']

def timing(path,n,chapter_records=None,fmt=True):
    rows=packets(path)
    assert len(rows)==n,len(rows)
    pts=[int(p['pts']) for p in rows]
    dts=[int(p['dts']) for p in rows]
    dur=[int(p['duration']) for p in rows]
    assert set(dur)=={UNIT},set(dur)
    assert sorted(pts)==list(range(0,n*UNIT,UNIT)),(pts[:7],pts[-7:])
    assert dts==list(range(dts[0],dts[0]+n*UNIT,UNIT)),(dts[:7],dts[-7:])
    assert all(p.get('data_hash') for p in rows)
    white=[int(p['pts'])//UNIT for p in rows if 'K' in p['flags']]
    assert white and white[0]==0
    proof=dict(packets=n,tick=UNIT,reorder_frames=-dts[0]//UNIT,keys=white)
    if chapter_records:
        # Prove that the MP4 mux copied every exact video packet and
        # preserved presentation and decode clocks across each chapter.
        ordinal=0
        comparisons=[]
        for start,count,part in chapter_records:
            source=packets(part)
            assert len(source)==count and start in white,(part,start,white)
            assert ordinal==start
            for sample in source:
                pkt=rows[ordinal]
                assert sample['data_hash']==pkt['data_hash'],(ordinal,part)
                for key in ('pts','dts'):
                    assert int(sample[key])+start*UNIT==int(pkt[key]),(key,ordinal,part)
                ordinal+=1
            comparisons.append([start,ordinal-1])
        assert ordinal==n
        proof['copied_exactly']=comparisons
    return proof if fmt else rows

def file_atoms(path):
    """Read the top-level MP4 index and the nclx color declaration."""
    size=path.stat().st_size
    positions={}
    raw=None
    with path.open('rb') as f:
        while f.tell()+8<=size:
            pos=f.tell()
            n,k=struct.unpack('>I4s',f.read(8))
            if n==1:n=struct.unpack('>Q',f.read(8))[0]
            if n==0:n=size-pos
            if n<8 or pos+n>size:raise ValueError((n,k,pos,size))
            positions[k.decode('ascii')]=pos
            if k==b'moov':
                raw=f.read(pos+n-f.tell())
            f.seek(pos+n)
    assert positions['moov']<positions['mdat'],positions
    off=raw.find(b'colrnclx')
    assert off>0
    detail=struct.unpack('>HHHB',raw[off+8:off+15])
    assert detail[:3]==(1,1,1) and not detail[3]&0x80,detail
    return dict(top_level=positions,mp4_colr=list(detail))
def codec_tags(path):
    import re
    cmd=[FFMPEG,'-nostdin','-hide_banner','-v','info','-i',path,'-map','0:v:0',
         '-frames:v','1','-c:v','copy','-bsf:v','trace_headers','-f','null','-']
    trace=run(cmd).stderr.decode('utf-8','replace')
    desired=dict(video_full_range_flag=0,colour_primaries=1,transfer_characteristics=1,matrix_coefficients=1,frame_mbs_only_flag=1)
    actual={}
    for key,value in desired.items():
        values={int(v) for v in re.findall(r'\b'+key+r'\s+[01]+\s*=\s*(\d+)',trace)}
        if values!={value}:raise AssertionError((key,values,trace[-640:]))
        actual[key]=value
    for key in ('num_units_in_tick','time_scale'):
        values={int(v) for v in re.findall(r'\b'+key+r'\s+[01]+\s*=\s*(\d+)',trace)}
        assert len(values)==1,(key,values)
        actual[key]=list(values)[0]
    assert actual['time_scale']==120*actual['num_units_in_tick']
    return actual
def strict(path):
    cmd=[FFMPEG,'-nostdin','-hide_banner','-xerror','-v','error','-err_detect','explode',
         '-threads','2','-i',path,'-map','0:v:0','-map','0:a:0','-f','null','-']
    log=run(cmd).stderr.decode('utf-8','replace')
    if log.strip():raise RuntimeError(log[-2048:])
    return 'strict decode passed'

def version():
    return run([FFMPEG,'-version']).stdout.decode().splitlines()[0]

