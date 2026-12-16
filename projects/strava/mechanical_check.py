"""Sun to pilot registration, cycling detail and shutter consistency."""
from inspection import *
from lightstudy import fcam,spot,guide
from pilot_audit import detect
from rimlight import lower
from render import clock_time,BEAT
def hotspot(frame,point):
    x,y=np.rint(point).astype('int32')
    im=frame[y-56:y+56,x-56:x+56,:].astype('float32')
    heat=np.maximum(.0,np.min(im,axis=2)-232.)**1.45
    if heat.sum()<1.:return np.asarray([0.,0.]),0.
    yy,xx=np.indices(heat.shape)
    p=np.asarray([(xx*heat).sum(),(yy*heat).sum()])/heat.sum()+[x-55.5,y-55.5]
    return p,float(heat.sum())
def stack(data,n=4):
    return np.vstack([np.hstack(data[i:i+n]) for i in range(0,len(data),n)])
def inspect(video,out):
    data=json.loads(video.with_suffix('.json').read_text('utf8'))
    frames=[k for start,stop in data['segments'] for k in range(start,stop)]
    cells=[]
    detail=[]
    sun=[]
    values=[]
    emitter=np.asarray([.208014196,.551670567,-.807706431])
    aim=guide()
    records=[]
    crank=[]
    for index,im in decode(video,0,len(frames)):
        k=frames[index]
        t=clock_time(k)[0]
        if k in (3,19,33,51,223,237,251,276,286,294,301,305,309,312,315,317,320,322,324,326,
                1840,1849,1862,1868,1888,1895,1897,1901,1904,1908,1909,1916):
            tile=cv.resize(im,(320,180),interpolation=cv.INTER_AREA)
            cells.append(np.vstack([bar(320,'Frame  '+str(k)),tile]))
        if k in (14,246,308,315,325,1901,1908,1909):
            save(im,out.with_name(out.stem+f'-f{k}.png'))
        if 240<=k<252:
            tile=im[352:528,827:1155]
            detail.append(np.vstack([bar(328,str(k)),tile]))
        if 305<=k<321:
            tile=im[574:1030,1230:1910]
            thumb=cv.resize(tile,(340,228),interpolation=cv.INTER_AREA)
            crank.append(np.vstack([bar(340,str(k)),thumb]))
        if 1894<=k<1914:
            tile=centerCrop(im,aim,288,208)
            sun.append(np.vstack([bar(288,str(k)),tile]))
        if 1885<=k<1909:
            b=t/BEAT
            pose=lower(fcam(k),b,-36.)
            expected=spot(pose,emitter)
            bright,energy=hotspot(im,expected)
            records.append([k,*expected,*bright,energy])
        if k==1909:
            measured,score,err=detect(im[:,:,::-1],aim,16.8)
            print('Marker',measured.round(2),score,err)
            edge=np.asarray(records[-1][3:5])
            print('Emitter',edge.round(2),'gap',np.linalg.norm(edge-measured))
    save(stack(cells),out.with_suffix('.jpg'))
    save(stack(detail),out.with_name(out.stem+'-chain.png'))
    save(stack(sun),out.with_name(out.stem+'-light.png'))
    save(stack(crank),out.with_name(out.stem+'-pedal.png'))
    np.savetxt(out.with_name(out.stem+'-light.csv'),np.asarray(records),header='Frame,x,y,decoded_x,decoded_y,energy',fmt='%.5f',comments='',delimiter=',')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='v3f')
    p.add_argument('--samples',type=int,default=6)
    o=p.parse_args()
    inspect(V/f'{o.key}-dynamics-1920-{o.samples}.mp4',V/f'{o.key}-dynamics')

