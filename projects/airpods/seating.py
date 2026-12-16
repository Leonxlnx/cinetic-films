"""High-resolution mechanical, lighting and timing proof of the case action."""
from render import *
from dailies import Strip,decoded
from build import info
from cavity import Surface,sample
from split_edges import joined
from refrain import comparison,adjust
import argparse,json,cv2 as cv
cv.setNumThreads(2)

def physical(folder):
    with np.load(ASSETS/'airpods.npz') as data:
        points,material=sample(joined(data['part1']),5600)
        body=Surface(joined(data['part2']))
        lid=Surface(joined(data['part3']))
    def test(target,m):
        p=points@m[:3,:3].T+m[:3,3]
        a=target.signed(p,16)
        low=int(a.argmin())
        return dict(mm=round(10.*float(a[low]),4),below_01_mm=int((a<-.01).sum()),below_025_mm=int((a<-.025).sum()),
                    closest=p[low].round(5).tolist(),material=int(material[low]))
    results=[]
    for slide in [.86,.64,.53,.42,.33,.23,.19,.17,.15,.13,.11,.09,.06,.04,.021,.01,.004,.0]:
        budget(HERE)
        mat=approach(1,slide)
        before=test(body,approach(1,slide,False))
        result=dict(slide=slide,old=before,body=test(body,mat),lid=test(lid,mat))
        print(slide,'old',before['mm'],before['below_01_mm'],'body',result['body']['mm'],result['body']['below_01_mm'],
              'lid',result['lid']['mm'],result['lid']['below_01_mm'],flush=True)
        results.append(result)
    for k in range(2384,2406):
        budget(HERE)
        b=k/FPS/BEAT
        h,d,m,*_=closing(b,True)
        mat=np.linalg.inv(m[3])@m[1] if 1 in m else np.linalg.inv(case(T(),.0)[3])@approach(1,.0)
        record=dict(frame=k,lid=test(lid,mat))
        results.append(record)
    checks=[]
    for i,peak in enumerate([2326,2342]):
        for k in range(peak-30,peak+14):
            b=k/FPS/BEAT
            old=seat(b,i,False)*47.
            new=seat(b,i,True)*47.
            checks.append(dict(frame=k,ear=i,old_height_mm=round(old,5),height_mm=round(new,5)))
    report=dict(screen='Nearest triangle normal projection, excluding the stylized metal contacts',
                samples=len(points),metrics=results,approach=checks)
    (folder/'cavity.json').write_text(json.dumps(report,indent=2),'utf8')
    print('Worst lid projection',min(x['lid']['mm'] for x in results),flush=True)

def plates(path,folder,first):
    plates=[Strip('entry',range(2277,2357,4),330,4),
            Strip('first-seat',range(2317,2333),356,4,box=(493,297,849,579)),
            Strip('next-seat',range(2333,2349),356,4,box=(1075,297,1431,579)),
            Strip('closure',range(2395,2411),350,4,box=(781,263,1131,523)),
            Strip('recess',range(2396,2416),320,4),
            Strip('exit',[2412,2422,2430,2446,2454,2462,2482,2493],352,4)]
    frames=[2277,2307,2311,2324,2326,2332,2341,2342,2345,2359,2388,2395,2402,2403,2404,2405,2411,2470]
    gray=None;activity=[]
    for j,rgb in decoded(path):
        k=first+j
        for plate in plates:
            plate.add(k,rgb)
        if k in frames:Image.fromarray(rgb).save(folder/f'f{k}.png',compress_level=2)
        a=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
        if gray is not None:
            v=cv.absdiff(a,gray)
            activity.append(dict(frame=k,screen=round(float(v.mean()),4),left=round(float(v[295:563,489:950].mean()),4),
                                 right=round(float(v[295:563,978:1439].mean()),4)))
        gray=a
    for plate in plates:plate.save(folder)
    (folder/'activity.json').write_text(json.dumps(activity,indent=2),'utf8')
    print('Peak changes',sorted(activity,key=lambda x:x['screen'],reverse=True)[:5],flush=True)

def run(args):
    folder=HERE/args.name;folder.mkdir(exist_ok=True,parents=True)
    physical(folder)
    first,stop=2224,2496
    movie=folder/'dock.mp4'
    if not args.only_proofs:
        camera=Film(1920,4)
        adjust(camera,-.94)
        options=argparse.Namespace(out=str(movie),first=first,stop=stop,
            crf=14,temporal=7,sound='monitor.wav',stride=1)
        render(camera,options)
    print(info(movie),flush=True)
    comparison(movie,folder/'side-by-side.mp4',first,stop-first)
    plates(movie,folder,first)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='dock-g')
    p.add_argument('--only-proofs',action='store_true')
    run(p.parse_args())
