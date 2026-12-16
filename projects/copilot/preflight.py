"""Verify the assembled correction camera before committing the 60 Hz master."""
from film import *
from masterplan import SETTINGS,inputs,valid
from preserve import run as preservation,save
from viewport import Gate
from guard import report
import gc,sys,argparse,traceback,hashlib
from collections import defaultdict

STILLS=[185,426,621,909,925,1006,1161,1398,1548,1549,1592,1603,1880,1898,2047,2355,2477]
PRIMARY=[397,408,634,771,839,859,893,900,901,905,914,922,924,926,928,930,934,941,
         1007,1015,1021,1024,1318,1325,1517,1557,1562,1571,1572,1573,1583,1589,
         *range(1595,1609),1698,1722,1800,1851,1903,1913,1973,1974,2185,2186,
         2312,2320,2332,2345,2348,2351,*range(2353,2363),2364,2388,2451,2555,2615]

def plates(folder,until):
    camera=Film(SETTINGS['width'],SETTINGS['spatial'],SETTINGS['edition'])
    gate=Gate(width=390,heavy=False)
    times=[]
    stills=folder/'plates'
    stills.mkdir(exist_ok=True,parents=True)
    identity=inputs()[0]['hash']
    frames=set(STILLS)|set(PRIMARY)
    extra=sorted(gate.frames-frames)
    for k in sorted(frames)+extra:
        if time.monotonic()>=until:break
        budget(ROOT)
        start=time.monotonic()
        value=camera.frame(k,SETTINGS['temporal'])
        duration=time.monotonic()-start
        gate.feed(k,value)
        times.append(dict(frame=k,camera_sec=round(duration,5),
                    exposures=time_samples(k,SETTINGS['temporal']),sha256=hashlib.sha256(value).hexdigest()))
        if k in STILLS:
            Image.fromarray(value).save(stills/(str(k)+'.png'),compress_level=1)
        if len(times)%20==0:print('Native samples',len(times),k,duration,report(ROOT),flush=True)
    gate.save(folder/'view')
    assert inputs()[0]['hash']==identity
    grouped=defaultdict(list)
    for r in times:grouped[r['exposures']].append(r['camera_sec'])
    stat={n:dict(count=len(values),median=float(np.median(values)),
                   slow=float(np.quantile(values,.9))) for n,values in grouped.items()}
    save(folder/'camera.json',dict(input=identity,settings=SETTINGS,native_seconds=stat,samples=times))
    print('Sample count and median cost',stat,flush=True)
    return len(times)

def check(name,folder,args,until):
    if name=='continuity':
        preservation(folder,args.test)
    elif name=='hinge':
        from hinge_proof import proof
        proof(gate=960,method=5,tag=args.out+'-hinge')
    elif name=='motion':
        from tracking import track
        from mechanics import Inspector
        track(directory='research/'+args.out+'/motion',inspector=Inspector())
    elif name=='program':
        from print_match import inspect,models
        inspect(filename=args.out+'/program')
        models(folder/'program')
        # If time remains on this ticket, check the program as it appears
        # in the actual editor and while each set of folds is revealed.
        # Prioritize the real SVG geometry over the optional light test.
        gc.collect()
        begin=time.monotonic()
        room=until-begin-2.
        if room>24.:
            from finishing import test
            test(ROOT/'research/precision',begin,room)
    elif name=='spacing':
        from spacing import report
        report(390,args.out)
        import fit
        fit.report(args.out)
        from contact import verify
        trace=verify(folder,'draft-a')
        assert trace['largest_frame_difference']<=.51
    elif name=='levels':
        from monitoring import profile
        profile('draft-a')
    elif name=='plates':
        plates(folder,until)
    else:raise ValueError(name)
def main(args):
    folder=ROOT/'research'/valid(args.out)
    folder.mkdir(exist_ok=True,parents=True)
    clock=time.monotonic()
    until=clock+args.seconds
    failures=[]
    jobs=[]
    for name in args.check:
        if time.monotonic()>=until:break
        start=time.monotonic()
        print('Run',name,report(ROOT),flush=True)
        try:
            check(name,folder,args,until)
        except Exception as e:
            traceback.print_exc()
            failures.append([name,repr(e)])
        elapsed=time.monotonic()-start
        jobs.append(dict(check=name,elapsed=round(elapsed,3)))
        print('Completed',name,round(elapsed,2),report(ROOT),flush=True)
        gc.collect()
    record=dict(results=jobs,failed=failures,seconds=round(time.monotonic()-clock,3),checks=args.check)
    save(folder/'results.json',record)
    print(record,flush=True)
    if failures:raise RuntimeError(failures)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',default='preflight')
    parser.add_argument('--test',default='selection-b')
    parser.add_argument('--seconds',type=int,default=175)
    parser.add_argument('--check',nargs='+',default=['continuity','hinge','motion','program','spacing','plates'])
    main(parser.parse_args())
