"""Verify the frozen sources and reconstructed H.264 samples. No picture re-encode.
The recovery test works exclusively on copies in its own temporary directory.
"""
from finish import ROOT, V, NAMES, FRAMES_AT, audit_section, verify_frozen, digest, guard, write_json, sha, utc
from master import ART, FPS
import argparse, sys, json, shutil, tempfile, subprocess, hashlib
from pathlib import Path
from copy import deepcopy
from fractions import Fraction

def read(path):
    return json.loads(path.read_text('utf8'))

def restore_test(folder, name='wordmark'):
    good=audit_section(folder,name)
    before=digest(folder/(name+'.mp4'))
    trials=[]
    with tempfile.TemporaryDirectory(prefix='restore-',dir=ROOT/'cache') as td:
        tmp=Path(td)
        for suffix in ('.mp4','.json','-proof.json'):
            shutil.copy2(folder/(name+suffix),tmp/(name+suffix))
        original=tmp/(name+'.json')
        proof=tmp/(name+'-proof.json')
        info=read(original)
        if audit_section(tmp,name)!=good:raise RuntimeError('Copy differs before testing')
        def reject(label,fn,reason):
            try:fn()
            except (ValueError,RuntimeError) as ex:
                if reason not in str(ex):raise
                trials.append(dict(trial=label,error=str(ex)))
            else:raise RuntimeError(label+' accepted')
        write_json(original,{**info,'start':info['start']+1})
        reject('Wrong starting frame',lambda:audit_section(tmp,name),'range')
        write_json(original,{**info,'samples':info['samples']+1})
        reject('Wrong shutter sample count',lambda:audit_section(tmp,name),'exposure')
        write_json(original,{**info,'sha256':'0'*64})
        reject('Wrong file hash in the edit record',lambda:audit_section(tmp,name),'source record')
        write_json(original,info)
        altered=deepcopy(good)
        altered['inputs']['picture_code']['ribbon.glsl']='0'*64
        write_json(proof,altered)
        reject('Changed shader hash in the source record',lambda:audit_section(tmp,name),'inputs record')
        reject('Changed shader between two frames',
               lambda:verify_frozen(good['inputs'],altered['inputs']),'ribbon.glsl')
        write_json(proof,good)
        # Simulate a changed file with valid timestamps and an intact bitstream.
        path=tmp/(name+'.mp4')
        with path.open('ab') as fd:fd.write(bytes.fromhex('0000000866726565'))
        reject('New container bytes',lambda:audit_section(tmp,name),'encoded stream')
        shutil.copy2(folder/path.name,path)
        if audit_section(tmp,name)!=good:raise RuntimeError('Incorrect recovery')
    if digest(folder/(name+'.mp4'))!=before:raise RuntimeError('Original changed')
    return dict(section=name,source_sha256=before,rejections=trials,restored=True,original_unchanged=True)

def find_source(rel, expected, groups, history, cached):
    here=ROOT/rel
    choices=[here]
    if groups in ('picture_code','assembly','audio') and here.parent==ROOT:
        choices.extend(d/rel for d in history)
    for path in choices:
        if path not in cached:cached[path]=digest(path) if path.is_file() else None
        if cached[path]==expected:
            return rel if path==here else path.relative_to(ROOT).as_posix()
    raise ValueError(f'No frozen copy for {rel} with digest {expected}')

def sources(folder,receipt,mix):
    history=sorted((ROOT/'snapshots').glob('release-*'),reverse=True)
    records,cache,counts={},{},{}
    for name in NAMES:
        guard.budget(ROOT)
        native=audit_section(folder,name)
        stamp=read(folder/(name+'.json'))
        if native!=receipt['chapters'][name]:raise ValueError((name,'build receipt differs'))
        if native['inputs_sha256']!=receipt['input_revisions'][name]:raise ValueError((name,'revision index differs'))
        for label in ('section','start','stop','samples','crf'):
            if stamp[label]!=native[label]:raise ValueError((name,label))
        if stamp['shutter']!=native['shutter_degrees']:raise ValueError((name,'shutter'))
        if set(stamp['renderer'])!=set(ART):raise ValueError((name,'renderer list'))
        for item,expected in stamp['renderer'].items():
            if native['inputs']['picture_code'][item]!=expected:raise ValueError((name,item))
        saved={}
        for group,entries in native['inputs'].items():
            counts[group]=len(entries)
            for rel,expected in entries.items():
                found=find_source(rel,expected,group,history,cache)
                if rel!=found:saved[rel]=found
        records[name]=dict(inputs_sha256=sha(native['inputs']),historical_paths=saved)
    if digest(mix)!=receipt['audio']['master']:raise ValueError('Different stereo file')
    aud=receipt['audio']['recordings_and_edit']
    for rel,expected in aud.items():find_source(rel,expected,'audio',history,cache)
    return dict(input_count_per_group=counts,sections=records,audio_inputs=len(aud),master=receipt['audio']['master'])

def h264(path):
    # MP4 join can prefix parameter sets at IDRs. Only compare the coded
    # pictures, including each slice's header, to isolate real content changes.
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets',
          '-show_entries','packet=pts,dts,pos,size,duration:stream=codec_name,time_base,nal_length_size','-of','json',str(path)]))
    stream=meta['streams'][0]
    if stream['codec_name']!='h264':raise ValueError(stream)
    prefix=int(stream['nal_length_size'])
    period=1/Fraction(stream['time_base'])/FPS
    if period.denominator!=1:raise ValueError(period)
    period=int(period)
    pictures={}
    with path.open('rb') as fd:
        for i,p in enumerate(meta['packets']):
            if i%240==0:guard.budget(ROOT)
            if p['pts']%period or p['duration']!=period:raise ValueError(p)
            f=p['pts']//period
            if f in pictures:raise ValueError('Duplicate presentation time')
            fd.seek(int(p['pos']))
            raw=memoryview(fd.read(int(p['size'])))
            h=hashlib.sha256()
            at=0
            slices=0
            while at<len(raw):
                n=int.from_bytes(raw[at:at+prefix],'big')
                at+=prefix
                if n<1 or at+n>len(raw):raise ValueError(('Invalid unit',path.name,f,n))
                nal=raw[at]&31
                if 1<=nal<=5:
                    h.update(n.to_bytes(4,'big'))
                    h.update(raw[at:at+n])
                    slices+=1
                at+=n
            if slices<1:raise ValueError(('No coded picture',path.name,f))
            pictures[f]=h.digest()
    if sorted(pictures)!=list(range(len(pictures))):raise ValueError(path.name)
    return [pictures[f] for f in range(len(pictures))]

def verify_packets(folder,movie):
    final=h264(movie)
    rows=[]
    for j,key in enumerate(NAMES):
        a,b=FRAMES_AT[j:j+2]
        pictures=h264(folder/(key+'.mp4'))
        if len(pictures)!=b-a:raise ValueError((key,'wrong length'))
        defects=[a+i for i,h in enumerate(pictures) if final[a+i]!=h]
        if defects:raise ValueError((key,defects[:10]))
        rows.append(dict(section=key,first=a,last=b-1,verified_frames=b-a,
                        coded_picture_sha256=hashlib.sha256(b''.join(pictures)).hexdigest()))
    if len(final)!=FRAMES_AT[-1]:raise ValueError('Total frame count')
    return dict(verified_frames=len(final),chapters=rows,coded_picture_sha256=hashlib.sha256(b''.join(final)).hexdigest())

def run(o):
    folder=ROOT/'cache'/o.key
    name='strava-'+o.key
    movie=ROOT/o.movie if o.movie else V/(name+'.mp4')
    receipt=read(V/(name+'-receipt.json'))
    movie_sha=digest(movie)
    if movie_sha!=receipt['picture_sha256']:raise ValueError('Different movie')
    report=dict(file=movie.relative_to(ROOT).as_posix(),sha256=movie_sha,time=utc())
    report['restore']=restore_test(folder)
    print(len(report['restore']['rejections']),'invalid states rejected and original recovered',flush=True)
    report['sources']=sources(folder,receipt,ROOT/o.mix)
    print(report['sources']['input_count_per_group'],'records per section checked',flush=True)
    if o.packets:
        report['samples']=verify_packets(folder,movie)
        print(report['samples']['verified_frames'],'coded pictures match the six individual sections',flush=True)
    out=V/(name+'-recovery.json')
    write_json(out,report)
    print(out,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='release-b')
    p.add_argument('--movie')
    p.add_argument('--mix',default='cache/v3e-mix.wav')
    p.add_argument('--packets',action='store_true')
    run(p.parse_args())

