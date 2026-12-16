"""Short 60p screenings with actual score. Kept apart from native output."""
from render import *
from PIL import Image,ImageDraw,ImageFont
import verify_audio
import statistics
FRAMES=[
 1,62,95,146,219,279,320,369,
 391,404,420,436,490,553,607,630,
 674,735,773,820,901,958,1013,1111,
 1173,1240,1275,1291,1304,1343,1384,1423,
 1430,1494,1546,1613,1657,1704,1739,1784,
 1829,1830,1881,1932,1980,2012,2050,2104,
 2145,2176,2191,2224,2262,2339,2368,2398,
 2416,2454,2481,2490,2545,2615,2616,2695]
def review(path):
    guard.budget(ROOT,10)
    path=ROOT/path
    cap=cv2.VideoCapture(str(path),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1]) if hasattr(cv2,'CAP_PROP_N_THREADS') else cv2.VideoCapture(str(path))
    if not cap.isOpened():raise RuntimeError('No video')
    cw,ch,cp=302,170,18
    board=Image.new('RGB',(8*(cw+2)-2,8*(ch+cp)),'#161320')
    pen=ImageDraw.Draw(board)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    seek={f:i for i,f in enumerate(FRAMES)}
    prev=None;deltas=[];duplicates=[]
    f=0
    while True:
        valid,im=cap.read()
        if not valid:break
        smaller=cv2.resize(im,(192,108),interpolation=cv2.INTER_AREA)
        if f in seek:
            x=(seek[f]%8)*(cw+2);y=(seek[f]//8)*(ch+cp)
            still=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((cw,ch),Image.Resampling.LANCZOS)
            board.paste(still,(x,y))
            pen.text((x+3,y+ch+1),f'{f}',fill='#D8D2DF',font=font)
        if prev is not None:
            err=cv2.absdiff(smaller,prev)
            mean=float(err.mean());mx=int(err.max())
            if not mx:duplicates.append(f)
            deltas.append((f,round(mean,5),mx))
        prev=smaller;f+=1
    cap.release()
    print('Proof count',f,'192px exact repeats',duplicates,flush=True)
    print('Large differences',sorted(deltas,key=lambda r:r[1],reverse=True)[:26],flush=True)
    assert f==2700
    board.save(path.with_suffix('.jpg'),quality=94,subsampling=0)
    path.with_name(path.stem+'-changes.json').write_text(json.dumps(deltas),encoding='utf-8')
    verify_audio.examine(path)
def make(name='rough-01',music='mix-B',w=768,mode='draft'):
    path=export('film',0,2700,'cuts/'+name+'.mp4',w,mode,'cuts/'+music+'.wav',False,True)
    review(path)
if __name__=='__main__':
    args=sys.argv[1:]
    if args and args[0]=='review':review(args[1])
    else:make(args[0] if args else 'rough-01',args[1] if len(args)>1 else 'mix-B',int(args[2]) if len(args)>2 else 768,args[3] if len(args)>3 else 'draft')

