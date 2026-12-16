"""Verify the assembled film against the staging receipts, source snapshots and decoded AAC."""
from master import CUES,picture,KEYS
from inputs import *
from receipt import probe,save,jsonread,identity
from time import perf_counter as clock
import subprocess as sp
import argparse

def access_units(path):
    command=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','1','-i',str(path),'-map','0:v:0',
             '-c:v','copy','-bsf:v','h264_mp4toannexb,filter_units=pass_types=1-5',
             '-f','framehash','-hash','sha256','-']
    lines=sp.check_output(command,text=True).splitlines()
    rows=[line.rsplit(',',1)[1].strip()for line in lines if line and not line.startswith('#')]
    assert all(len(value)==64 for value in rows)
    return rows

def compare(stage_dir,movie,report,key):
    metadata=probe(movie,CUES[-1],True)
    if metadata!=report['movie']:raise ValueError('Different export')
    if report['sources']!=picture():raise ValueError('Changed picture operator or media')
    for keypath,h in report['score'].items():
        if digest(ROOT/keypath)!=h:raise ValueError('Changed score source '+keypath)
    wave=C/('master-'+key+'-mix.wav')
    cue=V/('master-'+key+'-cues.json')
    if digest(cue)!=report['cues'] or digest(wave)!=report['audio']:raise ValueError('Changed score')
    expected=[]
    stages=[]
    for j,item in enumerate(report['stages']):
        budget(ROOT)
        p=stage_dir/item['file']
        if digest(p)!=item['sha256']:raise ValueError('Changed stage '+p.name)
        record=jsonread(p.with_suffix('.json'))
        if record['hash']!=identity(report['sources']):raise ValueError('Changed operation in '+p.name)
        assert [item['begin'],item['end']]==list(CUES[j:j+2])
        assert [r[0]for r in record['times']]==list(range(item['begin'],item['end']))
        rows=access_units(p)
        if len(rows)!=item['end']-item['begin']:raise ValueError('Packet count '+p.name)
        expected.extend(rows)
        stages.append(dict(**item,seconds=record['seconds'],shutter_samples=sum(x[1]for x in record['times'])))
    actual=access_units(movie)
    failures=[i for i,(a,b)in enumerate(zip(actual,expected)) if a!=b]
    if failures or len(actual)!=CUES[-1]:raise ValueError(('VCL mismatch',len(actual),failures[:10]))
    return dict(movie=metadata['sha256'],sources=identity(report['sources']),audio=report['audio'],cues=report['cues'],
                stages=stages,decoded_order_access_units=len(actual),
                method='SHA-256 of H.264 VCL units in decode order after Annex B conversion, excluding parameter and supplemental data.',
                frame_hashes_sha256=hashlib.sha256(''.join(actual).encode()).hexdigest())

def display_pixels(movie,start,count):
    import numpy as np
    # Decoder, matrix and frame numbers are explicit. Seeking into a preceding
    # group of pictures preserves the intended source frame even across cuts.
    command=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-ss',f'{start/60.:.9f}','-i',str(movie),
             '-map','0:v:0','-frames:v',str(count),'-filter_threads','1',
             '-vf','scale=iw:ih:in_color_matrix=bt709:out_range=full:flags=accurate_rnd+full_chroma_int,format=rgb24',
             '-c:v','rawvideo','-threads','1','-f','rawvideo','-']
    return np.frombuffer(sp.check_output(command),np.uint8).reshape((count,1080,1920,3))

def replay(movie,report,name):
    import numpy as np
    from PIL import Image,ImageDraw
    from movie import shutter
    scene=theater()
    width=304
    height=171
    log=[]
    sheet=Image.new('RGB',(width*4,(height+17)*len(CUES)),(25,27,32))
    pen=ImageDraw.Draw(sheet)
    for j,mark in enumerate(CUES):
        a,b=max(0,mark-1),min(CUES[-1],mark+1)
        if j==0:b=2
        if j==len(CUES)-1:a=CUES[-1]-2
        frames=display_pixels(movie,a,b-a)
        for k in range(a,b):
            budget(ROOT)
            raw=scene.expose(shutter(k))
            image=np.frombuffer(raw,np.uint8).reshape((1080,1920,3))
            sha=hashlib.sha256(image.tobytes()).hexdigest()
            reference=report['uncompressed'][str(k)]
            err=image.astype('float32')-frames[k-a]
            rmse=float(np.sqrt((err**2).mean()))
            psnr=float(20*np.log10(255./max(rmse,1.e-10)))
            row=dict(frame=k,raw_sha256=sha,original_raw_sha256=reference,exact=sha==reference,rmse_rgb=rmse,psnr_rgb_db=psnr)
            log.append(row)
            for i,(kind,arr)in enumerate([('source',image),('decoded',frames[k-a])]):
                x=(2*(k-a)+i)*width
                y=j*(height+17)
                view=Image.fromarray(arr).resize((width,height),Image.Resampling.LANCZOS)
                sheet.paste(view,(x,y))
                pen.text((x+4,y+height+2),f'{k}  {kind}',fill=(220,221,222))
        print('Repeated',a,'to',b-1,flush=True)
    sheet.save(V/(name+'-joins.png'))
    return log

def qc(movie,name,cues):
    stats=V/(name+'-proof')
    cmd=[sys.executable,str(ROOT.parent.parent/'cinetic-studio/scripts/review.py'),str(movie),
        '--web','--strict-cadence','--fps','60','--seconds',str(CUES[-1]/60.),'--minimum','40',
        '--size','1920x1080','--max-peak','-1.2','--cues',str(cues),'--out',str(stats),
        '--width','248','--radius','3']
    for frame,x,y in DETAIL:cmd.extend(['--detail',str(frame),str(x),str(y)])
    with (V/(name+'-qc-log.txt')).open('wb') as f:
        r=sp.run(cmd,stdout=f,stderr=sp.STDOUT,cwd=ROOT)
    print('Decoded review',r.returncode,stats,flush=True)
    return int(r.returncode)

def main(opt):
    start=clock()
    name='master-'+opt.key
    movie=V/(name+'.mp4')
    report=jsonread(movie.with_suffix('.json'))
    out=V/(name+'-verification.json')
    data=jsonread(out) if out.exists() else {}
    if data and data.get('movie_sha256')!=digest(movie):raise ValueError('Stale verification')
    data['movie_sha256']=digest(movie)
    steps=opt.steps or ['streams','review','audio','joins']
    if 'streams'in steps:
        data['streams']=compare(C/('native-'+opt.key),movie,report,opt.key)
        print('Stream verification passed',CUES[-1],clock()-start,flush=True)
        save(out,data)
    if 'review'in steps:
        data['review_exit']=qc(movie,name,V/(name+'-cues.json'))
        save(out,data)
    if 'audio'in steps:
        from cuecheck import compare as listen
        listen(movie)
        matches=jsonread(V/(name+'-cue-detail.json'))
        data['cue_counts']=matches['counts']
        data['max_confident_abs_ms']=matches['max_confident_abs_ms']
        save(out,data)
    if 'joins'in steps:
        data['joins']=replay(movie,report,name)
        save(out,data)
        assert all(r['exact'] for r in data['joins']),'Raw boundary changed'
    print('Verification',out,clock()-start,flush=True)
    if 'review'in steps and data.get('review_exit'):raise SystemExit(data['review_exit'])

DETAIL=[(56,1599,567),(197,1400,540),(319,611,537),(630,725,565),(898,229,818),(900,1244,553),(911,268,495),(917,117,542),(923,360,665),
        (1080,1493,564),(1084,790,505),(1226,740,234),(1231,893,620),(1260,1548,754),(1395,1612,605),
        (1726,1045,374),(1748,918,774),(1755,214,246),(1771,1468,812),
        (1778,97,332),(1783,1344,720),(1800,316,797),(2149,932,395),
        (2171,977,567),(2194,1353,796),(2430,655,450),(2475,769,449),(2512,1069,696),(2520,1069,712)]
def theater():
    from movie import Film
    return Film(1920,2)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='a')
    p.add_argument('--steps',nargs='*',choices=('streams','review','joins','audio'))
    main(p.parse_args())

