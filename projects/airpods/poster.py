"""Choose and extract a single untouched frame of the encoded film."""
from pathlib import Path
import sys,argparse,subprocess,json,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
from PIL import Image,ImageDraw
from build import info

HERO=[6,36,124,167,285,314,337,354,645,697,804,843,1065,1228,1369,1479,
      1547,1640,1662,1712,1757,1794,1815,1835,1848,1871,1932,2086,
      2216,2258,2309,2345,2385,2402,2471,2550]
def contact(views,out,columns,width=384):
    h=width*9//16
    height=(len(views)+columns-1)//columns
    board=Image.new('RGB',(columns*(width+6)+6,height*(h+25)+6),(12,13,16))
    pen=ImageDraw.Draw(board)
    for i,(tag,frame) in enumerate(views):
        budget(HERE)
        x=6+(i%columns)*(width+6)
        y=6+(i//columns)*(h+25)
        board.paste(frame.resize((width,h),Image.Resampling.LANCZOS),(x,y))
        pen.text((x+1,y+h+3),tag,fill=(211,214,220))
    board.save(out,quality=95,subsampling=0)
def early():
    files=[*(f'street-g/f{k}' for k in [7,40,81,124,152,301,329,337]),
           'lens-c/hero-824','lens-e/f1037','lens-c/hero-1261','refrain-f/f1695',
           *(f'street-g/f{k}' for k in [1716,1766,1791,1814,1835,1850]),
           'refrain-f/f2216','lens-c/hero-2554']
    frames=[]
    for name in files:
        budget(HERE)
        with Image.open(HERE/(name+'.png')) as im:
            frames.append((name,im.resize((384,216),Image.Resampling.LANCZOS)))
    contact(frames,HERE/'looks.jpg',4)
def page(name):
    from vision import sample
    frames=[(f'f{k}      {k/60:.3f}s',Image.fromarray(p)) for k,p in sample(HERE/(name+'.mp4'),HERO,512)]
    for i in [0,1]:
        contact(frames[18*i:18*(i+1)],HERE/(name+f'-looks-{i}.jpg'),3,width=464)
def single(name,frame):
    from dailies import decoded
    src=HERE/(name+'.mp4')
    meta=info(src)[0]
    assert (meta['width'],meta['height'],meta['color_space'],meta['avg_frame_rate'])==(1920,1080,'bt709','60/1')
    assert 0<=frame<int(meta['nb_frames'])
    path=HERE/'poster.jpg' if name=='final' else HERE/(name+'-poster.jpg')
    for k,color in decoded(src,frame,frame+1):
        assert k==frame
        image=Image.fromarray(color)
        image.save(path,quality=97,subsampling=0,optimize=True)
    with Image.open(path) as check:assert check.size==(1920,1080)
    stamp=dict(frame=frame,seconds=round(frame/60.,6),name=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print(stamp,flush=True)
    folder=HERE/'parts'/name
    if folder.is_dir():(folder/'poster.json').write_text(json.dumps(stamp,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='final')
    p.add_argument('--frame',type=int)
    p.add_argument('--looks',action='store_true')
    p.add_argument('--early',action='store_true')
    args=p.parse_args()
    if args.early:early()
    if args.looks:page(args.name)
    if args.frame is not None:single(args.name,args.frame)
