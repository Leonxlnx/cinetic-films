from inputs import *
import subprocess as sp
def command(w,h,sound,dest,n,crf=15):
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24',
         '-s:v',f'{w}x{h}','-r','60','-i','-']
    if sound:cmd.extend(['-threads','1','-i',str(sound),'-c:a','aac','-ac','2','-ar','48000','-b:a','256k'])
    else:cmd+=['-an']
    cmd+=['-filter_threads','2','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,setsar=1,format=yuv420p,setparams=field_mode=prog:range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
          '-c:v','libx264','-preset','fast','-threads','4','-g','120','-crf',str(crf),'-movflags','+faststart',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',
          '-t',f'{n/60.:.9f}',str(dest)]
    return cmd
