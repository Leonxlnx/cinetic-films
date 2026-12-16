from inputs import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import soundfile as sf
from scipy import signal
import subprocess as sp
sys.path.insert(0,str(ROOT.parent.parent/'cinetic-studio/scripts'))
from rhythm import analyze
def music():
    p=S/'climb.mp3'
    x,sr=sf.read(p,dtype='float32')
    x=x.mean(axis=1)
    sub=signal.sosfilt(signal.butter(4,115,fs=sr,output='sos'),x)
    high=signal.sosfilt(signal.butter(3,3500,fs=sr,btype='high',output='sos'),x)
    def meter(a):
        v=a[:345*sr].reshape(345,-1)
        return np.round(20*np.log10(1.e-6+np.sqrt(np.mean(v**2,axis=1))),2)
    raw=np.array([meter(x),meter(sub),meter(high)])
    np.savetxt(V/'climb.csv',raw.T,delimiter=',',fmt='%.2f')
    for start in range(0,345,15):
        p0=raw[:,start:start+15]
        print(start,np.round(np.mean(p0,axis=1),1),np.round(np.max(p0,axis=1),1))
    del raw,x,sub,high
    for start in [24.,84.,135.,185.,212.,242.,268.]:
        m=analyze(p,start,44.,None,None,60.)
        print(start,m['guesses'],m['measured'],m['rival'])
def clips():
    font=ImageFont.truetype(str(ROOT.parent/'assets/Semibold.ttf'),13)
    for name,length in [('total',131.),('partial',469.)]:
        file=A/(name+'.mp4')
        b=Image.new('RGB',(960,760),(13,14,18))
        pen=ImageDraw.Draw(b)
        for j,t in enumerate(np.linspace(.1,length-.3,12)):
            budget(ROOT)
            cmd=['ffmpeg','-v','error','-ss',str(t),'-threads','1','-i',str(file),'-an','-filter_threads','1','-vf','scale=320:180:in_color_matrix=bt709:out_range=full','-frames:v','1','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
            raw=sp.check_output(cmd)
            im=Image.frombytes('RGB',(320,180),raw)
            x=320*(j%3);y=190*(j//3)
            b.paste(im,(x,y));pen.text((x+4,y+158),f'{t:.1f} s',fill=(214,190,154),font=font)
        b.save(V/f'{name}-source.jpg',quality=93)
if __name__=='__main__':
    clips()
    music()

