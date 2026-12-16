from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import cv2 as cv,numpy as np,subprocess as sp
cv.setNumThreads(1)
def plates(name):
    movie=ROOT/'assets'/f'{name}.mp4'
    w,h=256,144
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(movie),'-an','-filter_threads','1','-vf',f'fps=1,scale={w}:{h}','-pix_fmt','bgr24','-threads','1','-f','rawvideo','-']
    raw=sp.check_output(cmd)
    film=np.frombuffer(raw,'u1').reshape(-1,h,w,3)
    board=np.zeros((((len(film)+4)//5)*(h+21),w*5,3),'u1')
    for i,frame in enumerate(film):
        x=i%5*w;y=i//5*(h+21)
        board[y:y+h,x:x+w]=frame
        cv.putText(board,f'{i+.5:.1f} s',(x+5,y+h+15),cv.FONT_HERSHEY_DUPLEX,.45,(200,232,245),1,cv.LINE_AA)
    cv.imwrite(str(ROOT/'refs'/f'{name}.jpg'),board,[cv.IMWRITE_JPEG_QUALITY,94])
def listen():
    wav=ROOT/'assets'/'Cold Funk.mp3'
    x=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-threads','1','-filter_threads','1','-i',str(wav),'-vn','-ar','24000','-ac','1','-f','f32le','-']),'f')
    S=24000
    m=np.lib.stride_tricks.sliding_window_view(x,1024)[::120,:]
    bands=[]
    for i in range(0,len(m),900):
        q=np.abs(np.fft.rfft(m[i:i+900]*np.hanning(1024),axis=1))
        bands.extend(np.stack([np.sqrt(np.mean(q[:,a:b]**2,axis=1)) for a,b in [(1,5),(5,16),(16,47),(47,155),(155,400)]],axis=1))
    bands=np.array(bands)
    lo=np.percentile(bands,.1,axis=0);hi=np.percentile(bands,95,axis=0)
    p=np.log(1.+8*np.maximum(0,(bands-lo)/(hi-lo)))/2.2
    p=np.vstack([np.zeros((4,5)),p])
    delta=np.maximum(0,p[4:]-p[:-4]).sum(axis=1)
    tops=np.argsort(delta)[-70:]
    sec=tops/200+512/S
    beat=60/112.
    from scipy import signal
    ac=signal.correlate(delta,delta,method='fft')
    ac=ac[len(delta)-1:]
    peaks=signal.find_peaks(ac[:480],distance=8)[0]
    print('onset peaks',[(int(q),round(ac[q]/ac[0],3)) for q in sorted(peaks,key=lambda q:-ac[q])[:12]])
    print('loudest seconds',np.round(np.sort(sec),4))
    print('phases',np.round(np.sort(sec%beat),4))
    print('first and last samples',np.where(abs(x)>.01)[0][[0,-1]]/S)
    m=np.lib.stride_tricks.sliding_window_view(p,(int(beat*200*4),5))[::int(beat*200*4),0,:,:].mean(axis=1)
    for k,t in enumerate(m):
        print(f'{k:3d} {k*beat*4:6.2f}',('    '.join(('I'*round(j*18.)).ljust(22) for j in t)).strip())
    np.save(ROOT/'cache'/'pulse.npy',delta.astype('f'))
    np.save(ROOT/'cache'/'spectra.npy',p.astype('f'))
if __name__=='__main__':
    listen()
    for name in (sys.argv[1:] or ['coast','storm']):plates(name)
