"""A 0.1 second controlled comparison on the pressure point.

Short crop GOPs differ from the actual master. Keep this experiment distinct
from the actual-frame check in chroma_limit.py. Sizes apply only to the clip.
"""
from pathlib import Path
from argparse import ArgumentParser
import sys,json,subprocess as sp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from chroma_limit import differences
from common import *
from verify_frames import save,load_frame,Y
cv.setNumThreads(1)
X,Y0,W,H=736,176,720,640
RUNS=(
    ('13',[]),('10',[]),('13-grain',['-tune','grain']),
    ('13-alt',['-x264-params','chroma-qp-offset=-3:aq-mode=3']),
)
FIRST=2033
LAST=2038
def codec(clip,quality,extras):
    # All clips encoded and decoded in pipes. No collateral compression.
    graph='scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    decode='scale=flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'
    base=['ffmpeg','-hide_banner','-v','error','-threads','1','-filter_threads','1']
    enc=sp.check_output([*base,'-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60',
          '-i','pipe:0','-an','-vf',graph,'-c:v','libx264','-preset','fast','-threads','1',
          '-crf',quality.split('-')[0],*extras,'-f','h264','pipe:1'],input=clip.tobytes())
    result=sp.check_output([*base,'-f','h264','-i','pipe:0','-an','-vf',decode,'-threads','1',
          '-f','rawvideo','pipe:1'],input=enc)
    return np.frombuffer(result,np.uint8).reshape(clip.shape),len(enc)
def masks(a):
    yellow=.5*(a[:,:,0].astype('f')+a[:,:,1])-a[:,:,2]
    footprint=(yellow>61).astype('uint8')
    edge=cv.morphologyEx(footprint,cv.MORPH_GRADIENT,np.ones((7,7),np.uint8))>0
    inner=cv.erode(footprint,np.ones((13,13),np.uint8))>0
    for m in (edge,inner):
        m[:8]=False;m[-8:]=False;m[:,:8]=False;m[:,-8:]=False
    return {'yellow_edge':edge,'ball_interior':inner}
def low(img,w=W//5,h=H//5):
    return cv.resize(img,(w,h),interpolation=cv.INTER_AREA)
def assess(frame,ref,trial):
    record={'frame':frame}
    for name,p in masks(ref).items():record[name]=differences(ref,trial,p)
    x,y=low(ref),low(trial)
    d=np.abs(x.astype('f')-y)
    record['phone_delta_mae']=round(float(np.mean(d)),4)
    record['phone_delta_p99']=round(float(np.percentile(d,99)),4)
    return record
def run(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    clip=[]
    for f in range(FIRST,LAST+1):
        guard.budget(ROOT)
        p=load_frame(folder/'witness'/f'{f:04d}.png')
        clip.append(p[Y0:Y0+H,X:X+W].copy())
    ref=np.stack(clip);results={};renditions=[ref]
    for name,extras in RUNS:
        guard.budget(ROOT)
        trial,n=codec(ref,name,extras)
        renditions.append(trial)
        rows=[assess(i+FIRST,x,y) for i,(x,y) in enumerate(zip(ref,trial))]
        vals=lambda k,z:round(float(np.median([r[k][z] for r in rows])),4)
        rel={'h264_bytes':n,'interior_r':vals('ball_interior','retained_luma_detail_correlation'),
             'interior_power':vals('ball_interior','luma_detail_rms_ratio'),
             'edge_luma_delta':vals('yellow_edge','luma_rms_delta'),
             'edge_chroma_delta':vals('yellow_edge','yellow_rms_delta'),
             'phone_delta_p99':round(float(np.median([r['phone_delta_p99'] for r in rows])),4)}
        print(name,rel,flush=True)
        results[name]={'extra_args':extras,'medians':rel,'frames':rows}
    txt={'source':str(folder.name),'limit':'0.10 s crop at 720x640, standalone GOP, not the master',
         'xywh':[X,Y0,W,H],'speed':'fast','columns':['source',*results],'tests':results}
    (out/'rate.json').write_text(json.dumps(txt,indent=2),encoding='utf-8')
    width=274
    board=np.full((575,len(renditions)*(width+4)-4,3),23,np.uint8)
    for i,strip in enumerate(renditions):
        x=i*(width+4);pic=strip[2036-FIRST]
        board[:214,x:x+width]=pic[108:322,156:156+width]
        board[218:432,x:x+width]=pic[320:534,302:302+width]
        left=x+(width-W//5)//2
        board[440:440+H//5,left:left+W//5]=low(pic)
    save(out/'rate.png',board)
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('folder',type=Path);a.add_argument('out',type=Path)
    p=a.parse_args()
    run(p.folder,p.out)
