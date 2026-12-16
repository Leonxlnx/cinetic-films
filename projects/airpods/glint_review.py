"""Check both sides of the reflected-light cut in the scored comparisons."""
from glint import *
import glint_path as calibration
from glint_motion import START
from masterplan import save
from PIL import ImageDraw
import json,argparse,subprocess as sp
import soundfile as sf
from scipy import signal

KEYS=[2204,2211,2215,2216,2219,2224,2229]
def project_center(camera,style,k,lag=0.):
    origin,lane,speed,sigma=LANES[style]
    delta=k-2216.
    if delta<0.:
        return calibration.location(camera,k,origin-speed*(delta-lag),lane)[0]*2.
    h,d,m,*_=closing(k/60./BEAT)
    model=m[1+style]
    xyz=np.array(source_strip(T(0,0,-d)@model,delta-lag,style)[1])
    return xyz[:2]*d*1080./(-xyz[2]*h)*[1.,-1.]+[960.,540.]

def points(folder,name):
    camera=calibration.camera()
    data=json.loads((folder/(name+'.json')).read_text('utf8'))
    style=data['version']
    records=[]
    for q in data['measurements']:
        budget(HERE)
        f=q['frame']
        if q['support']<170 or q['peak']<35:continue
        point=np.array([q['cx'],q['cy']])
        offsets=np.arange(-2.,4.51,.125)
        plan=np.stack([project_center(camera,style,f,l) for l in offsets])
        dist=np.linalg.norm(plan-point,axis=1)
        best=np.argmin(dist)
        records.append(dict(frame=f,measured=point.tolist(),predicted=np.round(plan[16],3).tolist(),
             brightest_green=q['peak'],area=q['support'],lag=round(float(offsets[best]),3),distance=round(float(dist[best]),3)))
    w={q['frame']:q for q in records}
    vec=lambda k,key:np.array(w[k][key])-np.array(w[k-1][key])
    shift={}
    for key in ('measured','predicted'):
        shift[key]=[np.round(vec(k,key),3).tolist() for k in [2215,2216,2217]]
    high=max((q for q in records if q['frame']>=2216),key=lambda q:q['area'])
    stats=dict(advance=shift,peak_area_frame=high['frame'],
        median_crossing_error=round(float(np.median([q['distance'] for q in records])),3),
        max_crossing_error=max(records,key=lambda q:q['distance']))
    print(name,stats,flush=True)
    return dict(**stats,frames=records)
def photos(path):
    expr='+'.join(f'eq(n\\,{k-START})' for k in KEYS)
    vf='select='+expr+',scale=960:270:flags=lanczos+full_chroma_int+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2','-i',str(path),'-an',
         '-vf',vf,'-fps_mode','passthrough','-frames:v',str(len(KEYS)),'-threads','2','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
    data=sp.check_output(cmd)
    return np.frombuffer(data,'u1').reshape(len(KEYS),270,960,3)
def board(folder):
    rim=photos(folder/'rim.mp4')
    lid=photos(folder/'lid.mp4')
    page=Image.new('RGB',(1464,294*len(KEYS)+6),(12,13,16));pen=ImageDraw.Draw(page)
    for i,k in enumerate(KEYS):
        for j,(im,tag) in enumerate([(rim[i,:,:480],'A'),(rim[i,:,480:],'B    /    Front bevel'),(lid[i,:,480:],'C    /    Lid rim')]):
            x=6+j*486;y=6+i*294
            page.paste(Image.fromarray(np.ascontiguousarray(im)),(x,y))
            pen.text((x+1,y+272),f'f{k}      {tag}',fill=(209,220,224))
    page.save(folder/'choice.jpg',quality=97,subsampling=0)
def dynamics():
    x,rate=sf.read(HERE/'monitor.wav',start=2177*800,frames=81*800,dtype='float32')
    def high(order,freq,kind,a,b):
        y=signal.sosfilt(signal.butter(order,freq,kind,fs=rate,output='sos'),x,axis=0)
        e=np.mean(y.reshape(81,800,2)**2,axis=(1,2))
        return int(np.argmax(e[a-2177:b-2177])+a)
    return dict(rise=high(2,3400,'highpass',2189,2212),low=high(4,135,'lowpass',2212,2229),
                top=high(2,3400,'highpass',2230,2240))
def main(folder):
    a=points(folder,'rim')
    b=points(folder,'lid')
    audio=dynamics()
    print('Frequency accents',audio)
    save(folder/'registration.json',dict(rim=a,lid=b,accents=audio))
    board(folder)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--folder',default='glint-b')
    a=p.parse_args()
    main(HERE/a.folder)
