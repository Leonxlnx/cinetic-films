"""Observe the full flight at a phone's width. Test whether a location-blind
blue figure detector can follow the same marker through the cut. This is a
colour-separation test, not a model of human vision, gaze or attention.
"""
from inspection import V, ROOT, budget, metadata, decode, save, bar, np, cv
from finish import write_json, digest
import argparse, csv
W,H=360,202
RESCALE=np.array([W/1920.,H/1080.])
def bank(file):
    with open(file,encoding='utf8') as f:
        return {round(float(r['frame'])):np.array([float(r['expected_x']),float(r['expected_y']),float(r['radius'])]) for r in csv.DictReader(f)}

def locate(im):
    red,green,blue=cv.split(im.astype('float32'))
    value=np.minimum(np.minimum(blue-green-23.,blue-red-58.),blue-138.)
    mask=np.maximum(value,0.)
    # One detector radius and identical thresholds in every shot.
    smooth=cv.GaussianBlur(mask,(7,7),1.)
    _,best,_,(x,y)=cv.minMaxLoc(smooth)
    if best<1.:return np.array([-1000.,-1000.]),0.,0.
    yy,xx=np.indices(mask.shape)
    d2=(xx-x)**2+(yy-y)**2
    near=mask*(d2<=10**2)
    point=np.array([np.sum(near*xx),np.sum(near*yy)])/np.sum(near)+.5
    alt=np.max(np.where(d2>12**2,smooth,0.))
    return point,float(best),float(alt)

def stats(rows):
    v=np.array(rows)
    selected=v[:,0].astype(int)
    return dict(count=len(v),no_result=selected[v[:,6]<1.].tolist(),
         outside_marker=selected[v[:,5]>1.].tolist(),max_shift_radii=round(float(np.max(v[:,5])),4),
         p95_shift_radii=round(float(np.percentile(v[:,5],95)),4),max_shift_px=round(float(np.max(v[:,4])),3),
         smallest_separation=round(float(np.min(v[:,6]-v[:,7])),3),smallest_separation_frame=int(v[np.argmin(v[:,6]-v[:,7]),0]),
         largest_shift_frame=int(v[np.argmax(v[:,5]),0]),min_diameter_px=round(float(v[:,3].min()*2.),3))

def run(movie, csv_file=None, first=None, stop=None):
    if metadata(movie)[:2]!=(1920,1080):raise ValueError('Native movie required')
    source=csv_file or V/(movie.stem+'-marker.csv')
    known=bank(source)
    begin=first or min(known)
    end=stop or max(max(known)+1,2251)
    stem=movie.stem+('-test' if first or stop else '')+'-reach'
    rows=[]
    pairs=[988,996,1019,1057,1122,1236,1298,1338,1363,1364,1554,1555,1690,1691,1799,1908,1909,1955,2104,2170,2223,2234,2242,2250]
    tiles=[];picks={}
    for f,im in decode(movie,begin,end,(W,H)):
        budget(ROOT)
        if f in pairs:tiles.append(np.vstack([bar(W,f'Frame  {f}     /     {f/60.:.2f} s'),im]))
        if f not in known:continue
        point,best,alt=locate(im)
        expected=known[f][:2]*RESCALE
        radius=known[f][2]*W/1920.
        dist=float(np.linalg.norm(point-expected))
        row=(f,*point,radius,dist,dist/radius,best,alt)
        rows.append(row)
        values=dict(weakest=best,smallest_gap=best-alt,most_distant=-dist/radius)
        for key,val in values.items():
            if key not in picks or val<picks[key][0]:
                picks[key]=(val,f,im.copy())
    if not rows:raise RuntimeError('No matching frames')
    if len(tiles)>=4:
        cols=4
        while len(tiles)%cols:tiles.append(np.zeros_like(tiles[0]))
        save(np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)]),V/(stem+'.jpg'))
    worst=[]
    for title,(_,f,im) in picks.items():worst.append(np.vstack([bar(W,f'{title}   /   Frame {f}'),im]))
    save(np.hstack(worst),V/(stem+'-worst.png'))
    report=stats(rows)
    report.update(file=movie.name,video_sha256=digest(movie),camera_points=source.name,reference_sha256=digest(source),
        output=[W,H],method='The strongest blue region in the complete downsampled frame was found without its predicted position. Its weighted centre is compared with the projected rider. No gaze inference.')
    groups={'aperture':(988,1040),'phone':(1040,1270),'through_glass':(1270,1364),'first_flight':(1364,1555),
            'chase':(1555,1691),'top_down':(1691,1800),'final_ascent':(1909,2235)}
    report['shots']={label:stats(sub) for label,(a,b) in groups.items() if (sub:=[r for r in rows if a<=r[0]<b])}
    write_json(V/(stem+'.json'),report)
    np.savetxt(V/(stem+'.csv'),np.asarray(rows),header='frame,x,y,radius,shift_px,shift_radii,peak,next_peak',
               fmt='%.5f',delimiter=',',comments='')
    print('360-wide',len(rows),'observations,',len(report['outside_marker']),'centres outside marker, maximum',
          report['max_shift_radii'],'radii, smallest blue margin',report['smallest_separation'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    p.add_argument('--csv')
    p.add_argument('--first',type=int)
    p.add_argument('--stop',type=int)
    o=p.parse_args()
    run(ROOT/o.source,ROOT/o.csv if o.csv else None,o.first,o.stop)

