from section import *
from lens import Press
from measure import answer
def taps(t):
    if t<6.45:return samples(t)
    if 6.86<t<7.68:return 5
    if 8.93<t<9.6:return 5
    if 9.64<t<11.38:return 9 if 10.317<t<10.753 else 6
    if 11.33<t<11.67:return 4
    return 1
class Print(Press):
    def image(self,t,n=None):
        return self.exposure(t,n or taps(t),answer)
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('stem')
    a.add_argument('-w',type=int,default=800)
    a.add_argument('-q',type=int,default=1)
    a.add_argument('-s',type=int,default=283)
    a.add_argument('-f',type=int,default=747)
    p=a.parse_args()
    folder=S/p.stem
    folder.mkdir()
    scripts=folder/'approved';scripts.mkdir()
    for pth in ROOT.glob('*.py'):shutil.copyfile(pth,scripts/pth.name)
    silent=folder/'quiet.mp4'
    stage=Print(p.w,p.q)
    try:stage.film(silent,p.s,p.f,15)
    finally:stage.close()
    out=folder/'side.mp4'
    d=Desk((p.f-p.s)/FPS,ASSEMBLY+p.s/FPS)
    d.central()
    pcm=out.with_suffix('.wav')
    d.export(pcm,out.with_suffix('.json'))
    sp.run(['ffmpeg','-hide_banner','-v','error','-n','-i',str(silent),'-i',str(pcm),'-map','0:v:0','-map','1:a:0',
            '-c:v','copy','-c:a','aac','-b:a','288k','-movflags','+faststart',str(out)],check=True)
