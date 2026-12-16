"""Paired, scored excerpts from public A and the next in-progress studio pass."""
from film import *
from guard import report
from export import encoder
import argparse,subprocess as sp,traceback,gc,hashlib
WINDOWS={
    'numeral':(1540,1706,[1569,1579,1583,1588,1592,1595,1598,1600,1601,1602,1603,1604,1606,1609,1613,1617,1624,1651]),
    'fold':(2176,2616,[2219,2255,2280,2298,2318,2330,2342,2356,2367,2380,2395,2411,2439,2466,2477,2491,2517,2534,2551,2577,2615]),
    'menu':(835,1038,[842,859,889,900,910,918,924,933,946,966,995,1007,1013,1018,1021,1024,1028,1032]),
    'result':(1314,1571,[1328,1351,1368,1393,1425,1450,1486,1495,1502,1512,1520,1539,1547,1549,1556,1563,1567,1570]),
    'turn':(1826,2176,[1830,1847,1858,1873,1884,1893,1903,1912,1924,1939,1957,1988,2047,2095,2115,2127,2141,2156,2164,2175]),
}
def open_first(first,stop,w,h):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','1',
         '-ss',str(first/60.),'-i',str(ROOT/'draft-a.mp4'),'-an','-map','0:v:0',
         '-frames:v',str(stop-first),'-vf',f'scale={w}:{h}:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=pc',
         '-fps_mode','passthrough','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    return sp.Popen(cmd,stdout=sp.PIPE)
def excerpt(scene,label,path,n):
    first,stop,picks=WINDOWS[label]
    out=path/(label+'.mp4')
    w,h=scene.lens.screen.size
    start=time.monotonic()
    read=open_first(first,stop,w,h)
    proc=encoder((2*w,h),out,first,stop,mix='draft-a.wav',crf=13)
    board=Image.new('RGB',(3*395,ceil(len(picks)/3)*237),(12,17,25))
    pen=ImageDraw.Draw(board)
    stats=[]
    samples={}
    probes=path/'frames'
    probes.mkdir(exist_ok=True,parents=True)
    before=None
    try:
        for i,k in enumerate(range(first,stop)):
            budget(ROOT)
            a=read.stdout.read(w*h*3)
            if len(a)!=w*h*3:raise EOFError((k,len(a)))
            old=np.frombuffer(a,'u1').reshape(h,w,3)
            img=scene.frame(k,n)
            proc.stdin.write(np.hstack((old,img)))
            if k in picks:
                j=picks.index(k)
                x,y=j%3*395,j//3*237
                tile=cv.resize(img,(390,219),interpolation=cv.INTER_AREA)
                board.paste(Image.fromarray(tile),(x,y));pen.text((x+3,y+220),str(k),(173,194,225))
                samples[k]=hashlib.sha256(img).hexdigest()
                Image.fromarray(img).save(probes/(str(k)+'.png'),compress_level=1)
            if before is not None:
                motion=cv.absdiff(before,img)
                body=motion[h//3:2*h//3]
                stats.append(dict(k=k,mae=round(float(motion.mean()),3),center=round(float(body.mean()),3),
                                  edges=round(float(motion[:h//5].mean()+motion[h*4//5:].mean())*.5,3),
                                  high=int((motion.max(axis=2)>12).sum())))
            before=img
            if i%120==0:
                dt=time.monotonic()-start
                print(label,k,'of',stop,round((i+1)/dt,1),'fps',report(ROOT),flush=True)
    finally:
        read.stdout.close();proc.stdin.close()
        if read.wait() or proc.wait():raise ValueError((label,'encode or reference decode failed'))
    board.save(path/(label+'.jpg'),quality=96,subsampling=0)
    (path/(label+'.json')).write_text(json.dumps(stats),'utf8')
    (probes/(label+'.json')).write_text(json.dumps(samples,indent=2),'utf8')
    print(label,'finished in',round(time.monotonic()-start,1),'s',flush=True)
def main(a):
    begin=time.monotonic()
    if not re.fullmatch('[a-z0-9-]+',a.tag):raise ValueError(a.tag)
    folder=ROOT/'research'/a.tag
    folder.mkdir(exist_ok=True,parents=True)
    jobs=list(a.windows)
    preview=ROOT/'research/preflight'
    preview.mkdir(exist_ok=True)
    import preflight
    setup=argparse.Namespace(out='preflight',test='selection-b')
    failed=[]
    evidence={}
    def validate(name):
        print('Measure',name,flush=True)
        started=time.monotonic()
        try:
            preflight.check(name,preview,setup,begin+a.seconds)
            evidence[name]='ok'
        except Exception:
            traceback.print_exc()
            failed.append(name)
        gc.collect()
        print('Checked',name,round(time.monotonic()-started,2),'seconds',flush=True)
    if 'continuity' in a.checks:validate('continuity')
    try:
        assert (a.numeral,a.closing)==(5,4)
        camera=Film(a.width,1.5)
        for label in jobs:
            if time.monotonic()-begin>a.seconds:
                print('Time reserved for the next job, hold remaining comparisons.',flush=True)
                break
            try:
                excerpt(camera,label,folder,a.temporal)
                evidence[label]='ok'
            except Exception:
                traceback.print_exc()
                failed.append(label)
    except Exception:
        traceback.print_exc()
        failed.append('camera')
    if 'camera' in locals():
        del camera
        gc.collect()
    for test in a.checks:
        if test=='continuity':continue
        if time.monotonic()-begin>a.seconds:break
        validate(test)
    data=dict(options=vars(a),evidence=evidence,failed=failed,elapsed=round(time.monotonic()-begin,3))
    (folder/'results.json').write_text(json.dumps(data,indent=2),'utf8')
    print(data,flush=True)
    if failed:raise RuntimeError('Check '+str(failed))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='compare-b')
    p.add_argument('--width',type=int,default=640)
    p.add_argument('--temporal',type=int,default=4)
    p.add_argument('--numeral',type=int,default=5)
    p.add_argument('--closing',type=int,default=4)
    p.add_argument('--windows',nargs='+',choices=list(WINDOWS),default=list(WINDOWS))
    p.add_argument('--checks',nargs='*',default=['continuity','hinge','program','spacing','motion','levels','plates'])
    p.add_argument('--seconds',type=int,default=187)
    main(p.parse_args())
