"""Listen and measure the field recordings, keeping the source sync points."""
from score import *
from footage import DIR
from PIL import Image,ImageDraw
from scipy.signal import find_peaks
import json
def audition(n):
    path=ROOT/'sounds'/(n+'.mp3')
    if n=='drops':
        cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-vn','-t','32','-ar',str(FS),'-ac','2','-f','f32le','-']
        snd=np.frombuffer(sp.check_output(cmd),'<f4').reshape(-1,2).copy()
    else:snd=decode(path)
    mono=abs(snd.mean(axis=1))
    peak=float(mono.max())
    print(n,round(len(mono)/FS,2),'peak',round(peak,3),'rms',round(np.sqrt(np.mean(mono**2)),4),flush=True)
    sm=mono[:len(mono)//48*48].reshape(-1,48).max(axis=1)
    prominence=.13 if n=='clicks' else .23
    ids,_=find_peaks(sm/peak,prominence=prominence,distance=18 if n=='clicks' else 95)
    pairs=[(int(i),int(sm[i]/peak*100)) for i in ids]
    (ROOT/'refs'/(n+'-peaks.json')).write_text(json.dumps(pairs))
    print(pairs[:36],flush=True)
    snd*=.92/(abs(snd).max()+.00001)
    for i in range(0,len(snd)//FS+1,8):
        out=snd[i*FS:(i+8)*FS]
        if len(out)<2400:continue
        wav(ROOT/'refs'/('hear-'+n+'-'+str(i)+'.wav'),out,22050,1)
def strip():
    board=Image.new('RGB',(3*448,6*252))
    for k,j in enumerate((603,665,731,850,951,1120,1190,1232,1300,1360,1420,1480,1520,1580,1640,1720,1790,1850)):
        im=Image.open(DIR/f'{j:04d}.jpg')
        im.draft('RGB',(448,252))
        im=im.resize((448,252),Image.Resampling.LANCZOS)
        pen=ImageDraw.Draw(im);pen.text((10,6),str(j))
        board.paste(im,(k%3*448,k//3*252))
    board.save(ROOT/'refs'/'angles.jpg',quality=94)
if __name__=='__main__':
    guard.budget(ROOT,10);strip()
    for n in sys.argv[1:]:
        if n=='--plate':
            import specimen
            specimen.render()
        else:audition(n)

