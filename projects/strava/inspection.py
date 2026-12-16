"""Inspect only decoded images. One matrix conversion, then fixed-size native crops."""
from prep import ROOT,C,cv,np,budget
from PIL import Image,ImageDraw,ImageFont
from collections import defaultdict
import subprocess as sp
from pathlib import Path
import argparse,json
V=ROOT/'review'
def metadata(path):
    stream=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-of','json','-show_streams',str(path)]))['streams'][0]
    return stream['width'],stream['height'],int(stream['nb_frames'])
def decode(path,first,last,output=None):
    """First inclusive, last exclusive. Input and output have the same cadence."""
    w,h,n=metadata(path)
    if output is None:output=(w,h)
    ow,oh=output
    if first<0 or last>n:raise ValueError((first,last,n))
    vf=f'scale={ow}:{oh}:in_color_matrix=bt709:in_range=tv:out_range=full:flags=lanczos+accurate_rnd'
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-ss',f'{first/60:.8f}','-i',str(path),'-an',
         '-filter_threads','2','-vf',vf,'-frames:v',str(last-first),'-threads','2','-f','rawvideo','-pix_fmt','rgb24','-']
    with sp.Popen(cmd,stdout=sp.PIPE,cwd=ROOT) as p:
        for i in range(first,last):
            budget(ROOT)
            data=p.stdout.read(ow*oh*3)
            if len(data)!=ow*oh*3:raise IOError((path,i))
            yield i,np.frombuffer(data,'uint8').reshape((oh,ow,3))
        if p.wait()!=0:raise IOError(path)
def save(im,file):
    rgb=Image.fromarray(np.ascontiguousarray(im,dtype='uint8'))
    rgb.save(file,quality=96,subsampling=0)
    print(file.name,rgb.size,flush=True)
def bar(w,title,h=26):
    canvas=Image.new('RGB',(w,h),(19,23,26))
    pen=ImageDraw.Draw(canvas)
    font=ImageFont.truetype(str(ROOT.parent/'assets'/'Semibold.ttf'),13)
    pen.text((6,4),title,font=font,fill=(244,244,238))
    return np.asarray(canvas)
def axis_error(v):
    if len(v)<4:return []
    speed=np.diff(np.asarray(v),axis=0)
    return np.round(np.percentile(np.abs(np.diff(speed,axis=0)),[50,90,99]),3).tolist()
def pair(video,first,last,out):
    frames=(2073,2118,2155,2182,2206,2220,2239,2250,2274,2292,2311,2348)
    board=[]
    records=[]
    prev=None
    for i,small in decode(video,0,last-first,(896,252)):
        k=i+first
        if k in frames:board.append(np.vstack([bar(896,f'Frame  {k}     /     {k/60:.2f} s'),small]))
        if prev is not None:
            e=cv.absdiff(small,prev).mean(axis=-1)
            records.append([k,float(e[:,:448].mean()),float(e[:,448:].mean())])
        prev=small
    if board:save(np.vstack(board),out.with_suffix('.jpg'))
    m=np.asarray(records,dtype='float32')
    np.savetxt(out.with_suffix('.csv'),m,header='Frame,Wide MAD,Ascent MAD',delimiter=',',comments='',fmt='%.4f')
    for s,t in ((2073,2170),(2170,2228),(2228,2262),(2262,2304),(2304,2373)):
        block=m[(m[:,0]>=s)&(m[:,0]<t)]
        if len(block):
            print(s,t,'A',float(block[:,1].mean()),'B',float(block[:,2].mean()))
def marker_measure(image,centre,radius):
    px,py=centre
    gx,gy=np.indices((240,72),dtype='float32')
    theta=gx[:,0:1]*(2.*np.pi/240.)
    radii=np.linspace(.55,1.42,72)[None,:]*radius
    u=(px-.5+np.cos(theta)*radii).astype('float32')
    v=(py-.5+np.sin(theta)*radii).astype('float32')
    samples=cv.remap(image,u,v,cv.INTER_LINEAR).astype('float32')
    white=np.min(samples,axis=-1)
    radial=(white>=149.).astype('uint8')
    distances=np.where(radial,radii,0.).max(axis=1)-radius
    valid=np.mean((np.abs(distances)<1.9).astype('float32'))
    radius_shift,spread=np.percentile(distances,[50,90])
    x=px+np.array([[-.25,.25],[-.25,.25]])*radius-.5
    y=py+np.array([[-.25,-.25],[.25,.25]])*radius-.5
    tiles=cv.remap(image,x.astype('float32'),y.astype('float32'),cv.INTER_LINEAR).astype('float32')
    white=np.mean(tiles,axis=-1)
    contrast=abs(white[0,0]+white[1,1]-white[0,1]-white[1,0])/2.
    return float(valid),float(radius_shift),float(spread),float(contrast)
def centerCrop(frame,point,w,h):
    px,py=np.rint(point).astype('int32')
    return frame[py-h//2:py+h//2,px-w//2:px+w//2]
def summit(video,offset,out,lens=7):
    from crest import dry
    from pilot_audit import pilot_track,projected
    from render import clock_time,BEAT
    w,h,total=metadata(video)
    if (w,h)!=(1920,1080):raise ValueError('This pass requires a native 1920 × 1080 decode.')
    e=dry()
    e.use(lens)
    track=pilot_track(e.route)
    cells=[]
    heroes=[]
    checks=[]
    records=[]
    scan=[]
    lo,hi=2212,2279
    for i,frame in decode(video,lo-offset,hi-offset):
        k=offset+i
        b=clock_time(k)[0]/BEAT
        point,r=projected(e,track,b)
        valid,med,p90,contrast=marker_measure(frame,point,r)
        records.append([k,b,*point,r,valid,med,p90,contrast])
        scan.append(frame[292:570,1050:1120,:].astype('float32'))
        if k in (2221,2238,2244,2252,2265):
            heroes.append(np.hstack((centerCrop(frame,point,386,300),frame[297:597,897:1483])))
        if k in (2238,2252):save(frame,out.with_name(out.stem+f'-f{k}.png'))
        if 2247<=k<2256:
            ridge=frame[352:496,929:1329]
            inn=frame[785:929,1080:1440]
            line=centerCrop(frame,point,372,144)
            cells.append(np.vstack([bar(1132,f'Frame  {k}'),np.hstack([ridge,inn,line])]))
        if 2234<=k<2266:
            tile=centerCrop(frame,point,112,112)
            checks.append(np.vstack([bar(112,str(k)),tile]))
    data=np.asarray(records)
    np.savetxt(out.with_suffix('.csv'),data,header='frame,beat,x,y,radius,coverage,radius_median_delta,radius_p90_delta,check_contrast',delimiter=',',fmt='%.5f',comments='')
    end=data[data[:,1]>=82.5]
    print('White outer edge agreement',np.quantile(data[:,5],[0,.5,1.]),'pixels radius error median',np.median(np.abs(data[:,6])),
          'contrast of final squares',np.quantile(end[:,-1],[0.,.5,1.]),flush=True)
    save(np.vstack(cells),out.with_name(out.stem+'-edges.png'))
    save(np.vstack(heroes),out.with_name(out.stem+'-surfaces.png'))
    save(np.vstack([np.hstack(checks[i:i+8]) for i in range(0,len(checks),8)]),out.with_name(out.stem+'-checkers.png'))
    a=np.stack(scan,axis=1)
    # A time-slice of a narrow vertical section through the sunlit ridge. Edge
    # position should describe a smooth arc across neighbouring frames.
    a=np.clip(a.mean(axis=2)+.5,0,255).astype('uint8')
    save(cv.resize(a,None,fx=12,fy=2,interpolation=cv.INTER_NEAREST),out.with_name(out.stem+'-ridge-time.png'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='v3c')
    p.add_argument('--first',type=int,default=2073)
    p.add_argument('--last',type=int,default=2373)
    p.add_argument('--lens',type=int,default=7)
    p.add_argument('--stage',choices=['pair','summit','both'],default='both')
    o=p.parse_args()
    if o.stage in ('pair','both'):pair(V/f'{o.key}-pair-360.mp4',o.first,o.last,V/f'{o.key}-pairs')
    if o.stage in ('summit','both'):summit(V/f'{o.key}-summit-1920.mp4',o.first,V/f'{o.key}-native',o.lens)

