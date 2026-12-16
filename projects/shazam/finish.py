"""Assemble the native candidate, verify decoded cadence, and retain proof."""
from paths import *
import subprocess as sp,time,hashlib,json,re,argparse
import master
from importlib.util import spec_from_file_location,module_from_spec

FOLDER=C/'master'
FILE=ROOT/'final.mp4'
POSTER_FRAME=658
def aac(path):
    cmd=['ffmpeg','-hide_banner','-nostats','-xerror','-threads','2','-filter_threads','1','-i',str(path),
         '-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    details=sp.run(cmd,check=True,capture_output=True,encoding='utf-8',errors='replace').stderr
    data=details.split('Summary:')[-1]
    result=dict(integrated_lufs=float(re.search(r'I:\s+([-\d.]+)\s+LUFS',data)[1]),
                true_peak_dbtp=float(re.search(r'Peak:\s+([-\d.]+)\s+dBFS',data)[1]),
                range_lu=float(re.search(r'LRA:\s+([-\d.]+)\s+LU',data)[1]))
    print('Decoded audio',result,flush=True)
    return result
def atoms(path):
    total=path.stat().st_size
    blocks=[]
    with path.open('rb') as src:
        while src.tell()+8<=total:
            start=src.tell()
            n=int.from_bytes(src.read(4),'big')
            code=src.read(4).decode('ascii')
            if n==1:n=int.from_bytes(src.read(8),'big')
            if n==0:n=total-start
            if n<8 or start+n>total:raise IOError('Invalid MP4 atom')
            blocks.append(code)
            src.seek(start+n)
    if blocks.index('moov')>blocks.index('mdat'):raise IOError('Not a fast-start MP4')
    return blocks
def pixels(path):
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','1','-i',str(path),
         '-map','0:v:0','-an','-fps_mode','passthrough','-pix_fmt','yuv420p','-c:v','rawvideo',
         '-threads:v','1','-f','framecrc','-']
    raw=sp.check_output(cmd).decode('ascii')
    values=[line.split(',')[5].strip() for line in raw.splitlines() if line and not line.startswith('#')]
    return values
def compare(path):
    merged=pixels(path)
    if len(merged)!=master.FRAMES:raise IOError('Incomplete decode')
    glue=[]
    pieces=[]
    for i in range(1,len(master.CUTS)):
        guard.budget(ROOT,10)
        before,after=master.bounds(i)
        src=master.names(FOLDER,i)[0]
        full=pixels(src)
        if len(full)!=after-before:raise IOError('Incomplete piece')
        if full!=merged[before:after]:raise IOError(f'Unexpected different pixels in part {i}')
        if i>1:glue.append(dict(boundary=before,last=merged[before-1],first=merged[before]))
        pieces.append(dict(part=i,frames=after-before,first=full[0],last=full[-1],status='identical'))
    repeat=[i for i in range(1,len(merged)) if merged[i]==merged[i-1]]
    (FOLDER/'framecrc.txt').write_text('\n'.join(merged)+'\n',encoding='ascii')
    return dict(count=len(merged),duplicates=repeat,joins=glue,pieces=pieces)
def single(path,f):
    seek=max(0,f//60-1)
    filt=f'select=eq(n\\,{f-seek*60}),scale=1920:1080:in_color_matrix=bt709:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24'
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','1',
         '-ss',str(seek),'-i',str(path),'-an','-vf',filt,'-frames:v','1','-fps_mode','passthrough',
         '-threads:v','1','-f','rawvideo','-']
    return np.frombuffer(sp.check_output(cmd),np.uint8).reshape((1080,1920,3))
def scans(path):
    ref=spec_from_file_location('overview',ROOT/'tests'/'scan.py')
    module=module_from_spec(ref);ref.loader.exec_module(module)
    module.scan(path,'native')
    candidates=[]
    contact=[]
    targets=[
        (65,(605,478)),(134,(421,409)),(542,(741,311)),(658,(787,376)),(743,(948,465)),
        (874,(661,583)),(1145,(626,529)),(1382,(748,754)),(1626,(545,607)),
        (1631,(469,479)),(1641,(1012,585)),(1740,(812,451)),(1988,(634,579)),(2151,(682,459))]
    for f,(x,y) in targets:
        guard.budget(ROOT,10)
        pic=single(path,f)
        if f==POSTER_FRAME:
            ok=cv.imwrite(str(ROOT/'poster.jpg'),pic,[cv.IMWRITE_JPEG_QUALITY,97,
                cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
            if not ok:raise IOError('Cannot write poster')
        ref=C/'native-b'/f'{f}.png'
        if not ref.is_file():ref=C/'native-test'/f'{f}.png'
        if not ref.is_file():continue
        master_pic=cv.imread(str(ref))
        dif=cv.absdiff(master_pic,pic)

        yout=np.dot(pic.astype('f'),np.array([.0722,.7152,.2126],'f'))
        yref=np.dot(master_pic.astype('f'),np.array([.0722,.7152,.2126],'f'))
        mae=float(np.abs(yout-yref).mean())
        mse=float(np.mean((yout-yref)**2))
        row=dict(frame=f,original=str(ref.relative_to(C)),luma_mae=round(mae,4),
                 luma_psnr=round(float(10*np.log10(255.**2/mse)),2),
                 rgb_mae=round(float(dif.mean()),4))
        candidates.append(row)
        left=master_pic[y:y+161,x:x+472]
        right=pic[y:y+161,x:x+472]
        contact.append(np.hstack((left,right)))
    if contact:
        half=len(contact)//2
        for i,parts in enumerate([contact[:half],contact[half:]]):
            cv.imwrite(str(F/f'native-edges-{i}.png'),np.vstack(parts),[cv.IMWRITE_PNG_COMPRESSION,1])
    return candidates
def assemble():
    import sync
    if not FILE.exists():master.assemble(FOLDER,FILE)
    receipt=json.loads((FOLDER/'mux.json').read_text('utf8'))
    if master.sha(FILE)!=receipt['sha256']:raise ValueError('Different existing master')
    if master.signature()!=receipt['signature']:raise ValueError('Master source changed')
    streams=master.check_video(FILE,master.FRAMES,1920,True)
    check=dict(path='final.mp4',bytes=FILE.stat().st_size,sha256=master.sha(FILE),
               streams=streams,atoms=atoms(FILE),max_pts_offset=master.verify_pts(FILE,master.FRAMES),
               loudness=aac(FILE))
    print('Native',check['bytes'],check['sha256'],flush=True)
    score=sync.assemble(FOLDER)
    evidence=sync.score_matches(FILE,FOLDER,score)
    check['evidence']={k:len([e for e in evidence if e['evidence']==k]) for k in ('match','ambiguous','weak')}
    check['decoded']=compare(FILE)
    print('Verified decoded pieces',len(check['decoded']['pieces']),'duplicates',check['decoded']['duplicates'][:20],flush=True)
    check['compression']=scans(FILE)
    check['poster']=dict(frame=POSTER_FRAME,sha256=master.sha(ROOT/'poster.jpg'))
    (FOLDER/'native-check.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
    print(check['compression'],flush=True)
    level=check['loudness']
    if not (-15.<=level['integrated_lufs']<=-14. and level['true_peak_dbtp']<=-1.2):
        raise ValueError('Recheck mix level')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--render',nargs='*',type=int)
    args.add_argument('--defer',type=float,default=610.)
    opts=args.parse_args()
    t0=time.monotonic()
    if opts.render:
        master.render_batch(FOLDER,opts.render)
        if time.monotonic()-t0>opts.defer:
            print('QA deferred to a fresh ticket.',flush=True)
            raise SystemExit(0)
    assemble()
    print('Done',round(time.monotonic()-t0,1),flush=True)

