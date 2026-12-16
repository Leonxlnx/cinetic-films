"""Verify Play and the display edge from decoded native-resolution pictures."""
from inspection import *
from crest import dry
from pilot_audit import projected,pilot_track,detect
from render import clock_time,BEAT
from sequence import deviceCut
from bridge import aperture
def samples(video,start,stop,offset=0):
    for i,frame in decode(video,start-offset,stop-offset):yield i+offset,frame
def watch(video,segments,out):
    w,h,n=metadata(video)
    if w!=1920 or h!=1080:raise ValueError((w,h))
    e=dry()
    e.use(7)
    track=pilot_track(e.route)
    measures=[]
    full={}
    entries={}
    delta=[]
    check={}
    thumbnails=[]
    offset=0
    for start,stop in segments:
        previous=None
        lastxy=None
        for i,frame in samples(video,start,stop,start-offset):
            b=clock_time(i)[0]/BEAT
            if (i-694)%7==0 and 694<=i<748 or i in (977,984,988,991,994,999,1004,1010,1016,1023,1031,1043,
                                      1291,1304,1319,1334,1344,1354,1364,1386):
                tile=cv.resize(frame,(320,180),interpolation=cv.INTER_AREA)
                thumbnails.append(np.vstack([bar(320,'Frame  '+str(i)),tile]))
            if i in (708,716,982,991,1005,1035,1322,1364):
                save(frame,out.with_name(out.stem+f'-f{i}.png'))
            if 697<=i<748:
                pose=deviceCut(b)[0]
                tap=pose.project([205.2,370.9,0.])
                if i in (699,702,705,707,709,711,714,716,717,718,719,721,724,728,732,740):
                    entries[i]=np.vstack([bar(268,str(i)),centerCrop(frame,tap,268,236)])
            if 979<=i<995:
                play=deviceCut(b)[0].project([363.,758.,0.])
                full[i]=np.vstack([bar(264,str(i)),centerCrop(frame,play,264,228)])
            if i>=986:
                expected,r=projected(e,track,b)
                observed,present,err=detect(frame[:,:,::-1],expected,r)
                if i in range(1358,1370):
                    tile=centerCrop(frame,expected,300,194)
                    check[i]=np.vstack([bar(300,str(i)),tile])
                leap=np.linalg.norm(observed-lastxy) if lastxy is not None else 0.
                lastxy=observed
                measures.append([i,b,*expected,*observed,r,present,err,leap])
            if i>=1290:
                x=cv.resize(frame,(640,360),interpolation=cv.INTER_AREA)
                gray=cv.cvtColor(x,cv.COLOR_RGB2GRAY)
                if previous is not None:
                    dif=cv.absdiff(gray,previous)
                    delta.append([i,b,dif.mean(),np.quantile(dif,.98),cv.Laplacian(gray,cv.CV_32F).std()])
                previous=gray
        offset+=stop-start
    for suffix,data in [('activity',entries),('touch',full),('glass',check)]:
        if not data:continue
        cells=list(data.values())
        board=np.vstack([np.hstack(cells[i:i+4]) for i in range(0,len(cells),4)])
        save(board,out.with_name(out.stem+'-'+suffix+'.png'))
    while len(thumbnails)%4:thumbnails.append(np.zeros_like(thumbnails[0]))
    save(np.vstack([np.hstack(thumbnails[i:i+4]) for i in range(0,len(thumbnails),4)]),out.with_suffix('.jpg'))
    m=np.asarray(measures)
    np.savetxt(out.with_name(out.stem+'-marker.csv'),m,header='Frame,beat,x,y,decoded_x,decoded_y,radius,presence,error_radii,speed',
            fmt='%.6f',comments='',delimiter=',')
    d=np.asarray(delta)
    np.savetxt(out.with_name(out.stem+'-motion.csv'),d,header='Frame,beat,MAD,p98,laplacian_sigma',fmt='%.6f',comments='',delimiter=',')
    stats={}
    for lo,hi,label in [(988,1047,'Play'),(1290,1390,'Through glass')]:
        v=m[(m[:,0]>=lo)&(m[:,0]<hi)]
        report=dict(count=len(v),missing=v[v[:,7]<.025,0].astype(int).tolist(),
                    max_centroid_error_radii=round(float(v[:,8].max()),4),
                    median_centroid_error_radii=round(float(np.median(v[:,8])),4),
                    highest_speed=round(float(v[:,9].max()),3),
                    worst=int(v[v[:,8].argmax(),0]))
        stats[label]=report
        print(label,report,flush=True)
    s=d[(d[:,0]>=1358)&(d[:,0]<1370)]
    print('Handoff frame 1364',s[6].round(3),'MAD interval',s[:,2].min(),s[:,2].max())
    stats['Change near frame 1364']={'indices':s[:,0].astype(int).tolist(),'mean_gray_diff':np.round(s[:,2],5).tolist(),
                                    'laplacian_sigma':np.round(s[:,4],5).tolist()}
    out.with_suffix('.json').write_text(json.dumps(stats,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='v3d')
    p.add_argument('--samples',type=int,default=4)
    o=p.parse_args()
    video=V/f'{o.key}-bridges-1920-{o.samples}.mp4'
    data=json.loads(video.with_suffix('.json').read_text('utf8'))
    watch(video,data['segments'],V/f'{o.key}-handoff')

