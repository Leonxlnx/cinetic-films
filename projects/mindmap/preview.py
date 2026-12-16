"""Produce a 540p60 review in a separate directory from all native chunks."""
from camera import *
import master,sync,re,sys,argparse,time

def times(*beats):return tuple(frame(b) for b in beats)
SETS={
 'open':(0,*times(.216,.435,.625,.87,1.055,1.25,1.382,1.57,1.75,1.93,2.1,2.27,2.445,2.61,2.9)),
 'lens':(105,114,124,134,141,144,147,150,153,155,158,161,167,171,180,190),
 'action':times(5.5,6.5,7.89,10.05,11.641,14.13,15.945,16.745,16.928,17.425,17.755,17.91,18.015,18.372,19.37,20.497),
 'title':times(21.024,21.21,21.43,21.62,21.93,22.096,22.176,22.252,22.312,22.39,22.48,22.55,22.857,23.217,23.98,24.876),
 'graph':times(27.476,27.75,27.891,28.217,28.481,28.705,28.94,29.21,29.48,29.68,29.819,29.96,30.083,30.175,30.26,30.333,30.394,30.478,30.784,32.594),
 'reply':times(33.27,33.78,34.232,34.48,34.86,36.69,37.44,38.51,40.46,41.649,41.719,41.84,42.079,42.272,42.4,42.52,42.77,42.894,43.32,43.86),
 'duet':times(44.109,44.247,44.382,44.516,44.68,44.784,44.916,45.16,45.36,45.66,45.97,46.15,46.32,46.62,47.165,47.397),
 'gold':times(47.65,47.81,47.984,48.09,48.32,48.59,48.851,49.05,49.465,50.13,50.94,51.57,51.988,52.324,52.71,53.01,53.227,53.554,53.899,54.182),
 'close':times(54.21,54.417,54.618,54.81,54.895,55.01,55.237,55.367,55.473,55.586,55.753,56.029,56.18,56.416,56.763,57.275,57.84,58.17,58.56,58.896,59.24,59.625,60.015,63.68),
 'poster':(0,55,77,232,347,760,1197,1269,1918,2061,2092,2159),
}
def meter(path):
    cmd=['ffmpeg','-hide_banner','-nostats','-threads','1','-filter_threads','1','-i',str(path),'-vn',
         '-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    raw=sp.run(cmd,capture_output=True,encoding='utf-8',errors='replace',check=True)
    s=raw.stderr.split('Summary:')[-1]
    result={}
    for name,key in (('lufs','I'),('dbtp','Peak'),('lra','LRA')):
        result[name]=float(re.search(r'\b'+key+r':\s*([-0-9.]+)',s).group(1))
    return result
def atoms(path):
    result=[]
    with path.open('rb') as src:
        while True:
            buf=src.read(8)
            if not buf:break
            n=int.from_bytes(buf[:4],'big')
            key=buf[4:].decode('ascii')
            length=8
            if n==1:n=int.from_bytes(src.read(8),'big');length=16
            if n<length:raise ValueError((n,key))
            result.append(key)
            src.seek(n-length,1)
    if result.index('moov')>result.index('mdat'):raise ValueError('Fast start')
    return result
def board(path,images,n=4):
    assert images and not len(images)%n
    data=np.vstack([np.hstack(images[j:j+n]) for j in range(0,len(images),n)])
    cv.imwrite(str(path),data,[cv.IMWRITE_PNG_COMPRESSION,1])
def source_recipe():
    files=master.python_inputs('camera')|master.layer_files(0,END_FRAME)
    files.update({ROOT/'refs/first-hero.png',A/'googlesans.ttf',A/'googlesansflex.ttf',Path(__file__).resolve()})
    return master.inventory(files)
def clip(stage,folder,name,a,b,audio,amount):
    out=folder/f'{name}-picture.mp4';dest=folder/f'{name}.mp4'
    stream=encode(out,stage.w,stage.h,crf=15.1,preset='veryfast')
    try:
        for i in range(a,b):
            if (i-a)%45==0:guard.budget(folder,10)
            stream.stdin.write(stage.frame(i,amount))
    finally:
        stream.stdin.close()
        if stream.wait():raise OSError('Clip encoder')
    sp.run(['ffmpeg','-v','error','-y','-threads','2','-i',str(out),
            '-ss',str(a/60.),'-t',str((b-a)/60.),'-i',str(audio),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','240k','-movflags','+faststart',str(dest)],check=True)
    print('Alternate',dest,flush=True)
def review(options):
    label=options.tag
    folder=C/label
    folder.mkdir(exist_ok=True,parents=True)
    output=C/(options.output+'.mp4')
    if output.exists():raise FileExistsError('Keep the previous output by passing --output NAME.')
    guard.budget(folder,10)
    t0=time.monotonic()
    stage=Native(960)
    source=source_recipe()
    picks=set(i for marks in SETS.values() for i in marks)
    photos={}
    for f in (0,720,1221,1736,1872,2094,2472):
        stage.begin()
        stage.sample(beat(f),(0.,0.),1.)
        stage.finish(f)
    print('All programs linked',round(time.monotonic()-t0,1),flush=True)
    master.cue_audio(folder)
    score=master.checked_audio(folder)
    sync.events(folder)
    picture=folder/'part01.mp4'
    pipe=encode(picture,stage.w,stage.h,crf=14.85,preset='veryfast')
    try:
        for f in range(END_FRAME):
            if f%45==0:guard.budget(folder,10)
            raw=stage.frame(f,options.quality)
            pipe.stdin.write(raw)
            if f in picks:
                rgba=np.frombuffer(raw,'u1').reshape(stage.h,stage.w,3)
                pic=cv.resize(rgba,(352,198),interpolation=cv.INTER_AREA)[:,:,::-1].copy()
                photos[f]=pic
                if f in SETS['poster']:
                    cv.imwrite(str(folder/f'poster-{f}.jpg'),rgba[:,:,::-1],[1,97])
            for name,ids in SETS.items():
                if f==max(ids):board(F/(label+'-'+name+'.png'),[photos[i] for i in ids])
            if f%120==0:print('Review',f,round(time.monotonic()-t0,1),flush=True)
    finally:
        pipe.stdin.close()
        if pipe.wait():raise OSError('Review encoder')
    if source!=source_recipe():raise ValueError('Picture source changed while rendering')
    master.check(picture,END_FRAME,width=stage.w)
    dest=folder/'ready.mp4'
    report=master.mux(folder,[picture],score,dest,END_FRAME,stage.w)
    report.update(meter=meter(dest),atoms=atoms(dest),size=dest.stat().st_size,sha256=master.sha(dest),
                  seconds=round(time.monotonic()-t0,3),inputs=source,mix=master.sha(score),
                  fps=60,frames=END_FRAME,credits=master.sha(ROOT/'credits.md'),mode=options.quality)
    print('Quality',report['meter'],report['atoms'],flush=True)
    if not -15.<=report['meter']['lufs']<=-14. or report['meter']['dbtp']> -1.2:
        raise ValueError('Review needs level correction')
    master.write(folder/'review.json',report)
    dest.replace(output)
    print('REVIEW READY',output,report['sha256'],report['size'],report['seconds'],'s',flush=True)
    if options.compare and time.monotonic()-t0<201:
        stage.phrase=1.
        clip(stage,folder,'wave',0,165,score,.55)
        if time.monotonic()-t0<217:
            stage.cadence=2.
            clip(stage,folder,'echo',2010,2370,score,.55)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='release')
    p.add_argument('--output',default='preview')
    p.add_argument('--compare',action='store_true')
    p.add_argument('--quality',type=float,default=.61)
    o=p.parse_args()
    for arg in (o.tag,o.output):
        if not re.fullmatch('[a-zA-Z0-9_-]+',arg):p.error('Please choose a short letter and digit name.')
    review(o)
