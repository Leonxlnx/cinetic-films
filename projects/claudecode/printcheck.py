"""Decode as limited Rec.709, verify cadence and make private review sheets."""
from delivery import *
from packetcheck import run,certify_file,digest
from scope import Chronicle,signature
from pickup import Register
from readingtrack import Readings
import numpy as np
from PIL import Image
from proofs import make_grid

IMAGED=(0,114,264,478,789,1274,1684,1774,2650)
MOBILE=(0,160,262,362,596,709,789,872,1059,1141,1277,1381,1547,1685,1772,1858,2063,2127,2295,2651)
TOPICS={'ink':(609,630,649,683,709,732,747,782,820,848,855,875),
        'contact':(2037,2063,2084,2098,2114,2127,2150,2171,2190,2208,2295,2318)}
DIVE={'ink':((709,905,481),(855,680,536),(870,593,526)),
      'contact':((2063,960,205),(2098,1120,634),(2113,1100,498),
                 (2127,938,564),(2135,725,361),(2149,472,738),
                 (2162,361,458),(2172,879,653),(2295,960,289))}
def shrink(pic,width=384):
    return pic.resize((width,round(width*9/16)),Image.Resampling.LANCZOS)
def detail(pic,x,y):
    # Coordinates are native even when a smaller edition is inspected.
    s=pic.width/W
    w,h=384,216
    x=int(clamp(round(x*s)-w//2,0,pic.width-w))
    y=int(clamp(round(y*s)-h//2,0,pic.height-h))
    return pic.crop((x,y,x+w,y+h))

def unpack(stock,yuv):
    # Isolated decoded stills receive the matrix inverse and the chroma siting
    # declared in the file. Only review positions take this path.
    args=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin',
        '-threads','1','-filter_threads','1','-f','rawvideo',
        '-pixel_format','yuv420p','-video_size',f'{stock.w}x{stock.h}','-framerate',str(FPS),
        '-i','pipe:0','-map','0:v:0','-frames:v','1','-vf',display(),
        '-threads:v','1','-c:v','rawvideo','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    rgb=run(args,yuv)
    assert len(rgb)==stock.w*stock.h*3
    return Image.frombytes('RGB',(stock.w,stock.h),rgb)

def grid(bank,order,path,n=4):
    assert set(order)==set(bank),(sorted(set(order)-set(bank)),sorted(set(bank)-set(order)))
    paper=make_grid([bank[i] for i in order],n,line=8,matte=(122,120,115))
    if path.endswith('.png'):paper.save(path,compress_level=2)
    else:paper.save(path,quality=96,subsampling=0)
    return path

class Book:
    def __init__(self,stock,phase='decode'):
        self.s=stock
        self.phase=phase
        self.pts=POSES if stock.complete else TOPICS[stock.name]
        self.details=readjson('details.json') if stock.complete else DIVE[stock.name]
        self.focus={f:(x,y) for f,x,y in self.details}
        self.board={}
        self.pocket={}
        self.cuts={}
        self.words={}
        self.individual={}
        self.base='proof/'+stock.name+'-'
        self.requests=set(self.focus)
        if phase=='decode':
            self.requests.update(self.pts)
            if stock.complete:self.requests.update([*IMAGED,*MOBILE,POSTER,STILL,FRAMES-1])
        elif stock.complete:self.requests.add(STILL)
    def accept(self,f,frame):
        if f not in self.requests:return
        s=self.s
        if self.phase=='source':
            pic=Image.frombytes('RGBA',(s.w,s.h),frame).convert('RGB')
        else:pic=unpack(s,frame)
        if f in self.focus:
            self.cuts[f]=detail(pic,*self.focus[f])
        if f==STILL or f==FRAMES-1:
            marks=signature(np.asarray(pic))
            self.individual[str(f)]=marks
            dx,dy=marks['fraction']
            assert abs(dx-.5)<.004 and abs(dy-.5)<.004,marks
        if self.phase=='source':return
        if f in self.pts:self.board[f]=shrink(pic,416)
        if s.complete and f in IMAGED:self.words[f]=shrink(pic,448)
        if s.complete and f in MOBILE:self.pocket[f]=shrink(pic,390)
        if f==POSTER and s.hero:
            tmp=Path('test/decoded-poster.jpg')
            pic.save(tmp,quality=96,subsampling=0,optimize=True)
            self.individual['poster']=dict(frame=f,bytes=tmp.stat().st_size,sha256=digest(tmp))
        if f==STILL and s.hero:pic.save(self.base+'signature.png',compress_level=2)
    def finish(self):
        order=[f for f,_,_ in self.details]
        assert len(order)==len(self.cuts)
        base=self.base
        if self.phase=='source':
            grid(self.cuts,order,base+'drawn.png',3)
            exportjson('test/'+self.s.name+'-drawn.json',self.individual)
            return
        grid(self.board,self.pts,base+'board.jpg',4)
        grid(self.cuts,order,base+'details.png',3)
        if self.s.complete:
            grid(self.words,IMAGED,base+'reads.jpg',3)
            grid(self.pocket,MOBILE,base+'mobile.jpg',4)
        report=dict(id=self.s.name,board=self.pts,details=self.details,individual=self.individual)
        exportjson('test/'+self.s.name+'-review.json',report)
        return report

def scan(stock,path):
    budget()
    stem='test/'+stock.name
    args=['ffmpeg','-hide_banner','-v','error','-nostdin','-xerror',
          '-threads','2','-err_detect','explode','-i',str(path),'-map','0:v:0',
          '-filter_threads','1','-an','-sn','-dn','-fps_mode:v','passthrough',
          '-threads:v','1','-pix_fmt','yuv420p','-c:v','rawvideo','-f','rawvideo','pipe:1']
    log=Path(stem+'-read.log')
    clock=Chronicle(stock,'decode')
    tab=Register(stock)
    typecheck=Readings(stock)
    board=Book(stock)
    start=time.perf_counter()
    with log.open('wb') as err:
        proc=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=err,
                           bufsize=2*1024*1024)
        try:
            for j in range(stock.count):
                f=j+stock.start
                if j%180==0:guard.budget(ROOT,10)
                data=proc.stdout.read(stock.unpacked)
                if len(data)!=stock.unpacked:raise EOFError((f,len(data),log.read_text(errors='replace')[-950:]))
                clock.add(f,data)
                tab.add(f,data)
                typecheck.add(f,data)
                board.accept(f,data)
                if (j+1)%675==0:
                    print('decoder',j+1,'of',stock.count,'in',round(time.perf_counter()-start,1),'s',flush=True)
            extra=proc.stdout.read(1)
            assert not extra,'Output contains further decoded positions'
            result=proc.wait(timeout=45)
        finally:
            proc.stdout.close()
            if proc.poll() is None:proc.kill();proc.wait()
    if result or log.stat().st_size:
        raise RuntimeError(f'Image decoder code {result}\n'+log.read_text(errors='replace')[-1850:])
    changes=clock.finish()
    edition=board.finish()
    ruler=tab.finish()
    type_report=typecheck.finish()
    if type_report:
        print('Read check',type_report['recorded'],'positions.',type_report['inspect'],'short spans for review.',flush=True)
    if ruler:
        print('Flag identified',ruler['read'],'of',ruler['total'],
              'median absolute error along the ruler',ruler.get('median_ms'),'ms',flush=True)
    comparison=changes['comparison']
    print('Decoded',clock.at,'positions. Mean absolute error',comparison['mean_luma_error'],
        'display Y. Active shifts',comparison['offsets'][:10],flush=True)
    # Large isolated drift usually means a time-base or range issue. A few
    # ambiguous neighbours at a hold can be inspected with the movement log.
    assert comparison['mean_luma_error']<8.5
    assert len(comparison['offsets'])<=max(2,round(.01*stock.count)),comparison['offsets'][:20]
    budget()
    return dict(count=clock.at,motion=changes,display=edition,ruler=ruler,
                readings=type_report,
                decoder_seconds=round(time.perf_counter()-start,3))

def measure_details(stock):
    # Compare decoded critical gestures to the exact submitted source crops.
    path='proof/'+stock.name
    expected=np.asarray(Image.open(path+'-drawn.png').convert('L'),dtype='i2')
    observed=np.asarray(Image.open(path+'-details.png').convert('L'),dtype='i2')
    assert expected.shape==observed.shape
    d=np.abs(expected-observed)
    edits=readjson('details.json') if stock.complete else DIVE[stock.name]
    data=[]
    for i,(f,x,y) in enumerate(edits):
        top=(i//3)*224
        left=(i%3)*392
        samples=d[top:top+216,left:left+384]
        # This optical check is display-code RGB converted to L, not a second
        # measurement on the encoded Rec.709 plane.
        rms=float(np.sqrt((samples.astype('f4')**2).mean()))
        data.append(dict(frame=f,point=[x,y],absolute=round(float(samples.mean()),3),
                         rms=round(rms,3),high=round(float(np.quantile(samples,.99)),2)))
    exportjson('test/'+stock.name+'-gesture-error.json',data)
    return data

if __name__=='__main__':
    s=BY_NAME[sys.argv[1]]
    certify_file(s)
    scan(s,s.output)
    measure_details(s)
