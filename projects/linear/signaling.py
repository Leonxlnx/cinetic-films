"""Independent container/bitstream checks beyond the MP4 stream summary."""
from pathlib import Path
import struct
import json
from master import run,work,P,OUT,RUN,write_json
def color_box(movie):
    with movie.open('rb') as src:
        while atom:=src.read(8):
            n,code=struct.unpack('>I4s',atom)
            if not n:break
            if n==1:n=struct.unpack('>Q',src.read(8))[0]-8
            if code==b'moov':
                moov=src.read(n-8)
                break
            src.seek(n-8,1)
        else:raise ValueError(movie)
    key=moov.find(b'colrnclx')
    if key<4:raise ValueError('Missing nclx color box in '+movie.name)
    size=struct.unpack('>I',moov[key-4:key])[0]
    prim,trc,mtx,flags=struct.unpack('>HHHB',moov[key+8:key+15])
    return dict(colr_size=size,primaries=prim,transfer=trc,matrix=mtx,full_range=bool(flags&128))
def avc_header(movie):
    # Isolate a single IDR in Annex B. This probe cannot see the container tags.
    avc=run(work(['-i',movie,'-map','0:v:0','-c:v','copy','-frames:v','1',
                  '-bsf:v','h264_mp4toannexb','-f','h264','pipe:1']))
    info=json.loads(run(['ffprobe','-v','error','-threads','1','-f','h264','-i','pipe:0',
                    '-show_entries','stream=codec_name,profile,level,pix_fmt,color_range,color_space,color_transfer,color_primaries',
                    '-of','json'],avc))
    return info['streams'][0]
def verify(movie):
    color=color_box(movie)
    header=avc_header(movie)
    assert color['primaries']==color['transfer']==color['matrix']==1 and not color['full_range'],(movie.name,color)
    assert header['color_space']==header['color_transfer']==header['color_primaries']=='bt709' and header['color_range']=='tv',header
    assert header['profile']=='High' and header['pix_fmt']=='yuv420p'
    print(movie.name,'container',color,'elementary stream',header,flush=True)
    return dict(container=color,h264=header)
if __name__=='__main__':
    import sys
    for name in sys.argv[1:] or ['final.mp4','public-share.mp4']:
        m=P/name
        write_json(OUT/(m.stem+'-color.json'),verify(m))

