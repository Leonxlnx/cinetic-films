"""Inspect the coded Y'CbCr samples directly before any RGB scaling or rounding."""
from finish import ROOT,V,write_json,digest,guard
from inspection import np,cv,metadata,save,bar
from pathlib import Path
import subprocess as sp
import argparse,hashlib
W,H=1920,1080
def native(path,first,last):
    vf=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-ss',f'{first/60:.9f}','-i',str(path),'-an',
          '-filter_threads','1','-frames:v',str(last-first),'-threads','1','-f','rawvideo','-pix_fmt','yuv420p','-']
    n=W*H
    with sp.Popen(vf,stdout=sp.PIPE,cwd=ROOT) as p:
        for i in range(first,last):
            guard.budget(ROOT)
            data=p.stdout.read(n*3//2)
            if len(data)!=n*3//2:raise IOError((path,i))
            a=np.frombuffer(data,'uint8')
            yield i,(a[:n].reshape(H,W),a[n:n+n//4].reshape(H//2,W//2),a[n+n//4:].reshape(H//2,W//2))
        if p.wait()!=0:raise IOError(path)
def limited_y(rgb):
    return cv.transform(rgb.astype('float32'),np.array([[.2126,.7152,.0722]],'float32'))*(219./255.)+16.
def to_rgb(yuv):
    yy,uu,vv=yuv
    y=(float(yy)-16.)*255./219.
    u=(float(uu)-128.)*255./224.
    v=(float(vv)-128.)*255./224.
    red=y+1.5748*v
    blue=y+1.8556*u
    green=(y-.2126*red-.0722*blue)/.7152
    return [int(np.clip(round(x),0,255)) for x in (red,green,blue)]
def median_grid(y,u,v,hot):
    return [int(np.median(y[hot])),int(np.median(u[hot[::2,::2]])),int(np.median(v[hot[::2,::2]]))]
def fit(x):
    return round(float(np.polyfit(np.arange(len(x)),np.asarray(x,'float64'),1)[0]),6)
def check(path):
    if metadata(path)!=(1920,1080,2673):raise ValueError(path.name)
    from brandcheck import target,mask
    rows=[]
    previous=None
    for i,(y,u,v) in native(path,2455,2673):
        left,right=460,1460
        top,bottom=418,662
        part=y[top:bottom,left:right]
        chroma=(u[top//2:bottom//2,left//2:right//2],v[top//2:bottom//2,left//2:right//2])
        white=cv.erode(mask(i).astype('uint8'),np.ones((13,13),'uint8'))>0
        bright=median_grid(part,*chroma,white)
        field=[int(np.median(p[160//s:260//s,190//s:290//s])) for p,s in ((y,1),(u,2),(v,2))]
        alpha=np.clip((part.astype('float32')-field[0])/(bright[0]-field[0]),0.,1.)
        w=round(float(target(i)),5)
        row=dict(frame=i,target_width=w,field=field,field_rgb=to_rgb(field),mark=bright,mark_rgb=to_rgb(bright),
                 white_area=round(float(np.sum(alpha,dtype='float64')),4),
                 native_luma_sha256=hashlib.sha256(y).hexdigest())
        if previous is not None:row['changed_pixels']=int(np.count_nonzero(part!=previous))
        previous=part.copy()
        rows.append(row)
    held=[r for r in rows if r['frame']>=2510]
    ratio=np.median([r['target_width']/np.sqrt(r['white_area']) for r in held])
    for r in rows:r['area_width']=round(float(np.sqrt(r['white_area'])*ratio),5)
    width=np.array([r['area_width']for r in held])
    target_width=np.array([r['target_width']for r in held])
    stats=dict(sha256=digest(path),orange_levels=sorted(set(tuple(r['field']) for r in rows)),
         white_levels=sorted(set(tuple(r['mark']) for r in rows)),frames_measured=len(rows),
         repeated_mark_frames=[r['frame'] for r in rows if r.get('changed_pixels')==0],
         repeated_luma_frames=[r['frame'] for j,r in enumerate(rows) if j and r['native_luma_sha256']==rows[j-1]['native_luma_sha256']],
         target_slope_px_per_frame=fit(target_width),area_slope_px_per_frame=fit(width),
         final_10_slope_px_per_frame=fit(width[-10:]),final_10_change_px=round(float(width[-1]-width[-10]),5),
         last_frame=rows[-1],method='Limited-range signal, decoded as YUV420p. Median coded levels measured well inside both fills. Width changes from frame 2510 estimated from coverage-weighted luma area, calibrated to the median nominal scale.')
    write_json(V/(path.stem+'-signal.json'),dict(**stats,frames=rows))
    print(path.name,stats,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('movie')
    check(ROOT/p.parse_args().movie)

