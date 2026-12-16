"""Independent preview sections with an uninterrupted program score."""
from sequence import *
import subprocess as sp
from pathlib import Path
import json
BREAK=2070
def reel(name,first,last,samples=4,width=960):
    s=Sequence(width)
    path=C/f'{name}.mp4'
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-threads','1','-filter_threads','2',
         '-f','rawvideo','-s',f'{width}x{width*9//16}','-pix_fmt','rgb24','-r','60','-i','-',
         '-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1',
         '-c:v','libx264','-preset','veryfast','-threads:v','4','-crf','16','-fps_mode','passthrough',
         '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-movflags','+faststart',str(path)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    before=time.monotonic()
    try:
        for i in range(first,last):
            guard.budget(ROOT)
            proc.stdin.write(s.camera(i,samples))
            if i%90==0:print(path.name,i,'/',last,round(time.monotonic()-before,3),flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('encode')
    print(path,round(time.monotonic()-before,3),flush=True)
def join(name,head,tail,gain):
    # Demux the separate video-only tracks, with exact 60fps packet timing.
    f=C/f'{name}.txt'
    f.write_text(f"ffconcat version 1.0\nfile '{head}.mp4'\nduration {BREAK/60:.6f}\nfile '{tail}.mp4'\n",encoding='utf-8')
    wav=C/f'{name}.wav'
    path=C/f'{name}.mp4'
    master(wav,TOTAL,gain)
    tag='“Cold Funk” Kevin MacLeod (incompetech.com) · Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/ · Excerpt, perspective and ending edit'
    cmd=['ffmpeg','-v','error','-threads','1','-filter_threads','1','-y',
         '-f','concat','-safe','0','-i',str(f),'-i',str(wav),'-map','0:v','-map','1:a',
         '-c:v','copy','-c:a','aac','-b:a','288k','-ac','2','-ar','48000',
         '-metadata','title=A song slips away · Shazam | Independent motion study',
         '-metadata','comment='+tag,'-movflags','+faststart',str(path)]
    sp.run(cmd,check=True)
    print(path,path.stat().st_size/2**20,flush=True)
    cmd=['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts:stream=time_base','-of','json',str(path)]
    data=json.loads(sp.check_output(cmd))
    t=sorted(int(e['pts']) for e in data['packets'])
    den=int(data['streams'][0]['time_base'].split('/')[1])
    assert len(t)==TOTAL and min(t)==0 and den%60==0 and set(np.diff(t))=={den//60}
    cmd=['ffmpeg','-nostats','-hide_banner','-v','info','-threads','1','-filter_threads','1',
         '-i',str(path),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    out=sp.run(cmd,stdout=sp.PIPE,stderr=sp.PIPE,check=True)
    print(out.stderr.decode('utf-8',errors='ignore').split('Summary:')[-1])
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('part',choices=['head','tail','join','both'])
    a.add_argument('-w',default=960,type=int)
    a.add_argument('-n',default=4,type=int)
    a.add_argument('--head',default='mobile-a')
    a.add_argument('--tail',default='mobile-b')
    a.add_argument('--name',default='mobile')
    a.add_argument('--gain',type=float,default=6.4)
    arg=a.parse_args()
    if arg.part in ['head','both']:reel(arg.head,0,BREAK,arg.n,arg.w)
    if arg.part in ['tail','both']:reel(arg.tail,BREAK,TOTAL,arg.n,arg.w)
    if arg.part in ['join','tail','both']:join(arg.name,arg.head,arg.tail,arg.gain)

