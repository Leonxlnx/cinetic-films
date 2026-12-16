"""BT.709 encoder for the kinetic print."""
from device import *
import subprocess as sp
def encoder(size,out,first,stop,mix='score.wav',crf=13):
    filt='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1'
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{size[0]}x{size[1]}','-r','60','-i','pipe:0']
    if mix:
        cmd+=['-ss',str(first/60.),'-i',str(ROOT/mix),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','256k','-ar','48000']
    else:cmd+=['-an']
    cmd+=['-t',str((stop-first)/60.),'-vf',filt,'-codec:v','libx264','-preset','fast','-threads','5','-crf',str(crf),'-colorspace','bt709',
         '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
    return sp.Popen(cmd,stdin=sp.PIPE)
