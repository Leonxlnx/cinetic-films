"""Production lens and chapter-boundary test on four high-detail controls."""
from master import *
from projection import Native
from uireview import center


def main():
    stage=ROOT/'research'/'commission'
    stage.mkdir(exist_ok=True,parents=True)
    camera=Native(scale=2.)
    stamps=[(473,(1001.,176.)),(732,(1106.,451.)),(1612,(930.,235.)),(1691,(1087.,498.))]
    entries=[]
    orig=[]
    hashes=[]
    for i,(k,p) in enumerate(stamps):
        f=stage/f'test-{i}.mp4'
        first=k-2
        stop=k+3
        opt=argparse.Namespace(out=str(f),first=first,stop=stop,crf=SETTINGS['crf'],temporal=6,until=time.monotonic()+120.)
        _,frames=render(camera,opt)
        verify_video(info(f)[0],stop-first)
        pic=camera.frame(k,6)
        hashes.append(frames[str(k)]==hashlib.sha256(pic).hexdigest())
        x,y=center(k,p,camera)
        W,H=498,226
        x=max(0,min(1920-W,int(x)-W//2))
        y=max(0,min(1080-H,int(y)-H//2))
        orig.append((x,y,pic[y:y+H,x:x+W].copy()))
        entries.append((f,stop-first))
        print(k,report(ROOT),flush=True)
    gate=stage/'test.mp4'
    clock=assembly(stage/'concat.txt',entries,gate,count=20)
    verify_video(info(gate)[0],20)
    cap=cv.VideoCapture(str(gate),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    board=Image.new('RGB',(W*2+8,len(stamps)*(H+5)),(12,14,18))
    m=[]
    for j in range(20):
        ok,pic=cap.read()
        if not ok:raise ValueError(j)
        if j%5==2:
            index=j//5
            x,y,a=orig[index]
            b=pic[y:y+H,x:x+W,::-1]
            board.paste(Image.fromarray(a),(0,index*(H+5)))
            board.paste(Image.fromarray(b),(W+8,index*(H+5)))
            m.append(float(cv.PSNR(a,b)))
    cap.release()
    board.save(stage/'before-after.png')
    save(stage/'test.json',dict(clock=clock,identical=hashes,spot_psnr=m))
    print(clock,hashes,m)
if __name__=='__main__':main()
