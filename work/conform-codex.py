"""Assemble the redesigned send pass at its two closed GOPs without a generation of loss."""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).parent/'avlib'))
import av
from fractions import Fraction
src,seg,dst=map(Path,sys.argv[1:4])
start,end=211,1148
assert not dst.exists()
def packets(f):
    v=f.streams.video[0]
    assert v.time_base==Fraction(1,15360) and v.average_rate==60
    return [p for p in f.demux(v) if p.dts is not None]
with av.open(src) as orig, av.open(seg) as splice:
    v0=orig.streams.video[0]
    v1=splice.streams.video[0]
    assert v0.codec_context.extradata==v1.codec_context.extradata
    old=packets(orig)
    new=packets(splice)
    print('Keyframes:',[p.pts//256 for p in old if p.is_keyframe])
    assert len(old)==2400 and len(new)==end-start
    assert old[start].is_keyframe and old[end].is_keyframe and new[0].is_keyframe
    assert new[0].pts==0 and old[start].pts==start*256 and old[end].pts==end*256
    for p in new:
        p.pts+=start*256
        p.dts+=start*256
    complete=old[:start]+new+old[end:]
    assert sorted(p.pts for p in complete)==[i*256 for i in range(2400)]
    assert all(p.dts==(i-2)*256 and p.duration==256 for i,p in enumerate(complete))
    def digest(seq):return [hashlib.sha256(bytes(x)).digest() for x in seq]
    expected=digest(complete)
    with av.open(dst, 'w', options={'movflags':'+faststart'}) as out:
        output=out.add_stream_from_template(v0)
        for pkt in complete:
            pkt.stream=output
            out.mux(pkt)
with av.open(dst) as deliver:
    pts=packets(deliver)
    assert len(pts)==2400 and all(p.dts==(i-2)*256 for i,p in enumerate(pts))
    assert digest(pts)==expected
    print('Verified all 2,400 encoded packets and timestamps from supplied inputs.')
