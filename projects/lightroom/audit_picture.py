"""Production checks against the actual encoded movie and absolute-time camera."""
from masterplan import *
from guard import report
from collections import Counter
import argparse,sys
import subprocess as sp
from math import ceil

if (ROOT/'underwater.py').exists():
    FOCUS=[(356,576,548),(538,1382,231),(732,1348,412),(1116,612,398),
           (1229,1193,458),(1644,754,477),(1911,1197,429),(2093,1065,505),
           (2228,509,159),(2420,982,428)]
    PICKS=[0,77,265,580,1058,1081,1116,1212,1245,1850,1882,1901,2093,2214,2242,2281,2555,2639]
else:
    FOCUS=[(12,910,560),(195,773,530),(397,891,544),(760,313,984),
           (885,382,256),(1006,1391,527),(1168,821,660),(1548,1663,505),
           (1594,773,485),(1689,985,537),(2254,931,548)]
    PICKS=[0,13,78,117,185,532,621,939,1005,1137,1258,1537,1594,1722,1798,1887,1998,2048,2476,2615]

def native():
    if (ROOT/'underwater.py').exists():
        from projection import Native
        return Native(scale=SETTINGS['spatial'],edition=SETTINGS['edition'])
    from film import Film
    return Film(SETTINGS['width'],SETTINGS['spatial'],edition=SETTINGS['edition'])

def raw(path,frames):
    # Extract the selected frames from one forward decode in media order.
    pick='+'.join(f'eq(n\\,{n})' for n in frames)
    filt=f'select={pick},scale=in_color_matrix=bt709:in_range=tv:out_range=pc'
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2',
        '-i',str(path),'-map','0:v:0','-an','-vf',filt,'-fps_mode','passthrough',
        '-pix_fmt','rgb24','-threads','2','-f','rawvideo','-']
    proc=sp.Popen(cmd,stdout=sp.PIPE)
    try:
        for i,k in enumerate(frames):
            budget(ROOT)
            x=proc.stdout.read(1920*1080*3)
            yield k,np.frombuffer(x,'u1').reshape(1080,1920,3)
        if proc.stdout.read(1):raise ValueError('Unexpected decoded frame')
    finally:
        proc.stdout.close()
        if proc.wait():raise ValueError('Source decode failed')

def light(y):
    return cv.cvtColor(y,cv.COLOR_RGB2GRAY).astype('f4')

def compare(archive,file,folder):
    state=json.loads((PATH/archive/'state.json').read_text('utf8'))
    assert state['render']==inputs()[0]
    assert state['output']['sha256']==file_hash(file)
    checkpoints={int(k):v for shot in state['chunks'] for k,v in shot['frame_hashes'].items()}
    assert missing(state['chunks'])==(LENGTH,LENGTH)
    boundaries=[q['first'] for q in state['chunks'][1:]]
    checks={k+i for k in boundaries for i in (-3,-2,-1,0,1,2)}
    # Match the first and last complete frame as well.
    checks.update([0,LENGTH-1])
    assert checks<=set(checkpoints)
    posters=folder/'posters'
    posters.mkdir(parents=True,exist_ok=True)
    scene=native()
    cast=sorted(checks|set(PICKS))
    spans={};evidence=[]
    for i,(k,pic) in enumerate(raw(file,cast)):
        if k in PICKS:
            Image.fromarray(pic).save(posters/f'{k}.jpg',quality=98,subsampling=0)
        if k not in checks:continue
        y=scene.frame(k,SETTINGS['temporal'])
        raw_hash=hashlib.sha256(y).hexdigest()
        diff=np.abs(light(y)-light(pic))
        mean=float(diff.mean())
        rms=float(np.sqrt((diff*diff).mean()))
        frac=float(np.mean(diff>15.))
        ok=raw_hash==checkpoints[k]
        print(k,'raw',ok,'luma',round(mean,3),'rms',round(rms,3),flush=True)
        evidence.append(dict(frame=k,camera_same=ok,raw=raw_hash,mae=mean,rms=rms,
                             fraction_gt15=frac,expected=checkpoints[k]))
        spans[k]=cv.resize(pic,(304,171),interpolation=cv.INTER_AREA)
    for i in range(0,len(boundaries),7):
        part=boundaries[i:i+7]
        canvas=Image.new('RGB',(6*308,len(part)*192),(12,17,26))
        brush=ImageDraw.Draw(canvas)
        for row,k in enumerate(part):
            for col,j in enumerate(range(k-3,k+3)):
                x,y=308*col,192*row
                canvas.paste(Image.fromarray(spans[j]),(x,y))
                brush.text((x+4,y+174),str(j),(250,170,86) if col==3 else (165,186,211))
        canvas.save(folder/f'boundaries-{i//7}.jpg',quality=97,subsampling=0)
    sheet=Image.new('RGB',(3*391,ceil(len(PICKS)/3)*237),(12,17,26))
    pen=ImageDraw.Draw(sheet)
    for i,k in enumerate(PICKS):
        thumbnail=Image.open(posters/f'{k}.jpg').resize((384,216),Image.Resampling.LANCZOS)
        x,y=i%3*391,i//3*237
        sheet.paste(thumbnail,(x,y));pen.text((x+5,y+217),str(k),(171,198,219))
    sheet.save(folder/'posters.jpg',quality=97,subsampling=0)
    data=dict(file=file.name,sha256=file_hash(file),camera=state['render']['hash'],
              checks=len(evidence),camera_matches=sum(x['camera_same'] for x in evidence),
              high_luma_mae=max(x['mae'] for x in evidence),high_luma_rms=max(x['rms'] for x in evidence))
    print('Checks',data,flush=True)
    save(folder/'camera-checks.json',dict(**data,frames=evidence))
    if data['camera_matches']!=len(evidence):raise ValueError('Check production camera hashes.')
    if data['high_luma_mae']>5.:raise ValueError('Large compression difference. Inspect selected frames.')

def review(script,file,folder):
    cmd=[sys.executable,str(script),str(file),'--out',str(folder),'--web','--strict-cadence',
         '--minimum','40','--size','1920x1080','--fps','60','--max-peak','-1.2','--cues',
         str(ROOT/'cues.json'),'--auto','--html','--radius','5','--width','288']
    for triple in FOCUS:cmd+=['--detail',*map(str,triple)]
    test=sp.run(cmd,stdout=sp.PIPE,stderr=sp.STDOUT)
    (folder/'review.log').write_bytes(test.stdout)
    print('Screening',test.returncode,str(folder/'review.log'),flush=True)
    return test.returncode

def main(args):
    folder=ROOT/valid(args.out)
    folder.mkdir(exist_ok=True,parents=True)
    file=ROOT/(valid(args.film)+'.mp4')
    err=[]
    for step in args.check:
        start=time.monotonic()
        print('Start',step,report(ROOT),flush=True)
        try:
            if step=='sound':
                from audit_mix import audit
                audit(file,folder)
            if step=='picture':
                compare(valid(args.version),file,folder)
                if args.covers:
                    import covers
                    covers.build(folder,None)
            if step=='review' and review(args.script,file,folder):raise ValueError('Inspect review.log')
        except Exception as exc:
            import traceback
            traceback.print_exc()
            err.append((step,repr(exc)))
        print(step,round(time.monotonic()-start,1),'s',flush=True)
    if err:raise RuntimeError(err)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--film',default='master-a')
    p.add_argument('--version',default='master-a')
    p.add_argument('--out',default='audit-a')
    p.add_argument('--script',type=Path)
    p.add_argument('--covers',action='store_true')
    p.add_argument('--check',nargs='+',choices=['sound','picture','review'],default=['sound','picture'])
    args=p.parse_args()
    if 'review' in args.check and not args.script:p.error('Provide the path to the studio review script.')
    main(args)
