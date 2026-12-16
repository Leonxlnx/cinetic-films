"""Exercise the RGB surface with the exact production orientation.

BGR24 can produce different rounding and chroma alignment in libswscale.
Do not pass the default BGR representation from the PNG reader.
"""
import pigment as p
from pigment import *
READS=[('press',13,'scale'),('plate',9,'scale'),('line',7,'scale'),
       ('letter',5,'scale'),('paper',7,'center'),('left',7,'zscale')]
INKS['center']=INKS['zscale'].replace('chromal=left','chromal=center')
def record(folder,name,crf,conv):
    dest=folder/(name+'.mp4')
    vf='vflip,'+INKS[conv]+',setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    cmd=['ffmpeg','-hide_banner','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60',
         '-i','pipe:0','-an','-filter_threads','2','-vf',vf,'-c:v','libx264','-preset','fast','-threads','4','-crf',str(crf),
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movie_timescale','60000',
         '-video_track_timescale','60000','-movflags','+faststart',str(dest)]
    if conv=='center':cmd[-1:-1]=['-chroma_sample_location','center']
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for k in FRAMES:
            guard.budget(ROOT)
            img=cv.imread(str(folder/f'{k}.png'))
            proc.stdin.write(img[::-1,:,::-1].copy())
    finally:
        proc.stdin.close()
        if proc.wait():raise IOError('Encoder exited.')
    if master.inspect(dest,width=1920)!=len(FRAMES):raise ValueError('Wrong number of frames.')
def estimate(folder,name):
    path=folder/(name+'.mp4')
    pkt=json.loads(sp.check_output(['ffprobe','-v','error','-show_packets','-select_streams','v','-of','json',str(path)]))['packets']
    lengths=[int(x['size']) for x in sorted(pkt,key=lambda p:p['pts'])]
    print(name,'peak_KiB',round(max(lengths)/1024,2),'24fr_Mbps',round(max(sum(lengths[i:i+24]) for i in range(len(lengths)-23))*20*1.e-6,2),flush=True)
if __name__=='__main__':
    tic=time.monotonic()
    folder=S/'stock-a'
    if not all((folder/f'{k}.png').exists() for k in FRAMES):raise ValueError('Missing originals.')
    for name,q,v in READS:
        print(name,round(time.monotonic()-tic,2),flush=True)
        if time.monotonic()-tic>184.:break
        if not (folder/(name+'.mp4')).exists():record(folder,name,q,v)
        if not (folder/(name+'.json')).exists():stats(folder,name)
        estimate(folder,name)
