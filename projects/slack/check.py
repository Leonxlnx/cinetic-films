"""Verify the delivered file, create a poster and leave a local review set.

Designed for one queue ticket, after the picture ticket. No network access.
The media report rechecks the encoded output as well as the raster records.
"""
from pathlib import Path
import sys
import argparse
import csv
import json
import os
import subprocess
from collections import Counter

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
from build import (CACHE, REPORT, BASE, AAC, TITLE, CUTS, STOP, LENGTH, sha, save,
                   read, confirm_video, inspect_timing, characteristics)
from sheets import poster
CUT=CUTS['master']
CODEC=CUT.path
HOME=Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))
DEFAULT=Path(os.environ.get('CINETIC_SCRIPTS',HOME/'skills'/'cinetic-studio'/'scripts'))

def raw_hash(path,selector):
    cmd=['ffmpeg',*BASE,'-xerror','-i',str(path),'-map',selector,
         '-c','copy','-f','hash','-hash','sha256','-']
    out=subprocess.check_output(cmd).decode('utf-8').strip()
    if not out.startswith('SHA256='):raise ValueError(out)
    return out.split('=')[-1]

def atoms():
    # ISO BMFF top-level ordering. A string search alone can find payload data.
    fsize=CODEC.stat().st_size
    seq=[]
    with CODEC.open('rb') as src:
        while src.tell()<fsize:
            offset=src.tell()
            n=int.from_bytes(src.read(4),'big')
            key=src.read(4).decode('ascii')
            if n==1:n=int.from_bytes(src.read(8),'big')
            if n==0:n=fsize-offset
            if n<8 or offset+n>fsize:raise ValueError((key,offset,n))
            seq.append(key)
            src.seek(offset+n)
    assert seq.index('moov')<seq.index('mdat')
    return seq

def audio_timing(path):
    # Packet durations determine what a standards-aware player hears. The
    # last AAC access unit can use fewer samples than a complete transform.
    cmd=['ffprobe','-v','error','-select_streams','a:0','-show_packets',
         '-show_entries','packet=pts,duration,side_data','-of','json',str(path)]
    rows=json.loads(subprocess.check_output(cmd))['packets']
    front=sum(s.get('skip_samples',0) for s in rows[0].get('side_data_list',[]))
    assert rows[0]['pts']+front==0
    assert all(a['pts']+a['duration']==b['pts'] for a,b in zip(rows,rows[1:]))
    assert all(0<a['duration']<=1024 for a in rows)
    last=rows[-1]
    end=last['pts']+last['duration']
    assert end==LENGTH*800
    return dict(packets=len(rows),first_pts=rows[0]['pts'],skip_samples=front,
                first_audible_pts=rows[0]['pts']+front,last_duration=last['duration'],
                last_padding=1024-last['duration'],timebase=48000,program_samples=end)

def records(r):
    # Confirm the delivered frame positions follow the approved camera log.
    pulses=[]
    chapters=[]
    avc=set()
    tags=set()
    for piece in r['sections']:
        path=CUT.out/piece['file']
        csvfile=path.with_suffix('.csv')
        assert sha(path)==piece['sha256']
        assert sha(csvfile)==piece['pulse_sha256']
        avc.add(piece['avc'])
        origin=piece.get('reused_from','current')
        if origin=='earlier':
            archive=D/'earlier'
            approved=read(archive/'reports'/'master-receipt.json')
            old=next(r for r in approved['sections'] if r['file']==piece['file'])
            assert old=={k:v for k,v in piece.items() if k!='reused_from'}
            assert sha(archive/'cache'/'master'/path.name)==piece['sha256']
            assert sha(archive/'cache'/'master'/csvfile.name)==piece['pulse_sha256']
            assert old['inputs']==read(archive/'cache'/'master'/'inputs.json')['sha256']
        else:
            assert origin=='current'
            tags.add(piece['inputs'])
        with csvfile.open(newline='',encoding='utf-8') as src:
            rows=list(csv.DictReader(src))
        assert len(rows)==piece['frames']
        pulses.extend(rows)
        chapters.append(dict(start=piece['start'],end=piece['end'],frames=piece['frames'],
                             origin=origin,integration_samples=piece['shutter_samples'],seconds=piece['elapsed_s']))
    assert len(avc)==1 and len(tags)==1
    assert next(iter(tags))==read(CUT.out/'inputs.json')['sha256']
    assert [int(r['position']) for r in pulses]==list(range(LENGTH))
    marks=[r['source_crc32'] for r in pulses]
    assert len(set(marks[STOP:]))==1
    counts=Counter(int(p['coverage_samples']) for p in pulses)
    return dict(chapters=chapters,source_count=len(pulses),
                first_static=STOP,still_frames=LENGTH-STOP,source_hold_crc32=marks[-1],
                distinct_source_checksums=len(set(marks)),
                shutter_schedule=dict(sorted(counts.items())),avc_sha256=next(iter(avc)),
                raster_seconds=round(sum(p['seconds'] for p in chapters if p['origin']=='current'),3),
                inherited_seconds=round(sum(p['seconds'] for p in chapters if p['origin']=='earlier'),3))

def last_shot():
    # Evaluate all 117 native images of the static title after H.264. The
    # source title is one repeated raster. Tiny codec residuals are measured.
    w,h=CUT.width,CUT.height
    cmd=['ffmpeg',*BASE,'-xerror','-copyts','-ss','42','-i',str(CODEC),
         '-map','0:v:0','-an','-vf',fr'select=gte(pts\,{STOP*1000}),extractplanes=y',
         '-fps_mode','passthrough','-pix_fmt','gray','-threads','1','-f','rawvideo','-']
    prev=None
    bounds=set()
    count=0
    peak=0
    high=0.
    maxpixels=0
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=2*w*h)
    try:
        while True:
            blob=proc.stdout.read(w*h)
            if not blob:break
            plane=np.frombuffer(blob,'u1').reshape(h,w)
            mask=plane>136
            yy=np.nonzero(mask.any(axis=1))[0]
            xx=np.nonzero(mask.any(axis=0))[0]
            bounds.add((int(xx[0]),int(yy[0]),int(xx[-1]+1),int(yy[-1]+1)))
            if prev is not None:
                diff=np.abs(plane.astype(np.int16)-prev)
                peak=max(peak,int(np.max(diff)))
                high=max(high,float(diff.mean()))
                maxpixels=max(maxpixels,int(np.count_nonzero(diff>10)))
            prev=plane
            count+=1
    finally:
        proc.stdout.close()
        if proc.wait()!=0:raise subprocess.CalledProcessError(proc.returncode,cmd)
    assert count==LENGTH-STOP
    offset=[((x1+x2-w)/2,(y1+y2-h)/2) for x1,y1,x2,y2 in sorted(bounds)]
    assert np.abs(offset).max()<=1.5
    return dict(frames=count,visible_bounds=sorted(bounds),center_offsets=offset,
                max_neighbor_mean=round(high,6),peak_luma_delta=peak,
                largest_pixels_over_10=maxpixels)

def media():
    guard.budget(D,10)
    r=read(REPORT/'master-receipt.json')
    assert r['sha256']==sha(CODEC) and r['strict_decode']
    assert r['bytes']==CODEC.stat().st_size
    info=characteristics(CODEC)
    video=confirm_video(CUT,CODEC,LENGTH)
    audio=next(t for t in info['streams'] if t['codec_type']=='audio')
    assert r['codec']==video['extradata_hash']
    assert len(info['streams'])==2
    assert audio['start_pts']==0 and audio['time_base']=='1/48000'
    assert audio['duration_ts']==2160000 and audio['channels']==2 and audio['codec_name']=='aac'
    assert info['format']['tags']['title']==TITLE
    assert info['format']['tags']['comment']==(D/'public.txt').read_text('utf-8').strip()
    receipt=inspect_timing(CODEC,LENGTH,CUT.points)
    assert receipt==r['pts']
    sound=raw_hash(CODEC,'0:a:0')
    assert sound==raw_hash(AAC,'0:a:0')
    data=dict(master=CODEC.name,sha256=r['sha256'],bytes=r['bytes'],
              order=atoms(),pts=receipt,strict_decode=True,aac_bitstream_sha256=sound,
              bitrate_video=video['bit_rate'],bitrate_audio=audio['bit_rate'],
              audio_timing=audio_timing(CODEC),
              receipt=records(r),last_shot=last_shot(),poster=poster())
    save(REPORT/'technical.json',data)
    print('Tail',data['last_shot'],'Poster',data['poster'],flush=True)
    return data

def review(tools):
    # Keep the application-specific audit separate from direct measurements.
    command=[sys.executable,'-B','-X','utf8',str(tools/'review.py'),str(CODEC),
        '--fps','60','--size','1920x1080','--seconds','45','--web','--strict-cadence',
        '--max-peak','-1.2','--launch','--edit',str(D/'edit.json'),
        '--cues',str(D/'matches.json'),'--html','--auto','--out',str(REPORT/'master'),
        '--width','254','--radius','3']
    for point in read(D/'details.json'):
        command.extend(['--detail',*map(str,point)])
    # Inspect the first and last readable positions with their neighbors.
    extra={52,124,514,600,723,733,739,1148,1196,1615,1765,1955,2087,2583,2699}
    extra.update((2138,2159,2184,2209,2238,2266,2275,2281,2284,2288,2292,2298,2302,2311,2314,2330))
    for beat in read(D/'edit.json'):
        if 'line' in beat:
            extra.update((beat['readable'],beat['read_until']-1))
    command.extend(['--frame',*map(str,sorted(extra))])
    with (REPORT/'review-log.txt').open('w',encoding='utf-8') as log:
        proc=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
    report=read(REPORT/'master'/'report.json')
    print('Headers',report.get('headers'),'Audio',report['audio'],'Issues',report['errors'],flush=True)
    print('Inspect',report['inspect'],flush=True)
    proc.check_returncode()
    assert not report['errors']

def cue_sheet(review):
    # A compact print of the cue sheet keeps recorded leading silence, the
    # final edited envelope and the measured full-mix result distinguishable.
    score=read(CACHE/'score-ledger.json')
    library=score['sources']
    fields=['frame','action','target_sample','edited_start','edited_attack_offset','edited_attack_ms',
            'direct_delay_ms','direct_correlation','mono_delay_ms','mono_correlation',
            'sources','raw_lead_ms','edited_sha256']
    with (REPORT/'cue-timings.csv').open('w',encoding='utf-8',newline='') as stream:
        table=csv.DictWriter(stream,fieldnames=fields)
        table.writeheader()
        for e,r in zip(score['events'],review['measurements'],strict=True):
            assert e['frame']==r['frame'] and e['action']==r['action']
            assert e['start_at_sample']+e['attack_offset_samples']==e['frame']*800
            names=list(dict.fromkeys(l['source'] for l in e['layers']))
            lead=' | '.join(str(library[n]['attack_ms']) if n in library else 'composed' for n in names)
            table.writerow(dict(frame=e['frame'],action=e['action'],target_sample=e['attacks_on_sample'],
                edited_start=e['start_at_sample'],edited_attack_offset=e['attack_offset_samples'],
                edited_attack_ms=e['attack_ms'],direct_delay_ms=r['direct']['delay_ms'],
                direct_correlation=r['direct']['correlation'],mono_delay_ms=r['mono']['delay_ms'],
                mono_correlation=r['mono']['correlation'],sources=' | '.join(names),
                raw_lead_ms=lead,edited_sha256=e['pcm_sha256']))

def matches():
    cues=read(D/'cues.json')
    events=read(D/'matches.json')
    assert [(e['frame'],e['action']) for e in events]==[(e['frame'],e['action']) for e in cues]
    assert len(events)==45
    for hit in events:
        assert hit['evidence']=='match'
        assert abs(hit['delay_ms'])<=1000/60
        assert 'correlation' in hit
    mono=read(REPORT/'sound.json')
    assert all(r['mono']['evidence']=='match' for r in mono['measurements'])
    assert mono['stream_sha256']==sha(CODEC)
    cue_sheet(mono)
    print('Direct cue matches',len(events),'stereo and mono',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--tools',type=Path,default=DEFAULT)
    ap.add_argument('--step',choices=['all','media','review','sound'],default='all')
    opt=ap.parse_args()
    guard.budget(D,10)
    if opt.step in ('media','all'):media()
    if opt.step in ('sound','all'):
        subprocess.run([sys.executable,'-B','-X','utf8',str(D/'listen.py'),'--final',
                        '--tools',str(opt.tools)],check=True)
        matches()
    if opt.step in ('review','all'):review(opt.tools)
    print('Complete',opt.step,flush=True)
