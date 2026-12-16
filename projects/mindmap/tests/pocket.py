from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from space import *
import subprocess as sp
def sheet(src,frames,out,w=384,cols=3,begin=0):
    h=w*9//16
    guard.budget(C,10)
    expr='+'.join(f'eq(n\\,{i-begin})' for i in frames)
    args=['ffmpeg','-loglevel','error','-threads','2','-filter_threads','1','-ss',str(begin/60),'-i',str(src),'-vf',f'select={expr},scale={w}:{h}:in_color_matrix=bt709:flags=area','-fps_mode','passthrough','-frames:v',str(len(frames)),'-an','-f','rawvideo','-pix_fmt','bgr24','-']
    imgs=np.frombuffer(sp.check_output(args),np.uint8).reshape((-1,h,w,3))
    assert len(imgs)==len(frames),(imgs.shape,len(frames))
    rows=(len(imgs)+cols-1)//cols
    grid=np.zeros((rows*h,cols*w,3),np.uint8)
    for i,img in enumerate(imgs):
        y=(i//cols)*h;x=(i%cols)*w
        grid[y:y+h,x:x+w]=img
    cv.imwrite(str(out),grid)
if __name__=='__main__':
    for j in ('0','1'):
        sheet(C/f'entry_{j}.mp4',[0,12,43,76,108,124,134,144,157,175,207,230,252,268,282,296,305,313,321,330,430],F/f'entry_{j}.png')

