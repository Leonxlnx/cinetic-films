"""Short paired graphic and sound tests at actual speed."""
from pathlib import Path
import sys,time,subprocess as sp,shutil,hashlib
from argparse import ArgumentParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from crossing import *
from tones import Desk
def draw(t,style,c):turn(c,t,style)
def samples(t):
    if .0<=t<.53:return 4
    if .892<=t<1.53:return 6
    if 1.53<=t<1.915:return 3
    if 2.43<t<3.42:return 4
    if 3.78<t<4.70:return 4
    if 5.59<t<6.42:return 7
    if 6.53<t<7.19:return 9
    return 1
def sound(picture,output,track,length):
    dub=Desk(length,ASSEMBLY)
    dub.central()
    pcm=output.with_suffix('.wav')
    dub.export(pcm,output.with_suffix('.json'),track)
    sp.run(['ffmpeg','-hide_banner','-v','error','-n','-i',str(picture),'-i',str(pcm),'-map','0:v:0','-map','1:a:0',
            '-c:v','copy','-c:a','aac','-b:a','288k','-movflags','+faststart',str(output)],check=True)
    test=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','1','-i',str(output),'-vn','-sn',
                 '-filter_threads','1','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
    print(test.stderr.decode(errors='ignore').split('Summary:')[-1][:300],flush=True)
def shoot(width,style,path,count):
    h=width*9//16
    if path.exists():raise FileExistsError(path)
    vf='scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    cmd=['ffmpeg','-hide_banner','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{h}','-r',str(FPS),
         '-i','pipe:0','-an','-filter_threads','1','-vf',vf,'-c:v','libx264','-preset','veryfast','-threads','3','-crf','15',
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(path)]
    out=sp.Popen(cmd,stdin=sp.PIPE)
    accum=np.zeros((h,width,3),np.uint16)
    surf,c=sheet(width)
    t0=time.monotonic()
    try:
        for i in range(count):
            guard.budget(ROOT)
            t=i/FPS
            n=samples(t)
            for k in range(n):
                c.save()
                c.clear(color(WHITE))
                draw(t+((k+.5)/n-.5)*EXPOSURE/FPS,style,c)
                c.restore()
                pic=pixels(surf)
                if n>1:
                    if k==0:accum[:]=pic
                    else:accum+=pic
            if n>1:pic=cv.convertScaleAbs(accum,alpha=1./n)
            out.stdin.write(pic.tobytes())
            if i%80==0:print(style,i,count,round(time.monotonic()-t0,3),'s',guard.report(ROOT),flush=True)
    finally:
        out.stdin.close()
        if out.wait():raise IOError('Encoder exited early.')
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('stem')
    a.add_argument('-w',type=int,default=640)
    a.add_argument('-f',type=int,default=480)
    a.add_argument('-s',type=int,nargs='+',default=[0,1])
    p=a.parse_args()
    folder=S/p.stem
    folder.mkdir()
    scripts=folder/'approved';scripts.mkdir()
    for pth in ROOT.glob('*.py'):shutil.copyfile(pth,scripts/pth.name)
    for k in p.s:
        silent=folder/f'{k}-quiet.mp4'
        shoot(p.w,k,silent,p.f)
        sound(silent,folder/f'{k}-cipher.mp4','cipher',p.f/FPS)
        if k==0:sound(silent,folder/'0-life.mp4','life',p.f/FPS)
