"""Review the same road, light, route timing and framing with alternative cranes."""
from sequence import *
from trace import analyze
from flight import CUSTOM,SWEEP,Crane
def make(cameras):
    e=Editorial(576,quality=1)
    for start,end in ((36.,50.),(50.,57.),(57.,62.),(62.,66.)):analyze(e,start,end,False)
    frames=(70.13,71.19,72.46,74.55,76.66,78.95,81.89,85.6)
    board=np.zeros((len(frames)*226,400*len(cameras),3),'uint8')
    for col,(name,keys) in enumerate(cameras):
        print(name)
        e.crane=Crane(keys) if keys else None
        analyze(e,70.,90.,False)
        for i,b in enumerate(frames):
            budget(ROOT)
            im=e.frame(b*BEAT)
            x,y=col*400,i*226
            board[y:y+225,x:x+400]=cv.resize(im,(400,225),interpolation=cv.INTER_AREA)
    cv.imwrite(str(ROOT/'review'/'crane.jpg'),cv.cvtColor(board,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':make([('original',None),('lift',CUSTOM),('sweep',SWEEP)])
