"""Playback test through a small, re-encoded display and quiet mono fold.

Run this after the assembled movie has passed native checks. Creative material
and color remain untouched. Only the diagnostic copy is scaled and filtered.
"""
from pathlib import Path
import sys,subprocess,argparse,json,math
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
from guard import gentle,budget
gentle()
from masterplan import file_hash,save,timing,info,LENGTH
from vision import sample
from PIL import Image,ImageDraw
from readability import Titles,evaluate
from soundmap import decoded,summary
from scipy import signal
from selector_track import run as track_selector
import cv2 as cv
import numpy as np
cv.setNumThreads(2)

RATE=48000
TITLES=[
 ('Rush hour.',124,228),('Active Noise, Cancellation.',733,927),
 ('Your song, takes over.',1958,2192),('@AirPods Pro 3',2440,LENGTH)]
FRAMES=[0,67,123,124,165,307,337,427,430,431,518,575,614,617,634,676,677,703,
        775,801,845,928,984,1037,1058,1105,1206,1277,1378,1411,1510,1661,1745,
        1814,1863,1916,2024,2088,2215,2216,2280,2326,2342,2404,2405,2452,2515,2645]

def encode(path,out):
    master=decoded(path)
    y=master.mean(1)
    for count,hz,kind in ((2,215,'highpass'),(4,7200,'lowpass')):
        sos=signal.butter(count,hz,kind,fs=RATE,output='sos')
        y=signal.sosfilt(sos,y).astype('f4')
    y*=np.float32(10.**(-16./20.))
    convert='scale=384:216:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv'
    convert+=',format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1'
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2','-i',str(path),
         '-f','f32le','-ac','1','-ar',str(RATE),'-i','pipe:0','-map','0:v:0','-map','1:a:0','-vf',convert,
         '-c:v','libx264','-preset','fast','-threads','4','-crf','15','-colorspace','bt709',
         '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','112k','-ac','1',
         '-movflags','+faststart',str(out)]
    subprocess.run(cmd,input=np.ascontiguousarray(y).tobytes(),check=True)
    clock=timing(out)
    v,a=info(out)
    assert a['channels']==1 and [v['width'],v['height']]==[384,216] and v['avg_frame_rate']=='60/1'
    return dict(video=v,audio=a,timing=clock,
        filter=dict(highpass_hz=215,lowpass_hz=7200,attenuation_db=-16.,mono='equal average'),
        original=[summary(master,a,b) for a,b in [(9.9,10.18),(10.245,10.265),(10.31,10.62),
                 (12.,12.26),(12.48,12.69),(16.31,16.56),(38.72,38.85),(39.,39.13),(40.,40.16),(43.95,44.1)]])
def contact(views,output,rows=4):
    items=sorted(views)
    for n,start in enumerate(range(0,len(items),4*rows)):
        selected=items[start:start+4*rows]
        board=Image.new('RGB',(1568,246*math.ceil(len(selected)/4)),(12,13,16));pen=ImageDraw.Draw(board)
        for j,k in enumerate(selected):
            x=4+j%4*392;y=4+j//4*246
            board.paste(Image.fromarray(views[k]),(x,y))
            pen.text((x+1,y+219),f'f{k}      {k/60:5.3f}s',fill=(194,202,216))
        board.save(output/f'phone-{n+1}.png',compress_level=2)

def watch(file,folder):
    # A title is complete only when the intended lines all reach their
    # defined reveal and opacity. Check every frame of the useful hold.
    labels=Titles(384)
    holds={text:[] for text,a,b in TITLES};expected={}
    for text,a,b in TITLES:
        for i in range(a,b):
            budget(BASE)
            value,mask=labels.draw(i)
            if value!=text:continue
            holds[text].append(i)
            expected[i]=text
        if not holds[text]:raise ValueError(('Missing full title',text))
    targets=sorted(set(FRAMES+list(expected)))
    views={};stats=[]
    for k,rgb in sample(file,targets,384):
        budget(BASE)
        if k in FRAMES:views[k]=rgb.copy()
        if k not in expected:continue
        value,mask=labels.draw(k)
        metric=evaluate(rgb,mask)
        stats.append(dict(frame=k,copy=value,**metric))
    samples={}
    for text,frames in holds.items():
        data=[r for r in stats if r['copy']==text]
        minimum=min(data,key=lambda q:q['ratio_p05'])
        samples[text]=dict(first=frames[0],last=frames[-1],consecutive=len(frames)==frames[-1]-frames[0]+1,
             duration=round(len(frames)/60.,3),lowest_contrast_p05=minimum['ratio_p05'],
             lowest_frame=minimum['frame'],pixels=minimum['extent'])
    contact(views,folder)
    save(folder/'phone-holds.json',dict(titles=samples,frames=stats))
    return samples
def main(name,proof):
    movie=BASE/(name+'.mp4')
    folder=BASE/proof;folder.mkdir(parents=True,exist_ok=True)
    digest=file_hash(movie)
    diagnostic=folder/'quiet-phone.mp4'
    data=encode(movie,diagnostic)
    print('Quiet diagnostic',diagnostic.name,flush=True)
    samples=watch(diagnostic,folder)
    print('Type holds',samples,flush=True)
    track_selector(movie,folder,0,1920)
    track_selector(diagnostic,folder,0,384)
    data.update(name=movie.name,source_sha256=digest,diagnostic_sha256=file_hash(diagnostic),holds=samples)
    save(folder/'projection.json',data)
    if file_hash(movie)!=digest:raise ValueError('The film changed during verification')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='master-a')
    p.add_argument('--proof',default='audit-master-a')
    a=p.parse_args()
    main(a.name,a.proof)
