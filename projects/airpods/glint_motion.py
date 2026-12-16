"""Scored real-time comparisons of the wire and the two physical reflectors."""
from glint import *
from dailies import decoded
from masterplan import save,info,file_hash
from PIL import ImageDraw
import subprocess as sp,argparse,json
import cv2 as cv
cv.setNumThreads(2)

START=2140
STOP=2290
KEYS=[2199,2205,2210,2214,2215,2216,2217,2219,2222,2225,2229,2233]
def encoder(path,width=1920,height=540):
    filt='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1'
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{width}x{height}','-r','60','-i','pipe:0','-ss',str(START/60.),'-i',str(HERE/'monitor.wav'),
         '-t',str((STOP-START)/60.),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','256k','-ar','48000',
         '-vf',filt,'-codec:v','libx264','-preset','fast','-threads','5','-crf','12','-colorspace','bt709',
         '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(path)]
    return sp.Popen(cmd,stdin=sp.PIPE)
def study(film,folder,style,amount,name):
    actor=HERE/'master-a.mp4'
    width=1920
    output=folder/(name+'.mp4')
    proc=encoder(output)
    chips=[]
    stats=[]
    try:
        for k,rgb in decoded(actor,START,STOP):
            budget(HERE)
            if 2191<=k<=2237:
                film.set_style(0,0.)
                a=np.ascontiguousarray(film.frame(k/60.,7))
                film.set_style(style,amount)
                b=np.ascontiguousarray(film.frame(k/60.,7))
                flux=cv.subtract(b,a)
                row=dict(frame=k)
                selected=flux[:,:,1]>24
                y,x=np.nonzero(selected)
                row.update(peak=int(flux[:,:,1].max()),support=len(x))
                if len(x):
                    weights=flux[y,x,1]
                    row.update(cx=round(float(np.average(x,weights=weights)),2),
                               cy=round(float(np.average(y,weights=weights)),2),
                               extent=[int(x.min()),int(y.min()),int(x.max()),int(y.max())])
                stats.append(row)
                if k in KEYS:
                    anchor=(1185,858) if style==1 else (1125,438)
                    if k<2213:anchor=(1283,792) if style==1 else (1180,423)
                    if k>2225:anchor=(1020,926) if style==1 else (1005,450)
                    cx,cy=anchor
                    cut=np.s_[cy-126:cy+126,cx-236:cx+236]
                    chips.append((k,a[cut].copy(),b[cut].copy()))
            else:a=b=rgb
            first=cv.resize(a,(960,540),interpolation=cv.INTER_AREA)
            last=cv.resize(b,(960,540),interpolation=cv.INTER_AREA)
            frame=np.hstack([first,last])
            proc.stdin.write(np.ascontiguousarray(frame))
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Comparison encode failed')
    meta=info(output)
    assert int(meta[0]['nb_frames'])==STOP-START and int(meta[1]['channels'])==2
    for p in (0,1):
        pictured=chips[p*6:p*6+6]
        board=Image.new('RGB',(962,len(pictured)*278+6),(11,12,16));pen=ImageDraw.Draw(board)
        for i,(k,a,b) in enumerate(pictured):
            y=6+i*278
            board.paste(Image.fromarray(a),(6,y));board.paste(Image.fromarray(b),(484,y))
            pen.text((6,y+255),f'f{k}      A',fill=(207,215,221))
            pen.text((484,y+255),f'f{k}      {name}',fill=(207,215,221))
        board.save(folder/(name+f'-{p+1}.png'),compress_level=2)
    save(folder/(name+'.json'),dict(version=style,gain=amount,first=START,stop=STOP,
        hash=file_hash(output),metadata=meta,measurements=stats))
    print(name,output.name,'complete',flush=True)
def main(a):
    folder=HERE/a.folder;folder.mkdir(exist_ok=True,parents=True)
    film=Trial(1920,4)
    for code in a.style:
        name='rim' if code==1 else 'lid'
        study(film,folder,code,a.gain,name)
    if a.projection:
        print('Running mobile projection',flush=True)
        sp.run([sys.executable,str(HERE/'projection.py'),'--name','master-a','--proof','audit-master-a'],check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--style',type=int,nargs='+',default=[1,2])
    p.add_argument('--folder',default='glint-b')
    p.add_argument('--gain',type=float,default=.98)
    p.add_argument('--projection',action='store_true')
    main(p.parse_args())
