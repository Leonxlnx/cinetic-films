"""Compare the feature viewport against the published Strava Flyover screen."""
from sequence import *
def horizon(cam,b,style):
    if b<36. or b>=52. or not style:return cam
    k=1.-smooth(b,44.9,49.83)
    if style==1:
        eye=tuple(np.array(cam.eye)+[0.,0.,102.*k])
        aim=tuple(np.array(cam.target)+[0.,0.,239.*k])
        return replace(cam,eye=eye,target=aim,vfov=cam.vfov+14.4*k,width=cam.width+3.64*k)
    eye=tuple(np.array(cam.eye)+[0.,0.,120.*k])
    aim=tuple(np.array(cam.target)+[0.,0.,284.*k])
    return replace(cam,eye=eye,target=aim,vfov=cam.vfov+25.*k,width=cam.width+4.25*k)
def compare():
    cv.setNumThreads(1)
    e=Editorial(576,quality=1)
    e.phone_horizon=False
    source=e.camera
    beats=(41.4,47.9)
    w,h=576,324
    board=np.zeros((h*len(beats),w*3,3),'uint8')
    for col in range(3):
        e.camera=lambda b:horizon(source(b),b,col)
        for row,b in enumerate(beats):
            budget(ROOT)
            board[h*row:h*(row+1),w*col:w*(col+1)]=e.frame(b*BEAT)
    cv.imwrite(str(ROOT/'review'/'window-b.jpg'),cv.cvtColor(board,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':compare()
