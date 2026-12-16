"""Shutter widths and native exposure counts, by action."""
from paths import *
import math,functools,subprocess as sp,time
from sequence import Sequence

# All pieces begin on whole milliseconds. Only points in the half-open interval
# are rendered. Camera, light and audio are evaluated in the film's clock.
CUTS=(0,246,444,771,1029,1254,1479,1677,1800,2070,2268,2700)
SHUTTER=[
# start beat, samples, frame exposure
(0.,11,.421),(.67,5,.416),(1.62,9,.418),(2.608,5,.419),
(3.683,10,.391),(4.59,6,.405),(6.319,12,.418),(7.562,5,.39),
(8.325,7,.412),(9.113,5,.4),(10.012,8,.411),(11.251,5,.389),
(12.923,7,.415),(13.85,10,.402),(14.529,5,.39),
(16.375,8,.401),(17.336,5,.407),(19.271,7,.394),
(20.219,6,.416),(22.216,11,.383),(24.12,6,.416),
(27.915,5,.392),(29.635,9,.392),(31.176,6,.414),
(32.126,6,.408),(34.646,5,.41),(38.67,6,.397),
(39.272,10,.382),(41.451,5,.388),(44.486,6,.38),
(46.278,5,.413),(49.472,10,.387),(51.816,7,.387),
(52.797,6,.381),(53.748,9,.406),(54.541,5,.404),
(55.48,7,.392),(56.183,11,.372),(57.146,5,.41),
(58.742,9,.381),(59.641,6,.406),(59.972,8,.396),
(60.648,11,.371),(61.824,5,.396),(64.845,8,.389),
(65.745,5,.402),(67.72,10,.394),(70.321,6,.417),
(71.07,8,.419),(72.76,5,.41),(74.786,9,.396),
(76.452,6,.417),(78.965,4,.397)]
PARAM=dict(width=1920,height=1080,fps=60,crf=16.0,preset='fast',profile='high',level='4.2')
def setting(b):
    for beat,n,span in reversed(SHUTTER):
        if b>=beat:return n,span
    return SHUTTER[0][1:]
@functools.lru_cache(maxsize=32)
def lattice(n):
    # Stratify both axes separately, centered on the exact pixel. Spatial
    # jitter has no one-to-one relationship with shutter time.
    steps=[j for j in range(1,n) if math.gcd(j,n)==1]
    h=min(steps,key=lambda i:abs(i/n-.61803399))
    k=min(steps,key=lambda i:abs(i/n-.288675))
    def point(j):return (j+.5)/n-.5
    return tuple((point(j),point((j*h+n//3)%n),point((j*k+n//4)%n)) for j in range(n))
class Native(Sequence):
    def __init__(self,width=1920):super().__init__(width)
    def frame(self,f,multiplier=1.):
        b=f/(BEAT*FPS)
        samples,span=setting(b)
        n=max(3,round(samples*multiplier))
        self.s.start()
        self.s.exposure=span/n
        for u,x,y in lattice(n):
            self.sample(b+u*span/(FPS*BEAT),(x,y),1./n)
        return self.s.finish(f)
def encode(path,width=1920,height=1080,crf=16.,preset='fast',profile='high',level='4.2',fps=60):
    color='color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=limited'
    flags='accurate_rnd+full_chroma_int+full_chroma_inp'
    vf=f'vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags={flags},format=yuv420p,setsar=1,setparams={color}'
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','1','-filter_threads','2',
         '-f','rawvideo','-s',f'{width}x{height}','-pix_fmt','rgb24','-r',str(fps),'-i','-',
         '-vf',vf,'-an','-c:v','libx264','-preset',preset,'-threads:v','5','-crf',str(crf),
         '-profile:v',profile,'-level:v',level,'-fps_mode','passthrough',
         '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709:force-cfr=1',
         '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-video_track_timescale','60000','-movflags','+faststart+write_colr',str(path)]
    return sp.Popen(cmd,stdin=sp.PIPE)

