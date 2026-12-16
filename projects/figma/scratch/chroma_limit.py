"""How much fine detail is lost in 4:2:0 before bitrate enters the picture?"""
from pathlib import Path
from argparse import ArgumentParser
import sys,json,subprocess as sp
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from common import *
from verify_frames import save,DETAILS,Y
cv.setNumThreads(1)
def convert(rgb,flags='bicubic'):
    h,w=rgb.shape[:2]
    base=['ffmpeg','-hide_banner','-v','error','-threads','1','-filter_threads','1','-f','rawvideo']
    raw=['-s',f'{w}x{h}','-i','pipe:0','-an']
    one=['-frames:v','1','-threads','1','-f','rawvideo','pipe:1']
    process=lambda cmd,data:sp.check_output(cmd,input=data)
    plane=process([*base,'-pix_fmt','rgb24',*raw,'-vf',
                   f'scale=flags={flags}:out_color_matrix=bt709:out_range=tv,format=yuv420p',*one],rgb.tobytes())
    assert len(plane)==h*w*3//2
    back=process([*base,'-pix_fmt','yuv420p',*raw,'-vf',
                  'scale=flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24',*one],plane)
    return np.frombuffer(back,np.uint8).reshape((h,w,3))

def differences(a,b,mask):
    def describe(q):
        y=cv.transform(q,Y).astype('f')
        chroma=.5*(q[:,:,0].astype('f')+q[:,:,1])-q[:,:,2]
        return y,chroma,y-cv.GaussianBlur(y,(7,7),.9)
    yy,cc,hp=describe(a)
    y,c,h=describe(b)
    def energy(x):return float(np.sqrt(np.mean(np.square(x[mask]))))
    return {'samples':int(mask.sum()),'luma_rms_delta':round(energy(yy-y),3),
            'yellow_rms_delta':round(energy(cc-c),3),
            'retained_luma_detail_correlation':round(float(np.corrcoef(hp[mask],h[mask])[0,1]),4),
            'luma_detail_rms_ratio':round(energy(h)/energy(hp),4)}
def run(pair,out):
    index=int(pair.stem.split('-')[-1])
    cx,cy,w,h=DETAILS[index]
    pic=cv.cvtColor(cv.imread(str(pair)),cv.COLOR_BGR2RGB)
    dx=(cx-w//2)%2;dy=(cy-h//2)%2
    a=pic[dy:h-dy,dx:w-dx].copy();b=pic[dy:h-dy,-w+dx:pic.shape[1]-dx].copy()
    assert a.shape==b.shape
    h,w=a.shape[:2]
    yellow=.5*(a[:,:,0].astype('f')+a[:,:,1])-a[:,:,2]
    footprint=(yellow>61).astype('uint8')
    edge=cv.morphologyEx(footprint,cv.MORPH_GRADIENT,np.ones((7,7),np.uint8))>0
    inner=cv.erode(footprint,np.ones((13,13),np.uint8))>0
    edge[:8]=False;edge[-8:]=False;edge[:,:8]=False;edge[:,-8:]=False
    renditions=[('source',a),('plain 420',convert(a)),('lanczos 420',convert(a,'lanczos+accurate_rnd')),('decoded',b)]
    values={}
    for name,p in renditions:
        values[name]={'detail_boundary':differences(a,p,edge),'interior':differences(a,p,inner)}
    out.mkdir(exist_ok=True,parents=True)
    (out/'color.json').write_text(json.dumps(values,indent=2),encoding='utf-8')
    board=np.full((2*214+4,4*291-3,3),23,np.uint8)
    for i,(_,pic) in enumerate(renditions):
        x=i*291
        board[:214,x:x+288]=pic[92:306,138:426]
        board[218:,x:x+288]=pic[304:518,284:572]
    save(out/'color.png',board)
    print(values,flush=True)
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('pair',type=Path);a.add_argument('out',type=Path)
    p=a.parse_args()
    run(p.pair,p.out)
