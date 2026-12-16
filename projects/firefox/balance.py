"""A/B the contact levels without changing any music edit or click timing."""
from mix import *
from verify_audio import examine
def test():
    out=audition('mix-C',library())
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','1','-i',str(out),'-vn','-ar','48000','-c:a','aac','-b:a','256k','-ac','2',str(out.with_suffix('.m4a'))]
    sp.run(cmd,check=True)
    coded=out.with_suffix('.m4a')
    print('AAC comparison',round(lu(decode(coded)),3),flush=True)
    examine(coded)
if __name__=='__main__':test()

