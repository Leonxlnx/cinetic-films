"""Inspect the decoded red and green stripe transition on a small display.

The independent plane model maps adjacent frames into the center camera.
The residual contains focus changes, image interpolation, camera exposure
and codec errors. It is an inspection aid, not a perceptual quality rating.
"""
from pathlib import Path
import sys,json,subprocess as sp,argparse
sys.path.insert(0,str(Path(__file__).parents[1]))
from space import *
from optics import camera
W,H=384,216
Y,X=np.mgrid[:H,:W].astype('f')
POINTS=np.float32([[-.5,-.5],[W-.5,-.5],[W-.5,H-.5],[-.5,H-.5]])
CORNERS=((-960.,-540.),(960.,-540.),(960.,540.),(-960.,540.))
def view(f):
    sample,*_=camera(beat(f))
    points=np.float32([sample(*corner) for corner in CORNERS])
    return cv.getPerspectiveTransform(POINTS,points)
def coordinates(matrix,x=X,y=Y):
    p=matrix.astype('f')
    z=1./(p[2,0]*x+p[2,1]*y+p[2,2])
    return (p[0,0]*x+p[0,1]*y+p[0,2])*z,(p[1,0]*x+p[1,1]*y+p[1,2])*z
def width(file):
    return int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-of','csv=p=0','-show_entries','stream=width',str(file)]).strip())
def frames(file,l,r,*,native=False):
    w=width(file);h=w*9//16
    # Seek to an integer second and trim exact frames. A fractional seek
    # rounded to microseconds could miss a boundary in a 60 Hz stream.
    second=l//60
    trim=f'trim=start_frame={l-second*60}:end_frame={r-second*60},setpts=PTS-STARTPTS,'
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','1',
         '-ss',str(second),'-i',str(file),'-an','-vf',
         trim+f'scale={w}:{h}:in_color_matrix=bt709:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24',
         '-threads:v','1','-frames:v',str(r-l),'-fps_mode','passthrough','-f','rawvideo','-']
    pipe=sp.Popen(cmd,stdout=sp.PIPE)
    for i in range(l,r):
        if i%10==0:guard.budget(C,10)
        raw=pipe.stdout.read(w*h*3)
        if len(raw)!=w*h*3:raise EOFError(f'Frame {i} missing')
        bgr=np.frombuffer(raw,'u1').reshape(h,w,3)
        yield i,bgr if native else cv.resize(bgr,(W,H),interpolation=cv.INTER_AREA)
    if pipe.stdout.read(1) or pipe.wait():raise OSError('Decoder error')
def softmap(a,b,x):
    k=np.clip((x-a)/(b-a),0.,1.)
    return k*k*(3.-2.*k)
def stats(f,pics):
    hm,h,hp=(view(f+k) for k in (-1,0,1))
    u,v=coordinates(h)
    u0,v0=coordinates(hm)
    u1,v1=coordinates(hp)
    sx,sy=coordinates(h,X+1.,Y)
    tx,ty=coordinates(h,X,Y+1.)
    density=np.maximum(3.*np.hypot(sx-u,tx-u),1.36*np.hypot(sy-v,ty-v))
    pitch=1./np.maximum(1.e-6,density)
    motion=.5*np.maximum(np.abs(u1-u0),.31*np.abs(v1-v0))
    risk=np.maximum(softmap(.41,.89,motion),softmap(1.54,.8,pitch))
    def signal(frame):
        # Half of the peak-to-peak R-G color difference.
        c=(pics[frame][:,:,2].astype('f')-pics[frame][:,:,1])/510.
        return c-cv.GaussianBlur(c,(11,11),1.65)
    a,c,b=map(signal,(f-1,f,f+1))
    def warp(matrix,scan):
        x,y=coordinates(np.linalg.inv(matrix)@h)
        valid=(x>=2)&(x<=W-3)&(y>=2)&(y<=H-3)
        return cv.remap(scan,x,y,cv.INTER_CUBIC),valid
    lo,maskA=warp(hm,a)
    hi,maskB=warp(hp,b)
    ok=maskA&maskB
    residual=c-.5*(lo+hi)
    plain=c-.5*(a+b)
    def rms(field):return round(float(np.sqrt(np.mean(field[ok]**2))),6)
    result=dict(frame=f,seconds=round(f/FPS,5),projected_stripe=round(float(np.median(pitch)),4),
                risk_area=round(float(np.mean(risk[ok])),4),remaining_chroma=rms(c),
                motion_compensated=rms(residual),exposed_chroma=rms(c*risk),exposed_residual=rms(residual*risk),
                fixed_pixel_residual=rms(plain))
    diagnostic=np.uint8(np.clip(np.abs(residual)*ok*640.,0.,255.))
    return result,diagnostic
def collect(path,name,l=139,r=176):
    pics=dict(frames(path,l-1,r+1))
    data=[];strip=[]
    for f in range(l,r):
        row,diagnostic=stats(f,pics)
        data.append(row)
        if f in (143,146,149,152,155,158,161,164,167,170):
            strip.append(np.hstack((pics[f],cv.cvtColor(diagnostic,cv.COLOR_GRAY2BGR))))
    folder=C/'lens-test';folder.mkdir(exist_ok=True)
    import motion
    motion.lens(pics,folder,name+'-turn')
    (folder/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    if len(strip)==10:
        board=np.vstack([np.hstack(strip[i:i+2]) for i in range(0,len(strip),2)])
        cv.imwrite(str(folder/(name+'.png')),board,[cv.IMWRITE_PNG_COMPRESSION,1])
    summary=dict(name=name)
    for key in ('remaining_chroma','motion_compensated','exposed_chroma','exposed_residual'):
        summary[key]=round(sum(line[key]**2 for line in data),6)
    summary['peak_location']=max(data,key=lambda d:d['exposed_residual'])['frame']
    print(summary,flush=True)
    return summary
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('paths',nargs='+',type=Path)
    opt=args.parse_args()
    for path in opt.paths:collect(ROOT/path,path.stem)
