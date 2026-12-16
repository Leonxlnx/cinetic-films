from source import *
from PIL import Image,ImageDraw
import subprocess as sp
def sample(name):
    import cv2
    cv2.setNumThreads(1)
    stream=cv2.VideoCapture(str(ROOT/'files'/(name+'.mp4')),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
    n,fps,w,h=(stream.get(v) for v in [cv2.CAP_PROP_FRAME_COUNT,cv2.CAP_PROP_FPS,cv2.CAP_PROP_FRAME_WIDTH,cv2.CAP_PROP_FRAME_HEIGHT])
    print(name,n,fps,w,h)
    n=int(n)
    sheet=Image.new('RGB',(4*320,4*200),'black')
    label=ImageDraw.Draw(sheet)
    for i in range(16):
        f=int((i+.25)*n/16)
        stream.set(cv2.CAP_PROP_POS_FRAMES,f)
        ok,pic=stream.read()
        if not ok:continue
        pos=i%4*320,i//4*200
        sheet.paste(Image.fromarray(cv2.resize(pic,(320,180),interpolation=cv2.INTER_AREA)[:,:,::-1]),pos)
        label.text((pos[0]+3,pos[1]+181),f'f{f}   {f/fps:.2f} s',fill='white')
    sheet.save(ROOT/'refs'/(name+'.jpg'),quality=91)
    stream.release()
def frame(k):
    src=entries(k)
    for i,elm in enumerate(src.find_all('img')):
        if i not in {'design':[3,4,5],'release':[0,1,32],'compare':[3,4,8,9]}[k]: continue
        urls=[p.strip().split()[0] for p in (elm.get('srcset') or elm.get('src')).split(',')]
        url=urljoin('https://www.firefox.com',urls[-1])
        out=('files/' if url.endswith('svg') else 'refs/')+k+'-'+str(i)+'.'+url.split('.')[-1]
        try:
            file=grab(url,out)
            if not out.endswith('.svg'):
                im=Image.open(file)
                print(im.size)
                if out.endswith('.webp'):im.convert('RGB').save(file.with_suffix('.jpg'),quality=97)
        except Exception as e: print(e)
def thumb(k):
    n,k=k.split(':')
    for s in map(float,k.split(',')):
        f=ROOT/'refs'/(n+str(int(s))+'.wav')
        sp.run(['ffmpeg','-loglevel','error','-y','-threads','1','-ss',str(s),'-i',str(ROOT/'music'/(n+'.mp3')),'-ar','24000','-ac','1','-t','8',str(f)],check=True)
if __name__=='__main__':
    for action in sys.argv[1:]:
        fn,k=action.split(':',1)
        try:globals()[fn](k)
        except Exception as e: print(k,repr(e),flush=True)

